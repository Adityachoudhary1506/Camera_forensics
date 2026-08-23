import os
import json
import time
import copy

import torch
import torch.nn as nn
import torch.optim as optim

from torch.utils.data import DataLoader, WeightedRandomSampler
from torchvision import datasets, transforms, models
from torchvision.models import EfficientNet_B0_Weights

from sklearn.metrics import classification_report, confusion_matrix
import numpy as np


# ============================================================
# CAMERA FORENSICS - 16 CLASS TRAINING
# WINDOWS + RTX 3050 VERSION
# ============================================================

print("=" * 70)
print("CAMERA FORENSICS - 16 CLASS EFFICIENTNET-B0")
print("=" * 70)


# ============================================================
# PATHS
# ============================================================

TRAIN_DIR = "expanded_dataset/train"
VAL_DIR = "expanded_dataset/val"

MODEL_DIR = "models"
RESULT_DIR = "results"

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "camera_model_16class.pth"
)

CLASS_NAMES_PATH = os.path.join(
    MODEL_DIR,
    "camera_classes_16.json"
)


# ============================================================
# CREATE DIRECTORIES
# ============================================================

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)


# ============================================================
# TRAINING CONFIGURATION
# ============================================================

IMAGE_SIZE = 224

# RTX 3050 6GB
BATCH_SIZE = 32

EPOCHS = 12

LEARNING_RATE = 0.0001

# IMPORTANT:
# Windows multiprocessing caused your previous error.
# Keep this at 0.
NUM_WORKERS = 0


# ============================================================
# DEVICE
# ============================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# GPU INFORMATION
# ============================================================

print("\nDevice:", DEVICE)

if torch.cuda.is_available():

    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )

    gpu_memory = (
        torch.cuda.get_device_properties(0)
        .total_memory
        / (1024 ** 3)
    )

    print(
        "GPU Memory:",
        f"{gpu_memory:.1f} GB"
    )

else:

    print("WARNING: CUDA GPU not available!")


# ============================================================
# IMAGE TRANSFORMS
# ============================================================

# IMPORTANT FOR FORENSICS:
# We keep augmentation relatively conservative.
# We don't want aggressive transformations to destroy
# camera-specific imaging artifacts.

train_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.RandomHorizontalFlip(
        p=0.5
    ),

    transforms.RandomRotation(
        degrees=5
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


val_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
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
# LOAD DATASETS
# ============================================================

print("\nLoading datasets...")

train_dataset = datasets.ImageFolder(
    TRAIN_DIR,
    transform=train_transform
)

val_dataset = datasets.ImageFolder(
    VAL_DIR,
    transform=val_transform
)


# ============================================================
# CLASS INFORMATION
# ============================================================

class_names = train_dataset.classes

num_classes = len(class_names)


print("\nClasses:")

for i, name in enumerate(class_names):

    print(
        f"{i:2d}: {name}"
    )


print(
    "\nNumber of classes:",
    num_classes
)

print(
    "Training images:",
    len(train_dataset)
)

print(
    "Validation images:",
    len(val_dataset)
)


# ============================================================
# VERIFY 16 CLASSES
# ============================================================

if num_classes != 16:

    raise RuntimeError(
        f"ERROR: Expected 16 classes, "
        f"but found {num_classes}"
    )


# Make sure train/validation class mapping
# is identical.

if train_dataset.class_to_idx != val_dataset.class_to_idx:

    raise RuntimeError(
        "ERROR: Train and validation class mappings differ!"
    )


# ============================================================
# SAVE CLASS MAPPING
# ============================================================

class_mapping = {
    "classes": class_names,
    "class_to_idx": train_dataset.class_to_idx
}


with open(
    CLASS_NAMES_PATH,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        class_mapping,
        f,
        indent=4
    )


print(
    "\nClass mapping saved:",
    CLASS_NAMES_PATH
)


# ============================================================
# SHOW CLASS DISTRIBUTION
# ============================================================

print("\n")
print("=" * 70)
print("TRAINING DISTRIBUTION")
print("=" * 70)


targets = np.array(
    train_dataset.targets
)


class_counts = np.bincount(
    targets,
    minlength=num_classes
)


for i, count in enumerate(class_counts):

    print(
        f"{i:2d} "
        f"{class_names[i]:28s}: "
        f"{count}"
    )


# ============================================================
# BALANCED SAMPLING
# ============================================================

# Your first 6 classes have approximately 700-850 images,
# while the new 10 classes have 220 images each.
#
# Weighted sampling prevents the larger classes from
# dominating the training process.

class_weights = 1.0 / class_counts


sample_weights = class_weights[
    targets
]


sample_weights = torch.DoubleTensor(
    sample_weights
)


sampler = WeightedRandomSampler(
    weights=sample_weights,
    num_samples=len(sample_weights),
    replacement=True
)


# ============================================================
# DATA LOADERS
# ============================================================

# IMPORTANT:
# num_workers=0 fixes the Windows multiprocessing error.

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    sampler=sampler,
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


# ============================================================
# LOAD EFFICIENTNET-B0
# ============================================================

print("\n")
print("=" * 70)
print("Loading EfficientNet-B0")
print("=" * 70)


weights = EfficientNet_B0_Weights.DEFAULT


model = models.efficientnet_b0(
    weights=weights
)


# ============================================================
# REPLACE CLASSIFIER
# ============================================================

in_features = model.classifier[
    1
].in_features


model.classifier[1] = nn.Linear(
    in_features,
    num_classes
)


model = model.to(DEVICE)


# ============================================================
# LOSS FUNCTION
# ============================================================

criterion = nn.CrossEntropyLoss()


# ============================================================
# OPTIMIZER
# ============================================================

optimizer = optim.AdamW(
    model.parameters(),
    lr=LEARNING_RATE,
    weight_decay=1e-4
)


# ============================================================
# LEARNING RATE SCHEDULER
# ============================================================

scheduler = optim.lr_scheduler.ReduceLROnPlateau(
    optimizer,
    mode="max",
    factor=0.5,
    patience=2
)


# ============================================================
# MIXED PRECISION
# ============================================================

USE_AMP = DEVICE.type == "cuda"


if USE_AMP:

    scaler = torch.amp.GradScaler(
        "cuda"
    )

else:

    scaler = None


print("\nMixed Precision:", USE_AMP)

print(
    "Batch Size:",
    BATCH_SIZE
)

print(
    "Epochs:",
    EPOCHS
)

print(
    "Learning Rate:",
    LEARNING_RATE
)

print(
    "DataLoader Workers:",
    NUM_WORKERS
)


# ============================================================
# TRAINING VARIABLES
# ============================================================

best_val_accuracy = 0.0

best_model_state = None

start_time = time.time()


# ============================================================
# TRAINING LOOP
# ============================================================

for epoch in range(EPOCHS):

    print("\n")
    print("=" * 70)

    print(
        f"Epoch {epoch + 1}/{EPOCHS}"
    )

    print("=" * 70)


    # ========================================================
    # TRAIN MODE
    # ========================================================

    model.train()


    running_loss = 0.0

    correct = 0

    total = 0


    # ========================================================
    # TRAIN BATCHES
    # ========================================================

    for batch_index, (images, labels) in enumerate(
        train_loader
    ):

        images = images.to(
            DEVICE,
            non_blocking=True
        )

        labels = labels.to(
            DEVICE,
            non_blocking=True
        )


        optimizer.zero_grad(
            set_to_none=True
        )


        # ----------------------------------------------------
        # MIXED PRECISION
        # ----------------------------------------------------

        if USE_AMP:

            with torch.amp.autocast(
                device_type="cuda"
            ):

                outputs = model(
                    images
                )

                loss = criterion(
                    outputs,
                    labels
                )


            scaler.scale(
                loss
            ).backward()


            scaler.step(
                optimizer
            )

            scaler.update()


        else:

            outputs = model(
                images
            )

            loss = criterion(
                outputs,
                labels
            )

            loss.backward()

            optimizer.step()


        # ----------------------------------------------------
        # LOSS
        # ----------------------------------------------------

        running_loss += (
            loss.item()
            * images.size(0)
        )


        # ----------------------------------------------------
        # ACCURACY
        # ----------------------------------------------------

        _, predicted = torch.max(
            outputs,
            1
        )


        total += labels.size(0)


        correct += (
            predicted == labels
        ).sum().item()


    # ========================================================
    # TRAIN RESULTS
    # ========================================================

    train_loss = (
        running_loss /
        total
    )


    train_accuracy = (
        100.0
        * correct
        / total
    )


    print(
        f"Train Loss: "
        f"{train_loss:.4f}"
    )

    print(
        f"Train Accuracy: "
        f"{train_accuracy:.2f}%"
    )


    # ========================================================
    # VALIDATION
    # ========================================================

    model.eval()


    val_loss_total = 0.0

    val_correct = 0

    val_total = 0


    validation_predictions = []

    validation_labels = []


    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(
                DEVICE,
                non_blocking=True
            )

            labels = labels.to(
                DEVICE,
                non_blocking=True
            )


            # ------------------------------------------------
            # MIXED PRECISION
            # ------------------------------------------------

            if USE_AMP:

                with torch.amp.autocast(
                    device_type="cuda"
                ):

                    outputs = model(
                        images
                    )

                    loss = criterion(
                        outputs,
                        labels
                    )

            else:

                outputs = model(
                    images
                )

                loss = criterion(
                    outputs,
                    labels
                )


            # ------------------------------------------------
            # LOSS
            # ------------------------------------------------

            val_loss_total += (
                loss.item()
                * images.size(0)
            )


            # ------------------------------------------------
            # PREDICTION
            # ------------------------------------------------

            _, predicted = torch.max(
                outputs,
                1
            )


            val_total += labels.size(0)


            val_correct += (
                predicted == labels
            ).sum().item()


            validation_predictions.extend(
                predicted.cpu().numpy()
            )


            validation_labels.extend(
                labels.cpu().numpy()
            )


    # ========================================================
    # VALIDATION RESULTS
    # ========================================================

    val_loss = (
        val_loss_total /
        val_total
    )


    val_accuracy = (
        100.0
        * val_correct
        / val_total
    )


    print(
        f"Val Loss: "
        f"{val_loss:.4f}"
    )

    print(
        f"Val Accuracy: "
        f"{val_accuracy:.2f}%"
    )


    # ========================================================
    # LEARNING RATE
    # ========================================================

    scheduler.step(
        val_accuracy
    )


    current_lr = optimizer.param_groups[
        0
    ]["lr"]


    print(
        f"Learning Rate: "
        f"{current_lr:.8f}"
    )


    # ========================================================
    # SAVE BEST MODEL
    # ========================================================

    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy


        best_model_state = copy.deepcopy(
            model.state_dict()
        )


        torch.save(
            {
                "model_state_dict":
                    model.state_dict(),

                "class_names":
                    class_names,

                "class_to_idx":
                    train_dataset.class_to_idx,

                "num_classes":
                    num_classes,

                "image_size":
                    IMAGE_SIZE,

                "best_val_accuracy":
                    best_val_accuracy
            },
            MODEL_PATH
        )


        print("\n✓ BEST MODEL SAVED!")

        print(
            f"✓ Best Validation Accuracy: "
            f"{best_val_accuracy:.2f}%"
        )


# ============================================================
# TRAINING FINISHED
# ============================================================

training_time = (
    time.time()
    - start_time
)


print("\n")
print("=" * 70)
print("TRAINING COMPLETE")
print("=" * 70)


print(
    f"Best Validation Accuracy: "
    f"{best_val_accuracy:.2f}%"
)


print(
    f"Training Time: "
    f"{training_time / 60:.2f} minutes"
)


print(
    "\nModel saved at:"
)

print(
    MODEL_PATH
)


# ============================================================
# LOAD BEST MODEL
# ============================================================

if best_model_state is not None:

    model.load_state_dict(
        best_model_state
    )

else:

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE
    )

    model.load_state_dict(
        checkpoint[
            "model_state_dict"
        ]
    )


# ============================================================
# FINAL VALIDATION
# ============================================================

print("\n")
print("=" * 70)
print("FINAL VALIDATION REPORT")
print("=" * 70)


model.eval()


final_predictions = []

final_labels = []


with torch.no_grad():

    for images, labels in val_loader:

        images = images.to(
            DEVICE,
            non_blocking=True
        )


        if USE_AMP:

            with torch.amp.autocast(
                device_type="cuda"
            ):

                outputs = model(
                    images
                )

        else:

            outputs = model(
                images
            )


        predictions = torch.argmax(
            outputs,
            dim=1
        )


        final_predictions.extend(
            predictions.cpu().numpy()
        )


        final_labels.extend(
            labels.numpy()
        )


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    final_labels,
    final_predictions,
    target_names=class_names,
    digits=4,
    zero_division=0
)


print(report)


# ============================================================
# CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    final_labels,
    final_predictions
)


cm_path = os.path.join(
    RESULT_DIR,
    "confusion_matrix_16class.npy"
)


np.save(
    cm_path,
    cm
)


# ============================================================
# SAVE REPORT
# ============================================================

report_path = os.path.join(
    RESULT_DIR,
    "classification_report_16class.txt"
)


with open(
    report_path,
    "w",
    encoding="utf-8"
) as f:

    f.write(
        "CAMERA FORENSICS - 16 CLASS MODEL\n"
    )

    f.write(
        "=" * 60
        + "\n\n"
    )

    f.write(
        f"Best Validation Accuracy: "
        f"{best_val_accuracy:.2f}%\n\n"
    )

    f.write(
        report
    )


# ============================================================
# FINAL INFORMATION
# ============================================================

print(
    "\nConfusion matrix saved:"
)

print(
    cm_path
)


print(
    "\nClassification report saved:"
)

print(
    report_path
)


print("\n")
print("=" * 70)
print("16-CLASS MODEL READY")
print("=" * 70)


print(
    "Model:",
    MODEL_PATH
)


print(
    "Classes:",
    num_classes
)


print(
    "Best Validation Accuracy:",
    f"{best_val_accuracy:.2f}%"
)


print("=" * 70)