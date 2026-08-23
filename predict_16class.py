import os
import torch
import torch.nn as nn

from PIL import Image
from torchvision import transforms, models


# ============================================================
# CAMERA FORENSICS - 16 CLASS PREDICTION
# ============================================================

MODEL_PATH = "models/camera_model_16class.pth"

DEFAULT_IMAGE_SIZE = 224

# IMPORTANT:
# This is NOT true statistical certainty.
# It is only a warning threshold.
UNKNOWN_THRESHOLD = 50.0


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
# DEVICE
# ============================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


print("=" * 70)
print("CAMERA FORENSICS - 16 CLASS PREDICTION")
print("=" * 70)

print("\nDevice:", DEVICE)

if torch.cuda.is_available():
    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )


# ============================================================
# LOAD CHECKPOINT
# ============================================================

print("\nLoading trained model...")

if not os.path.exists(MODEL_PATH):

    raise FileNotFoundError(
        f"Model not found: {MODEL_PATH}"
    )


checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)


class_names = checkpoint["class_names"]

num_classes = checkpoint["num_classes"]

image_size = checkpoint.get(
    "image_size",
    DEFAULT_IMAGE_SIZE
)


print(
    "Number of classes:",
    num_classes
)

print(
    "Image size:",
    image_size
)


# ============================================================
# CHECK CLASS MAPPING
# ============================================================

print("\nSupported cameras:")

for i, camera in enumerate(class_names):

    manufacturer = MANUFACTURERS.get(
        camera,
        "Unknown"
    )

    print(
        f"{i:2d}: {camera:28s} ({manufacturer})"
    )


# ============================================================
# CREATE EFFICIENTNET-B0
# ============================================================

model = models.efficientnet_b0(
    weights=None
)


in_features = model.classifier[1].in_features


model.classifier[1] = nn.Linear(
    in_features,
    num_classes
)


model.load_state_dict(
    checkpoint["model_state_dict"]
)


model = model.to(DEVICE)

model.eval()


print("\nModel loaded successfully.")


# ============================================================
# VALIDATION TRANSFORM
# ============================================================

# MUST MATCH TRAINING VALIDATION TRANSFORM

transform = transforms.Compose([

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
# PREDICTION FUNCTION
# ============================================================

def predict_image(image_path):

    if not os.path.exists(image_path):

        print("\nERROR: Image not found:")
        print(image_path)

        return


    # ========================================================
    # LOAD IMAGE
    # ========================================================

    try:

        image = Image.open(
            image_path
        ).convert("RGB")

    except Exception as e:

        print("\nERROR opening image:")
        print(e)

        return


    # ========================================================
    # ORIGINAL IMAGE INFORMATION
    # ========================================================

    original_width, original_height = image.size

    print("\n")
    print("=" * 70)
    print("FORENSIC ANALYSIS")
    print("=" * 70)

    print("\nInput:")
    print(image_path)

    print(
        f"Original image size: "
        f"{original_width} x {original_height}"
    )


    # ========================================================
    # PREPROCESS
    # ========================================================

    image_tensor = transform(
        image
    )


    image_tensor = image_tensor.unsqueeze(
        0
    )


    image_tensor = image_tensor.to(
        DEVICE
    )


    # ========================================================
    # MODEL INFERENCE
    # ========================================================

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


    # ========================================================
    # TOP PREDICTION
    # ========================================================

    predicted_index = (
        top_indices[0][0].item()
    )


    predicted_camera = class_names[
        predicted_index
    ]


    confidence = (
        top_probabilities[0][0].item()
        * 100
    )


    manufacturer = MANUFACTURERS.get(
        predicted_camera,
        "Unknown"
    )


    # ========================================================
    # RESULT
    # ========================================================

    print("\n")
    print("-" * 70)
    print("PRIMARY RESULT")
    print("-" * 70)

    print(
        f"\nManufacturer : {manufacturer}"
    )

    print(
        f"Camera/Model : {predicted_camera}"
    )

    print(
        f"Confidence   : {confidence:.2f}%"
    )


    # ========================================================
    # CONFIDENCE INTERPRETATION
    # ========================================================

    print("\nConfidence interpretation:")

    if confidence < UNKNOWN_THRESHOLD:

        print(
            "⚠ LOW CONFIDENCE"
        )

        print(
            "The image may not strongly match "
            "the supported camera classes."
        )

    elif confidence < 80:

        print(
            "⚠ MODERATE CONFIDENCE"
        )

        print(
            "Treat the prediction as tentative."
        )

    elif confidence < 95:

        print(
            "✓ HIGH MODEL CONFIDENCE"
        )

        print(
            "The image strongly matches one "
            "of the supported classes."
        )

    else:

        print(
            "✓ VERY HIGH MODEL CONFIDENCE"
        )

        print(
            "The model strongly favors this class."
        )


    # ========================================================
    # TOP 5
    # ========================================================

    print("\n")
    print("-" * 70)
    print("TOP 5 CAMERA PREDICTIONS")
    print("-" * 70)

    for rank in range(
        len(top_indices[0])
    ):

        index = (
            top_indices[0][rank].item()
        )

        camera = class_names[index]

        probability = (
            top_probabilities[0][rank].item()
            * 100
        )

        maker = MANUFACTURERS.get(
            camera,
            "Unknown"
        )

        print(
            f"{rank + 1}. "
            f"{camera:28s} "
            f"{probability:7.2f}% "
            f"| {maker}"
        )


    # ========================================================
    # FORENSIC EXPLANATION
    # ========================================================

    print("\n")
    print("-" * 70)
    print("FORENSIC ANALYSIS FEATURES")
    print("-" * 70)

    print(
        "✓ Pixel-level image characteristics"
    )

    print(
        "✓ Sensor/image noise patterns"
    )

    print(
        "✓ Camera imaging pipeline traces"
    )

    print(
        "✓ Demosaicing/compression characteristics"
    )

    print(
        "✓ Deep-learning visual representation"
    )


    # ========================================================
    # IMPORTANT FORENSIC DISCLAIMER
    # ========================================================

    print("\n")
    print("-" * 70)
    print("FORENSIC NOTE")
    print("-" * 70)

    print(
        "This model is trained on 16 known camera classes."
    )

    print(
        "A prediction does NOT prove the physical camera"
    )

    print(
        "with absolute certainty."
    )

    print(
        "Forensic conclusions should be supported by"
    )

    print(
        "additional evidence and validation."
    )


    print("\n")
    print("=" * 70)


# ============================================================
# MAIN LOOP
# ============================================================

if __name__ == "__main__":

    while True:

        print("\n")

        image_path = input(
            "Enter image path "
            "(or type 'exit'): "
        ).strip()


        if image_path.lower() == "exit":

            print(
                "\nExiting Camera Forensics..."
            )

            break


        # Remove quotes from pasted Windows paths

        image_path = image_path.strip('"')
        image_path = image_path.strip("'")


        predict_image(
            image_path
        )