import os
import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms, models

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

class CameraModelPredictor:
    """
    Singleton wrapper around the PyTorch EfficientNet-B0 camera classification model.
    Loads weights once at application initialization to prevent redundant checkpoint loading per request.
    """
    def __init__(self, model_path: str = "models/camera_model_16class.pth"):
        self.model_path = model_path
        
        # Automatic GPU/CPU device selection
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"[ModelPredictor] Selected compute device: {self.device}")

        if not os.path.exists(self.model_path):
            root_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), self.model_path)
            if os.path.exists(root_path):
                self.model_path = root_path
            else:
                raise FileNotFoundError(f"Model checkpoint not found at: {model_path}")

        print(f"[ModelPredictor] Loading checkpoint: {self.model_path}")
        checkpoint = torch.load(self.model_path, map_location=self.device)

        self.class_names = checkpoint["class_names"]
        self.num_classes = checkpoint["num_classes"]
        self.image_size = checkpoint.get("image_size", 224)

        # Log checkpoint inspection details
        print(f"[ModelPredictor] Checkpoint path       : {self.model_path}")
        print(f"[ModelPredictor] Checkpoint num_classes : {self.num_classes}")
        print(f"[ModelPredictor] Checkpoint image_size  : {self.image_size}")
        print(f"[ModelPredictor] Checkpoint class_names : {self.class_names}")

        # Construct exact EfficientNet-B0 architecture matching training
        self.model = models.efficientnet_b0(weights=None)
        in_features = self.model.classifier[1].in_features
        self.model.classifier[1] = nn.Linear(in_features, self.num_classes)

        # Load weights
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.model = self.model.to(self.device)
        self.model.eval()

        # Exact PyTorch validation preprocessing transform
        self.transform = transforms.Compose([
            transforms.Resize((self.image_size, self.image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        print(f"[ModelPredictor] Successfully loaded model state_dict for {self.num_classes} camera classes.")

    def predict(self, pil_image: Image.Image, top_k: int = 5):
        """
        Runs model inference on a PIL image using pixel-level visual features.
        Never relies on EXIF or image file metadata.
        """
        orig_w, orig_h = pil_image.size
        rgb_image = pil_image.convert("RGB")

        # Apply exact normalization transform & add batch dimension
        tensor = self.transform(rgb_image).unsqueeze(0).to(self.device)

        # Logging raw tensor diagnostic stats (Checkpoint 7)
        print("\n--- INFERENCE DIAGNOSTIC LOG ---")
        print(f"Original Image Dimensions : {orig_w} x {orig_h}")
        print(f"Processed Tensor Shape    : {tensor.shape}")
        print(f"Tensor Dtype              : {tensor.dtype}")
        print(f"Tensor Min Value          : {tensor.min().item():.4f}")
        print(f"Tensor Max Value          : {tensor.max().item():.4f}")
        print(f"Model Device              : {self.device}")

        # Forward pass in inference mode
        with torch.no_grad():
            outputs = self.model(tensor)
            probabilities = torch.softmax(outputs, dim=1)
            top_probs, top_indices = torch.topk(probabilities, k=min(top_k, self.num_classes), dim=1)

        # Top prediction details
        top_idx = top_indices[0][0].item()
        top_class = self.class_names[top_idx]
        top_confidence = round(float(top_probs[0][0].item() * 100), 4)
        top_manufacturer = MANUFACTURERS.get(top_class, "Unknown")

        print(f"Predicted Class Index     : {top_idx}")
        print(f"Predicted Class Name      : {top_class}")
        print(f"Predicted Confidence      : {top_confidence:.4f}%")
        print("Top 5 Raw Probabilities   :")
        for rank in range(min(5, self.num_classes)):
            idx = top_indices[0][rank].item()
            prob = top_probs[0][rank].item() * 100
            print(f"  {rank+1}. Index {idx:2d} | Class: {self.class_names[idx]:25s} | Prob: {prob:.4f}%")
        print("--------------------------------\n")

        # Calculate probability margin between top-1 and top-2
        second_prob = float(top_probs[0][1].item() * 100) if len(top_probs[0]) > 1 else 0.0
        confidence_margin = round(top_confidence - second_prob, 4)

        # Configurable conservative thresholds
        UNKNOWN_THRESHOLD = 50.0 # Min top-1 softmax probability %
        MARGIN_THRESHOLD = 15.0  # Min margin % between top-1 and top-2

        if top_confidence < UNKNOWN_THRESHOLD or confidence_margin < MARGIN_THRESHOLD:
            assessment = "POSSIBLY UNSUPPORTED CAMERA"
            assessment_style = "warning"
            caution_message = "Model confidence or probability margin is insufficient to confidently attribute this image to one of the supported camera classes."
        else:
            assessment = "SUPPORTED CAMERA"
            assessment_style = "success"
            caution_message = "Image exhibits strong visual feature signature matching a supported camera profile."

        # Build list of top predictions
        top_predictions = []
        for i in range(len(top_indices[0])):
            idx = top_indices[0][i].item()
            cls_name = self.class_names[idx]
            conf = round(float(top_probs[0][i].item() * 100), 4)
            top_predictions.append({
                "rank": i + 1,
                "camera_model": cls_name,
                "manufacturer": MANUFACTURERS.get(cls_name, "Unknown"),
                "confidence": conf
            })

        return {
            "predicted_index": top_idx,
            "camera_model": top_class,
            "manufacturer": top_manufacturer,
            "confidence": top_confidence,
            "confidence_margin": confidence_margin,
            "assessment": assessment,
            "assessment_style": assessment_style,
            "caution_message": caution_message,
            "top_predictions": top_predictions
        }

# Global singleton predictor instance
predictor_instance = None

def get_predictor(model_path: str = "models/camera_model_16class.pth") -> CameraModelPredictor:
    global predictor_instance
    if predictor_instance is None:
        predictor_instance = CameraModelPredictor(model_path=model_path)
    return predictor_instance
