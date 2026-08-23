import torch
import torch.nn as nn

from torchvision import transforms, models

from PIL import Image


# ============================================================
# SETTINGS
# ============================================================

MODEL_PATH = "models/best_camera_model.pth"

IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available()
    else "cpu"
)


# ============================================================
# LOAD CHECKPOINT
# ============================================================

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)

class_names = checkpoint["class_names"]


print("Classes:")

for i, name in enumerate(class_names):
    print(i, name)


# ============================================================
# LOAD MODEL
# ============================================================

model = models.efficientnet_b0(
    weights=None
)

num_features = (
    model.classifier[1].in_features
)

model.classifier[1] = nn.Linear(
    num_features,
    len(class_names)
)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model = model.to(
    DEVICE
)

model.eval()


# ============================================================
# TRANSFORM
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        [0.485, 0.456, 0.406],

        [0.229, 0.224, 0.225]
    )
])


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict(image_path):

    image = Image.open(
        image_path
    ).convert("RGB")


    image_tensor = transform(
        image
    ).unsqueeze(0)


    image_tensor = image_tensor.to(
        DEVICE
    )


    with torch.no_grad():

        outputs = model(
            image_tensor
        )

        probabilities = torch.softmax(
            outputs,
            dim=1
        )


        confidence, predicted = torch.max(
            probabilities,
            1
        )


    predicted_class = (
        class_names[predicted.item()]
    )

    confidence_value = (
        confidence.item() * 100
    )


    return (
        predicted_class,
        confidence_value
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    image_path = input(
        "\nEnter image path: "
    ).strip()

    prediction, confidence = predict(
        image_path
    )

    print("\n" + "=" * 50)

    print(
        "Predicted Phone:",
        prediction
    )

    print(
        f"Confidence: {confidence:.2f}%"
    )

    print("=" * 50)