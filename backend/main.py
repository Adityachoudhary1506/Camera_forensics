import os
import io
import time
import uuid
import datetime
import uvicorn
from contextlib import asynccontextmanager
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Relative & package-agnostic import handling for Render (Root Directory = backend)
try:
    from model_predictor import get_predictor, MANUFACTURERS
    from forensic_analysis import compute_image_statistics, generate_noise_analysis
except ImportError:
    from backend.model_predictor import get_predictor, MANUFACTURERS
    from backend.forensic_analysis import compute_image_statistics, generate_noise_analysis

# Allowed image extensions and MIME types
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tiff", ".tif", ".webp"}
ALLOWED_MIME_TYPES = {
    "image/jpeg", "image/png", "image/tiff", "image/webp", "image/x-tiff"
}

# Directories configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOISE_DIR = os.path.join(BASE_DIR, "static", "noise_residuals")
os.makedirs(NOISE_DIR, exist_ok=True)

DATASET_DIR = os.path.join(os.path.dirname(BASE_DIR), "dataset")

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[Lifespan] Initializing Digital Camera Forensics Model at startup...")
    predictor = get_predictor()
    print(f"[Lifespan] Model ready on device: {predictor.device}")
    yield
    print("[Lifespan] Shutting down Camera Forensics API engine.")

app = FastAPI(
    title="Digital Camera Forensics API",
    description="Identifies camera manufacturer and model from image content using EfficientNet-B0 without metadata.",
    version="1.0.0",
    lifespan=lifespan
)

# Explicit CORS configuration for Vercel production, Vercel previews, and local dev
allowed_origins = [
    "https://camera-forensics.vercel.app",
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static noise residual directory
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Mount dataset directory if present locally
if os.path.exists(DATASET_DIR):
    app.mount("/dataset", StaticFiles(directory=DATASET_DIR), name="dataset")

# Mount React production dist build if available locally
FRONTEND_DIST = os.path.join(os.path.dirname(BASE_DIR), "frontend", "dist")
if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

# ============================================================
# HEALTH & PRODUCTION ENDPOINTS
# ============================================================
@app.get("/")
@app.get("/health")
async def root_health():
    """Simple health check endpoint required by Render and deployment monitors."""
    predictor = get_predictor()
    return {
        "status": "ok",
        "service": "CameraForensics",
        "model_loaded": predictor is not None
    }

@app.get("/api/health")
async def health_check():
    """Detailed health & model information endpoint."""
    predictor = get_predictor()
    return {
        "status": "ok",
        "service": "CameraForensics",
        "model": "EfficientNet-B0",
        "model_loaded": predictor is not None,
        "classes": predictor.num_classes,
        "device": str(predictor.device),
        "validation_accuracy": 89.98,
        "training_images": 6617,
        "validation_images": 1497
    }

# ============================================================
# DIAGNOSTIC DEBUG ENDPOINTS
# ============================================================
@app.get("/api/debug/model")
async def debug_model():
    """Diagnostic endpoint to inspect raw model configuration and class names."""
    predictor = get_predictor()
    return {
        "model": "EfficientNet-B0",
        "classes": predictor.num_classes,
        "class_names": predictor.class_names,
        "image_size": predictor.image_size,
        "device": str(predictor.device),
        "checkpoint": str(predictor.model_path)
    }

@app.post("/api/debug/predict")
async def debug_predict(
    image: UploadFile = File(None),
    file: UploadFile = File(None)
):
    """Diagnostic endpoint returning raw index and probability outputs."""
    upload_file = image or file
    if upload_file is None:
        raise HTTPException(status_code=400, detail="No image file provided.")
    
    file_bytes = await upload_file.read()
    pil_image = Image.open(io.BytesIO(file_bytes))
    predictor = get_predictor()
    pred = predictor.predict(pil_image)

    return {
        "predicted_index": pred["predicted_index"],
        "predicted_class": pred["camera_model"],
        "confidence": pred["confidence"],
        "top5": [
            {
                "index": p["rank"],
                "class": p["camera_model"],
                "probability": p["confidence"]
            }
            for p in pred["top_predictions"]
        ]
    }

@app.get("/api/classes")
async def get_classes():
    predictor = get_predictor()
    items = []
    for cls in predictor.class_names:
        items.append({
            "class_name": cls,
            "manufacturer": MANUFACTURERS.get(cls, "Unknown")
        })
    return {"classes": items, "count": len(items)}

@app.get("/api/predict-sample/{sample_id}")
async def predict_sample(sample_id: str):
    samples = {
        "redmi14c": os.path.join(DATASET_DIR, "test", "Redmi14C_5G", "IMG_20250724_140920.jpg"),
    }
    sample_path = samples.get(sample_id.lower())
    
    if not sample_path or not os.path.exists(sample_path):
        test_dir = os.path.join(DATASET_DIR, "test")
        if os.path.exists(test_dir):
            for root, dirs, files in os.walk(test_dir):
                for f in files:
                    if f.endswith((".jpg", ".png", ".jpeg")) and sample_id.lower() in root.lower():
                        sample_path = os.path.join(root, f)
                        break
                if sample_path:
                    break

    if not sample_path or not os.path.exists(sample_path):
        raise HTTPException(status_code=404, detail=f"Sample image not found for id: {sample_id}")

    try:
        pil_image = Image.open(sample_path)
        filename = os.path.basename(sample_path)
        
        predictor = get_predictor()
        prediction = predictor.predict(pil_image)
        statistics = compute_image_statistics(pil_image)
        noise_analysis = generate_noise_analysis(pil_image, output_dir=NOISE_DIR, url_prefix="/static/noise_residuals")

        case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        web_sample_path = "/" + sample_path.replace("\\", "/")

        return {
            "success": True,
            "case_id": case_id,
            "timestamp": timestamp,
            "filename": filename,
            "sample_image_url": web_sample_path,
            "manufacturer": prediction["manufacturer"],
            "camera": prediction["camera_model"],
            "camera_model": prediction["camera_model"],
            "confidence": prediction["confidence"],
            "confidence_margin": prediction["confidence_margin"],
            "assessment": prediction["assessment"],
            "assessment_style": prediction["assessment_style"],
            "caution_message": prediction["caution_message"],
            "top_predictions": prediction["top_predictions"],
            "image_statistics": statistics,
            "noise_analysis": noise_analysis
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sample inference failed: {str(e)}")

# ============================================================
# MAIN FORENSIC INFERENCE ENDPOINT: POST /api/analyze
# ============================================================
@app.post("/api/analyze")
async def analyze_image(
    image: UploadFile = File(None),
    file: UploadFile = File(None)
):
    """
    Accepts uploaded image via multipart/form-data, runs inference in-memory,
    and returns prediction JSON payload.
    """
    upload_file = image or file
    if upload_file is None:
        raise HTTPException(
            status_code=400,
            detail="No image file provided in request. Upload a valid image file under 'image' or 'file' form key."
        )

    filename = upload_file.filename or "uploaded_image.jpg"
    ext = os.path.splitext(filename.lower())[1]

    is_valid_ext = ext in ALLOWED_EXTENSIONS
    is_valid_mime = (upload_file.content_type in ALLOWED_MIME_TYPES) if upload_file.content_type else False

    if not (is_valid_ext or is_valid_mime):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{ext}'. Allowed formats: JPG, JPEG, PNG, TIFF, WEBP."
        )

    try:
        file_bytes = await upload_file.read()
        pil_image = Image.open(io.BytesIO(file_bytes))
        pil_image.verify()
        pil_image = Image.open(io.BytesIO(file_bytes))
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid or corrupted image file: {str(e)}"
        )

    try:
        predictor = get_predictor()
        prediction = predictor.predict(pil_image)
        statistics = compute_image_statistics(pil_image)
        noise_analysis = generate_noise_analysis(pil_image, output_dir=NOISE_DIR, url_prefix="/static/noise_residuals")

        case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        file_size_kb = round(len(file_bytes) / 1024, 2)

        return {
            "success": True,
            "case_id": case_id,
            "timestamp": timestamp,
            "filename": filename,
            "file_size_kb": file_size_kb,
            "manufacturer": prediction["manufacturer"],
            "camera": prediction["camera_model"],
            "camera_model": prediction["camera_model"],
            "confidence": prediction["confidence"],
            "confidence_margin": prediction["confidence_margin"],
            "assessment": prediction["assessment"],
            "assessment_style": prediction["assessment_style"],
            "caution_message": prediction["caution_message"],
            "top_predictions": prediction["top_predictions"],
            "image_statistics": statistics,
            "noise_analysis": noise_analysis
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Forensic analysis failed: {str(e)}"
        )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
