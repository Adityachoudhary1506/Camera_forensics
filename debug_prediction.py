import torch
import torch.nn as nn

from PIL import Image
from torchvision import transforms, models

MODEL_PATH = "models/camera_model_16class.pth"

IMAGE_PATH = r"dataset\test\Redmi14C_5G\IMG_20250724_140920.jpg"

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("=" * 70)
print("DIRECT MODEL DIAGNOSTIC")
print("=" * 70)

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)

class_names = checkpoint["class_names"]
num_classes = checkpoint["num_classes"]
image_size = checkpoint["image_size"]

print("Device:", DEVICE)
print("Image size:", image_size)
print("Classes:", class_names)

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

image = Image.open(
    IMAGE_PATH
).convert("RGB")

print("Image size:", image.size)

tensor = transform(
    image
).unsqueeze(0).to(DEVICE)

print(
    "Tensor shape:",
    tensor.shape
)

with torch.no_grad():

    output = model(tensor)

    probabilities = torch.softmax(
        output,
        dim=1
    )

    values, indices = torch.topk(
        probabilities,
        5,
        dim=1
    )

print()
print("=" * 70)
print("RESULT")
print("=" * 70)

for i in range(5):

    index = indices[0][i].item()

    probability = (
        values[0][i].item() * 100
    )

    print(
        f"{i+1}. "
        f"{class_names[index]:28s} "
        f"{probability:.4f}%"
    )

print("=" * 70)