import os
import numpy as np
import torch
import torch.nn as nn
import streamlit as st

from PIL import Image, ImageFilter
from torchvision import transforms, models


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_PATH = "models/camera_model_16class.pth"

DEFAULT_IMAGE_SIZE = 224

UNKNOWN_THRESHOLD = 50.0


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Camera Forensics",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# MANUFACTURER MAPPING
# ============================================================

MANUFACTURERS = {
    "HTC-1-M7": "HTC",
    "LG-Nexus-5x": "LG",

    "Motog64_5G": "Motorola",
    "Motog85_5G": "Motorola",
    "Motorola-Droid-Maxx": "Motorola",
    "Motorola-Nexus-6": "Motorola",
    "Motorola-X": "Motorola",

    "Nothing_A001": "Nothing",

    "Realme8_Pro": "Realme",

    "Redmi14C_5G": "Xiaomi",

    "Samsung-Galaxy-Note3": "Samsung",
    "Samsung-Galaxy-S4": "Samsung",

    "Sony-NEX-7": "Sony",

    "Xiaomi_M2101K6P": "Xiaomi",

    "iPhone-4s": "Apple",
    "iPhone-6": "Apple"
}


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    device = torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    if not os.path.exists(MODEL_PATH):

        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    # --------------------------------------------------------
    # Load EXACT checkpoint used by predict_16class.py
    # --------------------------------------------------------

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=device
    )

    class_names = checkpoint["class_names"]

    num_classes = checkpoint["num_classes"]

    image_size = checkpoint.get(
        "image_size",
        DEFAULT_IMAGE_SIZE
    )

    # --------------------------------------------------------
    # Create EXACT EfficientNet-B0 architecture
    # --------------------------------------------------------

    model = models.efficientnet_b0(
        weights=None
    )

    in_features = model.classifier[
        1
    ].in_features

    model.classifier[1] = nn.Linear(
        in_features,
        num_classes
    )

    # --------------------------------------------------------
    # Load trained weights
    # --------------------------------------------------------

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model = model.to(device)

    model.eval()

    return (
        model,
        class_names,
        num_classes,
        image_size,
        device
    )


# ============================================================
# EXACT PREPROCESSING FROM TRAINING
# ============================================================

def create_transform(image_size):

    return transforms.Compose([

        transforms.Resize(
            (image_size, image_size)
        ),

        transforms.ToTensor(),

        transforms.Normalize(

            mean=[
                0.485,
                0.456,
                0.406
            ],

            std=[
                0.229,
                0.224,
                0.225
            ]
        )
    ])


# ============================================================
# PREDICTION
# ============================================================

def predict_image(
    image,
    model,
    class_names,
    num_classes,
    image_size,
    device
):

    # IMPORTANT:
    # This is the SAME preprocessing as CLI predictor.

    transform = create_transform(
        image_size
    )

    image_tensor = transform(
        image
    )

    image_tensor = image_tensor.unsqueeze(
        0
    )

    image_tensor = image_tensor.to(
        device
    )

    # --------------------------------------------------------
    # Inference
    # --------------------------------------------------------

    with torch.no_grad():

        outputs = model(
            image_tensor
        )

        probabilities = torch.softmax(
            outputs,
            dim=1
        )

        top_probabilities, top_indices = torch.topk(
            probabilities,
            k=min(5, num_classes),
            dim=1
        )

    # --------------------------------------------------------
    # Convert predictions
    # --------------------------------------------------------

    predictions = []

    for i in range(
        top_indices.shape[1]
    ):

        index = top_indices[
            0, i
        ].item()

        camera = class_names[
            index
        ]

        confidence = (
            top_probabilities[
                0, i
            ].item()
            * 100
        )

        manufacturer = MANUFACTURERS.get(
            camera,
            "Unknown"
        )

        predictions.append({

            "index": index,

            "camera": camera,

            "manufacturer": manufacturer,

            "confidence": confidence

        })

    return predictions


# ============================================================
# NOISE RESIDUAL
# ============================================================

def generate_noise_residual(image):

    gray = image.convert(
        "L"
    )

    blurred = gray.filter(
        ImageFilter.GaussianBlur(
            radius=2
        )
    )

    original = np.asarray(
        gray,
        dtype=np.float32
    )

    smooth = np.asarray(
        blurred,
        dtype=np.float32
    )

    residual = np.abs(
        original - smooth
    )

    minimum = residual.min()

    maximum = residual.max()

    if maximum > minimum:

        residual = (
            (residual - minimum)
            /
            (maximum - minimum)
            * 255
        )

    else:

        residual = np.zeros_like(
            residual
        )

    residual = residual.astype(
        np.uint8
    )

    return Image.fromarray(
        residual
    )


# ============================================================
# LOAD MODEL
# ============================================================

try:

    (
        model,
        class_names,
        num_classes,
        image_size,
        device

    ) = load_model()

except Exception as e:

    st.error(
        f"Model loading failed: {e}"
    )

    st.stop()


# ============================================================
# HEADER
# ============================================================

st.title(
    "🔬 Camera Forensics"
)

st.markdown(
    """
### AI-Based Camera Manufacturer & Model Identification

**Metadata-independent camera attribution using image-content
features and forensic residual analysis.**
"""
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header(
        "⚙️ System Information"
    )

    st.write(
        "**Architecture:** EfficientNet-B0"
    )

    st.write(
        "**Camera Classes:** 16"
    )

    st.write(
        "**Validation Accuracy:** 89.98%"
    )

    st.write(
        f"**Input Size:** {image_size} × {image_size}"
    )

    st.write(
        f"**Device:** {device}"
    )

    if torch.cuda.is_available():

        st.success(
            "GPU acceleration enabled"
        )

        st.write(
            f"**GPU:** "
            f"{torch.cuda.get_device_name(0)}"
        )

    else:

        st.warning(
            "Running on CPU"
        )

    st.divider()

    st.subheader(
        "Supported Manufacturers"
    )

    st.write(
        """
🍎 Apple

📱 Motorola

📱 Samsung

📱 Xiaomi

📷 Sony

📱 HTC

📱 LG

📱 Realme

📱 Nothing
"""
    )


# ============================================================
# MODEL DETAILS
# ============================================================

with st.expander(
    "View trained camera classes"
):

    for i, camera in enumerate(
        class_names
    ):

        manufacturer = MANUFACTURERS.get(
            camera,
            "Unknown"
        )

        st.write(
            f"**{i}. {camera}** — {manufacturer}"
        )


# ============================================================
# UPLOAD
# ============================================================

st.divider()

uploaded_file = st.file_uploader(

    "📤 Upload an image for forensic analysis",

    type=[
        "jpg",
        "jpeg",
        "png",
        "tif",
        "tiff",
        "webp"
    ]
)


# ============================================================
# MAIN ANALYSIS
# ============================================================

if uploaded_file is not None:

    try:

        image = Image.open(
            uploaded_file
        ).convert(
            "RGB"
        )

    except Exception as e:

        st.error(
            f"Could not open image: {e}"
        )

        st.stop()


    # --------------------------------------------------------
    # IMAGE INFORMATION
    # --------------------------------------------------------

    width, height = image.size

    st.divider()

    st.subheader(
        "📷 Input Image"
    )

    image_col, info_col = st.columns(
        [2, 1]
    )

    with image_col:

        st.image(
            image,
            caption="Uploaded evidence image",
            use_container_width=True
        )

    with info_col:

        st.markdown(
            "### Image Information"
        )

        st.write(
            f"**Format:** {uploaded_file.type}"
        )

        st.write(
            f"**Resolution:** {width} × {height}"
        )

        st.write(
            f"**File size:** "
            f"{uploaded_file.size / 1024:.1f} KB"
        )

        st.write(
            "**EXIF used:** No"
        )


    # ========================================================
    # PREDICTION
    # ========================================================

    st.divider()

    with st.spinner(
        "🔍 Performing forensic camera analysis..."
    ):

        predictions = predict_image(

            image,

            model,

            class_names,

            num_classes,

            image_size,

            device
        )


    best = predictions[0]

    camera = best["camera"]

    manufacturer = best["manufacturer"]

    confidence = best["confidence"]


    # ========================================================
    # PRIMARY RESULT
    # ========================================================

    st.subheader(
        "🎯 Camera Identification Result"
    )

    result_col1, result_col2, result_col3 = st.columns(
        3
    )

    with result_col1:

        st.metric(
            "Manufacturer",
            manufacturer
        )

    with result_col2:

        st.metric(
            "Camera / Device",
            camera
        )

    with result_col3:

        st.metric(
            "Model Score",
            f"{confidence:.2f}%"
        )


    if confidence < UNKNOWN_THRESHOLD:

        st.warning(
            """
            ⚠️ Low model score.

            This image may not strongly match one of
            the 16 supported camera classes.
            """
        )

    elif confidence < 80:

        st.info(
            """
            Moderate model score. Treat the result
            as a tentative attribution.
            """
        )

    else:

        st.success(
            """
            ✓ Strong model match within the
            supported camera classes.
            """
        )


    # ========================================================
    # TOP 5
    # ========================================================

    st.divider()

    st.subheader(
        "🏆 Top 5 Camera Candidates"
    )

    for rank, result in enumerate(
        predictions,
        start=1
    ):

        col1, col2, col3 = st.columns(
            [0.7, 4, 3]
        )

        with col1:

            st.markdown(
                f"### {rank}"
            )

        with col2:

            st.markdown(
                f"**{result['camera']}**"
            )

            st.caption(
                result["manufacturer"]
            )

        with col3:

            st.progress(
                min(
                    result["confidence"] / 100,
                    1.0
                )
            )

            st.caption(
                f"{result['confidence']:.2f}%"
            )


    # ========================================================
    # FORENSIC RESIDUAL
    # ========================================================

    st.divider()

    st.subheader(
        "🔍 Forensic Noise Residual Analysis"
    )

    with st.spinner(
        "Extracting high-frequency image residual..."
    ):

        residual = generate_noise_residual(
            image
        )


    residual_col1, residual_col2 = st.columns(
        2
    )

    with residual_col1:

        st.image(
            image,
            caption="Original Evidence",
            use_container_width=True
        )

    with residual_col2:

        st.image(
            residual,
            caption="High-Frequency Residual",
            use_container_width=True
        )


    st.info(
        """
        The residual visualization suppresses much of the
        low-frequency scene content and highlights
        high-frequency variations. It is presented as
        supporting forensic evidence; it is not itself
        the trained camera classifier.
        """
    )


    # ========================================================
    # FORENSIC EVIDENCE
    # ========================================================

    st.divider()

    st.subheader(
        "🧪 Forensic Evidence Pipeline"
    )

    c1, c2, c3, c4, c5 = st.columns(
        5
    )

    with c1:

        st.success(
            "✓ Image"
        )

        st.caption(
            "Loaded"
        )

    with c2:

        st.success(
            "✓ Pixel"
        )

        st.caption(
            "Features"
        )

    with c3:

        st.success(
            "✓ Deep"
        )

        st.caption(
            "Features"
        )

    with c4:

        st.success(
            "✓ Camera"
        )

        st.caption(
            "Attribution"
        )

    with c5:

        st.success(
            "✓ Noise"
        )

        st.caption(
            "Residual"
        )


    # ========================================================
    # FORENSIC REPORT
    # ========================================================

    st.divider()

    st.subheader(
        "📋 Forensic Analysis Report"
    )

    report = f"""
CAMERA FORENSICS REPORT
=======================

Input image:
{uploaded_file.name}

Image resolution:
{width} x {height}

Metadata used:
No

Model:
EfficientNet-B0

Supported camera classes:
16

Predicted manufacturer:
{manufacturer}

Predicted camera/device:
{camera}

Model score:
{confidence:.2f}%

Top candidates:
"""

    for rank, result in enumerate(
        predictions,
        start=1
    ):

        report += (
            f"\n{rank}. "
            f"{result['camera']} - "
            f"{result['confidence']:.2f}%"
        )


    st.code(
        report,
        language="text"
    )


    # ========================================================
    # DISCLAIMER
    # ========================================================

    st.warning(
        """
        ⚠️ Forensic interpretation:

        This system performs camera attribution from
        image content using a model trained on 16 known
        camera/device classes.

        A model score is not absolute proof of the
        physical camera. Real forensic conclusions should
        be supported by additional evidence, controlled
        validation, and expert examination.
        """
    )


# ============================================================
# EMPTY STATE
# ============================================================

else:

    st.info(
        """
        👆 Upload a JPG, PNG, TIFF, or WEBP image to begin
        camera forensic analysis.
        """
    )

    st.markdown(
        """
        ### What this system analyzes

        🔹 Pixel-level image characteristics

        🔹 Camera imaging pipeline patterns

        🔹 Learned camera-specific visual features

        🔹 High-frequency noise residuals

        🔹 Camera/device classification

        🔹 Manufacturer attribution
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Camera Forensics • Metadata-independent image analysis • Hackathon Prototype"
)