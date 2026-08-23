import os
import csv
import json

import torch
import torch.nn as nn

from torchvision import transforms, models
from PIL import Image

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)

import numpy as np


# ============================================================
# CAMERA FORENSICS
# EVALUATE 2640 NEW TEST IMAGES
# ============================================================

print("=" * 70)
print("CAMERA FORENSICS - 2640 IMAGE TEST EVALUATION")
print("=" * 70)


# ============================================================
# PATHS
# ============================================================

MODEL_PATH = "models/camera_model_16class.pth"

TEST_DIR = "dataset_new/test"

LABEL_FILE = "expanded_dataset/new_test_labels.csv"

RESULT_DIR = "results"

os.makedirs(
    RESULT_DIR,
    exist_ok=True
)


# ============================================================
# DEVICE
# ============================================================

DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


print("\nDevice:", DEVICE)

if torch.cuda.is_available():

    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )


# ============================================================
# LOAD MODEL CHECKPOINT
# ============================================================

print("\nLoading model...")

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)


class_names = checkpoint[
    "class_names"
]

num_classes = checkpoint[
    "num_classes"
]

image_size = checkpoint.get(
    "image_size",
    224
)


print(
    "Classes:",
    num_classes
)

print("\nClass mapping:")

for i, name in enumerate(class_names):

    print(
        f"{i:2d}: {name}"
    )


# ============================================================
# CREATE MODEL
# ============================================================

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


model.load_state_dict(
    checkpoint[
        "model_state_dict"
    ]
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
# LOAD TEST LABELS
# ============================================================

print("\nLoading test labels...")

ground_truth = {}


with open(
    LABEL_FILE,
    "r",
    encoding="utf-8-sig"
) as f:

    reader = csv.DictReader(f)

    for row in reader:

        filename = row[
            "fname"
        ].strip()

        camera = row[
            "camera"
        ].strip()

        ground_truth[
            filename
        ] = camera


print(
    "Ground truth images:",
    len(ground_truth)
)


# ============================================================
# VERIFY TEST DIRECTORY
# ============================================================

if not os.path.exists(TEST_DIR):

    raise FileNotFoundError(
        f"Test directory not found: {TEST_DIR}"
    )


# ============================================================
# GET TEST IMAGES
# ============================================================

image_files = []

valid_extensions = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp"
}


for filename in os.listdir(
    TEST_DIR
):

    extension = os.path.splitext(
        filename
    )[1].lower()

    if extension in valid_extensions:

        image_files.append(
            filename
        )


image_files.sort()


print(
    "Test images found:",
    len(image_files)
)


# ============================================================
# CHECK LABEL MATCH
# ============================================================

missing_labels = []

for filename in image_files:

    if filename not in ground_truth:

        missing_labels.append(
            filename
        )


if missing_labels:

    print(
        "\nWARNING:"
    )

    print(
        "Images without labels:",
        len(missing_labels)
    )

    print(
        missing_labels[:10]
    )


# ============================================================
# PREDICTION
# ============================================================

print("\n")
print("=" * 70)
print("RUNNING PREDICTIONS")
print("=" * 70)


all_true = []

all_pred = []

all_confidence = []

results = []


total_images = len(image_files)


with torch.no_grad():

    for index, filename in enumerate(
        image_files,
        start=1
    ):

        image_path = os.path.join(
            TEST_DIR,
            filename
        )


        try:

            image = Image.open(
                image_path
            ).convert(
                "RGB"
            )


            image_tensor = transform(
                image
            )


            image_tensor = image_tensor.unsqueeze(
                0
            )


            image_tensor = image_tensor.to(
                DEVICE
            )


            outputs = model(
                image_tensor
            )


            probabilities = torch.softmax(
                outputs,
                dim=1
            )


            confidence, prediction = torch.max(
                probabilities,
                dim=1
            )


            predicted_index = (
                prediction.item()
            )


            predicted_camera = class_names[
                predicted_index
            ]


            confidence_value = (
                confidence.item()
                * 100
            )


            true_camera = ground_truth.get(
                filename,
                "UNKNOWN"
            )


            all_pred.append(
                predicted_camera
            )


            if true_camera != "UNKNOWN":

                all_true.append(
                    true_camera
                )


                all_confidence.append(
                    confidence_value
                )


            results.append({

                "filename":
                    filename,

                "actual":
                    true_camera,

                "predicted":
                    predicted_camera,

                "confidence":
                    confidence_value,

                "correct":
                    predicted_camera
                    == true_camera

            })


            if (
                index % 100 == 0
                or index == total_images
            ):

                print(
                    f"Processed "
                    f"{index}/{total_images}"
                )


        except Exception as e:

            print(
                f"\nERROR processing "
                f"{filename}: {e}"
            )


# ============================================================
# FILTER VALID RESULTS
# ============================================================

valid_results = [
    r for r in results
    if r["actual"] != "UNKNOWN"
]


true_labels = [
    r["actual"]
    for r in valid_results
]


predicted_labels = [
    r["predicted"]
    for r in valid_results
]


confidences = [
    r["confidence"]
    for r in valid_results
]


# ============================================================
# TEST ACCURACY
# ============================================================

test_accuracy = accuracy_score(
    true_labels,
    predicted_labels
)


print("\n")
print("=" * 70)
print("FINAL TEST RESULTS")
print("=" * 70)


print(
    "\nImages evaluated:",
    len(valid_results)
)


print(
    "\nTEST ACCURACY:",
    f"{test_accuracy * 100:.2f}%"
)


print(
    "\nAverage Confidence:",
    f"{np.mean(confidences):.2f}%"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

print("\n")
print("=" * 70)
print("CLASSIFICATION REPORT")
print("=" * 70)


report = classification_report(
    true_labels,
    predicted_labels,
    labels=class_names,
    target_names=class_names,
    digits=4,
    zero_division=0
)


print(report)


# ============================================================
# CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    true_labels,
    predicted_labels,
    labels=class_names
)


cm_path = os.path.join(
    RESULT_DIR,
    "test_confusion_matrix_2640.npy"
)


np.save(
    cm_path,
    cm
)


print(
    "\nConfusion matrix saved:",
    cm_path
)


# ============================================================
# SAVE PREDICTIONS CSV
# ============================================================

prediction_csv = os.path.join(
    RESULT_DIR,
    "test_predictions_2640.csv"
)


with open(
    prediction_csv,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.writer(f)

    writer.writerow([
        "filename",
        "actual",
        "predicted",
        "confidence",
        "correct"
    ])


    for r in results:

        writer.writerow([

            r["filename"],

            r["actual"],

            r["predicted"],

            f"{r['confidence']:.2f}",

            r["correct"]

        ])


print(
    "Predictions saved:",
    prediction_csv
)


# ============================================================
# SAVE REPORT
# ============================================================

report_file = os.path.join(
    RESULT_DIR,
    "test_classification_report_2640.txt"
)


with open(
    report_file,
    "w",
    encoding="utf-8"
) as f:

    f.write(
        "CAMERA FORENSICS - 2640 TEST RESULTS\n"
    )

    f.write(
        "=" * 60
        + "\n\n"
    )

    f.write(
        f"Images evaluated: "
        f"{len(valid_results)}\n"
    )

    f.write(
        f"Test Accuracy: "
        f"{test_accuracy * 100:.2f}%\n"
    )

    f.write(
        f"Average Confidence: "
        f"{np.mean(confidences):.2f}%\n\n"
    )

    f.write(
        report
    )


print(
    "Report saved:",
    report_file
)


# ============================================================
# SHOW WRONG PREDICTIONS
# ============================================================

wrong_predictions = [

    r for r in valid_results
    if not r["correct"]

]


print("\n")
print("=" * 70)
print("WRONG PREDICTIONS")
print("=" * 70)


print(
    "Incorrect:",
    len(wrong_predictions)
)


print(
    "Correct:",
    len(valid_results)
    - len(wrong_predictions)
)


print("\nFirst 20 mistakes:")


for r in wrong_predictions[:20]:

    print(

        f"{r['filename']} | "

        f"Actual: {r['actual']} | "

        f"Predicted: {r['predicted']} | "

        f"Confidence: "
        f"{r['confidence']:.2f}%"

    )


# ============================================================
# COMPLETE
# ============================================================

print("\n")
print("=" * 70)
print("2640 IMAGE EVALUATION COMPLETE")
print("=" * 70)

print(
    f"TEST ACCURACY: "
    f"{test_accuracy * 100:.2f}%"
)

print(
    "Model:",
    MODEL_PATH
)

print(
    "Test dataset:",
    TEST_DIR
)

print("=" * 70)