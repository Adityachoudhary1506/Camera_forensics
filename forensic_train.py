import os
import copy
import time

import torch
import torch.nn as nn
import torch.optim as optim

from torchvision import datasets, transforms, models
from torch.utils.data import Dataset, DataLoader

from PIL import Image

from sklearn.metrics import classification_report, confusion_matrix

import matplotlib.pyplot as plt


# ============================================================
# CONFIG
# ============================================================

DATA_RGB = "dataset"
DATA_NOISE = "dataset_forensic"

MODEL_DIR = "models"
RESULTS_DIR = "results"

IMAGE_SIZE = 224

BATCH_SIZE = 16

EPOCHS = 8

LEARNING_RATE = 0.0001

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available()
    else "cpu"
)


print("=" * 70)
print("CAMERA FORENSICS - RGB + NOISE FUSION MODEL")
print("=" * 70)

print("Device:", DEVICE)

if torch.cuda.is_available():

    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )

    print(
        "VRAM:",
        round(
            torch.cuda.get_device_properties(0)
            .total_memory / 1024**3,
            2
        ),
        "GB"
    )


os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ============================================================
# TRANSFORMS
# ============================================================

train_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.RandomHorizontalFlip(
        p=0.5
    ),

    transforms.RandomRotation(
        5
    ),

    transforms.ColorJitter(
        brightness=0.15,
        contrast=0.15,
        saturation=0.10
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])


test_transform = transforms.Compose([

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
# CUSTOM DATASET
# ============================================================

class RGBNoiseDataset(Dataset):

    def __init__(
        self,
        rgb_root,
        noise_root,
        transform=None
    ):

        self.rgb_root = rgb_root
        self.noise_root = noise_root
        self.transform = transform

        self.rgb_dataset = datasets.ImageFolder(
            rgb_root
        )

        self.classes = (
            self.rgb_dataset.classes
        )

        self.class_to_idx = (
            self.rgb_dataset.class_to_idx
        )

        self.samples = (
            self.rgb_dataset.samples
        )


    def __len__(self):

        return len(self.samples)


    def __getitem__(self, index):

        rgb_path, label = (
            self.samples[index]
        )

        # --------------------------------
        # RGB IMAGE
        # --------------------------------

        rgb_image = Image.open(
            rgb_path
        ).convert("RGB")


        # --------------------------------
        # FIND CORRESPONDING NOISE IMAGE
        # --------------------------------

        relative_path = os.path.relpath(
            rgb_path,
            self.rgb_root
        )

        noise_path = os.path.join(
            self.noise_root,
            relative_path
        )


        noise_image = Image.open(
            noise_path
        ).convert("RGB")


        # --------------------------------
        # TRANSFORM
        # --------------------------------

        if self.transform:

            rgb_image = self.transform(
                rgb_image
            )

            noise_image = self.transform(
                noise_image
            )


        return (
            rgb_image,
            noise_image,
            label
        )


# ============================================================
# DATASETS
# ============================================================

train_dataset = RGBNoiseDataset(

    os.path.join(
        DATA_RGB,
        "train"
    ),

    os.path.join(
        DATA_NOISE,
        "train"
    ),

    train_transform
)


val_dataset = RGBNoiseDataset(

    os.path.join(
        DATA_RGB,
        "val"
    ),

    os.path.join(
        DATA_NOISE,
        "val"
    ),

    test_transform
)


test_dataset = RGBNoiseDataset(

    os.path.join(
        DATA_RGB,
        "test"
    ),

    os.path.join(
        DATA_NOISE,
        "test"
    ),

    test_transform
)


classes = train_dataset.classes

NUM_CLASSES = len(classes)


print("\nClasses:")

for i, name in enumerate(classes):

    print(
        i,
        ":",
        name
    )


print("\nDataset sizes:")

print(
    "Train:",
    len(train_dataset)
)

print(
    "Validation:",
    len(val_dataset)
)

print(
    "Test:",
    len(test_dataset)
)


# ============================================================
# DATALOADERS
# ============================================================

train_loader = DataLoader(

    train_dataset,

    batch_size=BATCH_SIZE,

    shuffle=True,

    num_workers=0,

    pin_memory=True
)


val_loader = DataLoader(

    val_dataset,

    batch_size=BATCH_SIZE,

    shuffle=False,

    num_workers=0,

    pin_memory=True
)


test_loader = DataLoader(

    test_dataset,

    batch_size=BATCH_SIZE,

    shuffle=False,

    num_workers=0,

    pin_memory=True
)


# ============================================================
# RGB BRANCH
# ============================================================

print("\nLoading RGB EfficientNet...")

rgb_model = models.efficientnet_b0(
    weights=models.EfficientNet_B0_Weights.DEFAULT
)

rgb_features = (
    rgb_model.classifier[1].in_features
)

rgb_model.classifier = nn.Identity()

rgb_model = rgb_model.to(
    DEVICE
)


# ============================================================
# FORENSIC CNN
# ============================================================

class ForensicCNN(nn.Module):

    def __init__(self):

        super().__init__()

        self.features = nn.Sequential(

            nn.Conv2d(
                3,
                32,
                kernel_size=3,
                padding=1
            ),

            nn.BatchNorm2d(
                32
            ),

            nn.ReLU(),

            nn.MaxPool2d(
                2
            ),


            nn.Conv2d(
                32,
                64,
                kernel_size=3,
                padding=1
            ),

            nn.BatchNorm2d(
                64
            ),

            nn.ReLU(),

            nn.MaxPool2d(
                2
            ),


            nn.Conv2d(
                64,
                128,
                kernel_size=3,
                padding=1
            ),

            nn.BatchNorm2d(
                128
            ),

            nn.ReLU(),

            nn.MaxPool2d(
                2
            ),


            nn.Conv2d(
                128,
                256,
                kernel_size=3,
                padding=1
            ),

            nn.BatchNorm2d(
                256
            ),

            nn.ReLU(),

            nn.AdaptiveAvgPool2d(
                (1, 1)
            )

        )


    def forward(self, x):

        x = self.features(x)

        x = torch.flatten(
            x,
            1
        )

        return x


forensic_model = ForensicCNN().to(
    DEVICE
)


FORENSIC_FEATURES = 256


# ============================================================
# FUSION CLASSIFIER
# ============================================================

classifier = nn.Sequential(

    nn.Linear(
        rgb_features + FORENSIC_FEATURES,
        512
    ),

    nn.ReLU(),

    nn.Dropout(
        0.4
    ),

    nn.Linear(
        512,
        NUM_CLASSES
    )

).to(
    DEVICE
)


# ============================================================
# OPTIMIZER
# ============================================================

parameters = list(
    rgb_model.parameters()
)

parameters += list(
    forensic_model.parameters()
)

parameters += list(
    classifier.parameters()
)


optimizer = optim.AdamW(

    parameters,

    lr=LEARNING_RATE,

    weight_decay=1e-4
)


criterion = nn.CrossEntropyLoss()


scheduler = optim.lr_scheduler.CosineAnnealingLR(

    optimizer,

    T_max=EPOCHS
)


# ============================================================
# TRAINING
# ============================================================

best_accuracy = 0

best_state = None

start_time = time.time()


for epoch in range(EPOCHS):

    print("\n" + "=" * 70)

    print(
        f"Epoch {epoch + 1}/{EPOCHS}"
    )

    print("=" * 70)


    # --------------------------------
    # TRAIN
    # --------------------------------

    rgb_model.train()

    forensic_model.train()

    classifier.train()


    running_loss = 0

    correct = 0

    total = 0


    for rgb, noise, labels in train_loader:

        rgb = rgb.to(
            DEVICE,
            non_blocking=True
        )

        noise = noise.to(
            DEVICE,
            non_blocking=True
        )

        labels = labels.to(
            DEVICE,
            non_blocking=True
        )


        optimizer.zero_grad()


        rgb_features_out = (
            rgb_model(rgb)
        )


        forensic_features_out = (
            forensic_model(noise)
        )


        combined = torch.cat(

            [
                rgb_features_out,
                forensic_features_out
            ],

            dim=1

        )


        outputs = classifier(
            combined
        )


        loss = criterion(
            outputs,
            labels
        )


        loss.backward()

        optimizer.step()


        running_loss += (
            loss.item()
            * labels.size(0)
        )


        predictions = (
            outputs.argmax(
                dim=1
            )
        )


        total += labels.size(0)

        correct += (
            predictions == labels
        ).sum().item()


    train_loss = (
        running_loss / total
    )

    train_accuracy = (
        correct / total
    ) * 100


    # --------------------------------
    # VALIDATION
    # --------------------------------

    rgb_model.eval()

    forensic_model.eval()

    classifier.eval()


    val_correct = 0

    val_total = 0

    val_loss_total = 0


    with torch.no_grad():

        for rgb, noise, labels in val_loader:

            rgb = rgb.to(
                DEVICE,
                non_blocking=True
            )

            noise = noise.to(
                DEVICE,
                non_blocking=True
            )

            labels = labels.to(
                DEVICE,
                non_blocking=True
            )


            rgb_features_out = (
                rgb_model(rgb)
            )


            forensic_features_out = (
                forensic_model(noise)
            )


            combined = torch.cat(

                [
                    rgb_features_out,
                    forensic_features_out
                ],

                dim=1

            )


            outputs = classifier(
                combined
            )


            loss = criterion(
                outputs,
                labels
            )


            val_loss_total += (
                loss.item()
                * labels.size(0)
            )


            predictions = (
                outputs.argmax(
                    dim=1
                )
            )


            val_total += (
                labels.size(0)
            )


            val_correct += (
                predictions == labels
            ).sum().item()


    val_loss = (
        val_loss_total / val_total
    )

    val_accuracy = (
        val_correct / val_total
    ) * 100


    scheduler.step()


    print(
        f"Train Loss: {train_loss:.4f}"
    )

    print(
        f"Train Accuracy: "
        f"{train_accuracy:.2f}%"
    )

    print(
        f"Val Loss: {val_loss:.4f}"
    )

    print(
        f"Val Accuracy: "
        f"{val_accuracy:.2f}%"
    )


    # --------------------------------
    # SAVE BEST
    # --------------------------------

    if val_accuracy > best_accuracy:

        best_accuracy = val_accuracy

        best_state = {

            "rgb_model":
                copy.deepcopy(
                    rgb_model.state_dict()
                ),

            "forensic_model":
                copy.deepcopy(
                    forensic_model.state_dict()
                ),

            "classifier":
                copy.deepcopy(
                    classifier.state_dict()
                ),

            "classes":
                classes
        }


        torch.save(

            best_state,

            os.path.join(
                MODEL_DIR,
                "forensic_fusion_model.pth"
            )
        )


        print(
            f"✓ Best forensic model saved: "
            f"{best_accuracy:.2f}%"
        )


# ============================================================
# LOAD BEST MODEL
# ============================================================

checkpoint = torch.load(

    os.path.join(
        MODEL_DIR,
        "forensic_fusion_model.pth"
    ),

    map_location=DEVICE
)


rgb_model.load_state_dict(
    checkpoint["rgb_model"]
)

forensic_model.load_state_dict(
    checkpoint["forensic_model"]
)

classifier.load_state_dict(
    checkpoint["classifier"]
)


# ============================================================
# FINAL TEST
# ============================================================

rgb_model.eval()

forensic_model.eval()

classifier.eval()


all_predictions = []

all_labels = []


with torch.no_grad():

    for rgb, noise, labels in test_loader:

        rgb = rgb.to(
            DEVICE
        )

        noise = noise.to(
            DEVICE
        )

        labels = labels.to(
            DEVICE
        )


        rgb_features_out = (
            rgb_model(rgb)
        )


        forensic_features_out = (
            forensic_model(noise)
        )


        combined = torch.cat(

            [
                rgb_features_out,
                forensic_features_out
            ],

            dim=1

        )


        outputs = classifier(
            combined
        )


        predictions = (
            outputs.argmax(
                dim=1
            )
        )


        all_predictions.extend(
            predictions.cpu().numpy()
        )

        all_labels.extend(
            labels.cpu().numpy()
        )


# ============================================================
# RESULTS
# ============================================================

print("\n" + "=" * 70)

print("FORENSIC FUSION FINAL TEST")

print("=" * 70)


report = classification_report(

    all_labels,

    all_predictions,

    target_names=classes,

    digits=4

)


print(report)


cm = confusion_matrix(

    all_labels,

    all_predictions

)


plt.figure(
    figsize=(10, 8)
)

plt.imshow(cm)

plt.title(
    "Forensic Fusion Confusion Matrix"
)

plt.xlabel(
    "Predicted"
)

plt.ylabel(
    "Actual"
)

plt.xticks(
    range(NUM_CLASSES),
    classes,
    rotation=45,
    ha="right"
)

plt.yticks(
    range(NUM_CLASSES),
    classes
)


for i in range(NUM_CLASSES):

    for j in range(NUM_CLASSES):

        plt.text(
            j,
            i,
            cm[i, j],
            ha="center",
            va="center"
        )


plt.tight_layout()


plt.savefig(

    os.path.join(
        RESULTS_DIR,
        "forensic_confusion_matrix.png"
    ),

    dpi=200

)


plt.close()


elapsed = (
    time.time() - start_time
) / 60


print(
    f"\nBest Validation Accuracy: "
    f"{best_accuracy:.2f}%"
)

print(
    f"Training Time: "
    f"{elapsed:.2f} minutes"
)

print(
    "\nModel saved:"
)

print(
    "models/forensic_fusion_model.pth"
)
