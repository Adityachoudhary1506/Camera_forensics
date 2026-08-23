import os
import shutil
import random
import csv
from pathlib import Path
from collections import Counter

# ============================================================
# CAMERA FORENSICS - 16 CLASS DATASET PREPARATION
# ============================================================

RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

OLD_DATASET = Path("dataset")
NEW_DATASET = Path("dataset_new")
OUTPUT_DATASET = Path("expanded_dataset")

NEW_TEST = NEW_DATASET / "test"
SUBMISSION_FILE = NEW_DATASET / "sample_submission.csv"

# ------------------------------------------------------------
# 16 CLASSES
# ------------------------------------------------------------

CLASSES = [
    "Motog64_5G",
    "Motog85_5G",
    "Nothing_A001",
    "Realme8_Pro",
    "Redmi14C_5G",
    "Xiaomi_M2101K6P",

    "HTC-1-M7",
    "iPhone-4s",
    "iPhone-6",
    "LG-Nexus-5x",
    "Motorola-Droid-Maxx",
    "Motorola-Nexus-6",
    "Motorola-X",
    "Samsung-Galaxy-Note3",
    "Samsung-Galaxy-S4",
    "Sony-NEX-7"
]

# Existing 6 classes
OLD_CLASSES = CLASSES[:6]

# New 10 classes
NEW_CLASSES = CLASSES[6:]

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp"
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_images(folder):
    """Return all supported image files in a folder."""
    if not folder.exists():
        return []

    return [
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS
    ]


def copy_images(images, destination):
    """Copy images into destination."""
    destination.mkdir(parents=True, exist_ok=True)

    copied = 0

    for image in images:
        target = destination / image.name

        # Avoid unnecessary overwrite
        if not target.exists():
            shutil.copy2(image, target)

        copied += 1

    return copied


def clean_output():
    """Create a fresh expanded dataset."""
    if OUTPUT_DATASET.exists():
        print("\nRemoving old expanded_dataset...")
        shutil.rmtree(OUTPUT_DATASET)

    (OUTPUT_DATASET / "train").mkdir(parents=True)
    (OUTPUT_DATASET / "val").mkdir(parents=True)


# ============================================================
# START
# ============================================================

print("=" * 70)
print("CAMERA FORENSICS - 16 CLASS DATASET PREPARATION")
print("=" * 70)

clean_output()

print("\nClasses:")
for i, cls in enumerate(CLASSES):
    print(f"{i:2d}: {cls}")


# ============================================================
# PART 1
# COPY EXISTING 6 CLASSES
# ============================================================

print("\n")
print("=" * 70)
print("PART 1 - EXISTING SCIMD-6 DATA")
print("=" * 70)

for cls in OLD_CLASSES:

    print(f"\nProcessing: {cls}")

    old_train = OLD_DATASET / "train" / cls
    old_val = OLD_DATASET / "val" / cls

    if not old_train.exists():
        print(f"ERROR: Missing {old_train}")
        continue

    if not old_val.exists():
        print(f"ERROR: Missing {old_val}")
        continue

    train_images = get_images(old_train)
    val_images = get_images(old_val)

    train_destination = OUTPUT_DATASET / "train" / cls
    val_destination = OUTPUT_DATASET / "val" / cls

    train_count = copy_images(
        train_images,
        train_destination
    )

    val_count = copy_images(
        val_images,
        val_destination
    )

    print(f"Train copied: {train_count}")
    print(f"Val copied  : {val_count}")


# ============================================================
# PART 2
# NEW 10 CLASSES
# 80% TRAIN / 20% VALIDATION
# ============================================================

print("\n")
print("=" * 70)
print("PART 2 - NEW 10 CAMERA CLASSES")
print("=" * 70)

for cls in NEW_CLASSES:

    print(f"\nProcessing: {cls}")

    source_folder = NEW_DATASET / "train" / cls

    if not source_folder.exists():
        print(f"ERROR: Missing {source_folder}")
        continue

    images = get_images(source_folder)

    print(f"Total images: {len(images)}")

    # Shuffle deterministically
    random.shuffle(images)

    split_index = int(len(images) * 0.80)

    train_images = images[:split_index]
    val_images = images[split_index:]

    train_destination = OUTPUT_DATASET / "train" / cls
    val_destination = OUTPUT_DATASET / "val" / cls

    train_count = copy_images(
        train_images,
        train_destination
    )

    val_count = copy_images(
        val_images,
        val_destination
    )

    print(f"Train: {train_count}")
    print(f"Val  : {val_count}")


# ============================================================
# PART 3
# READ NEW TEST LABELS
# ============================================================

print("\n")
print("=" * 70)
print("PART 3 - NEW TEST LABELS")
print("=" * 70)

if not SUBMISSION_FILE.exists():

    print("ERROR: sample_submission.csv not found!")

else:

    test_labels = {}

    with open(
        SUBMISSION_FILE,
        "r",
        encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(f)

        print("CSV columns:", reader.fieldnames)

        for row in reader:

            filename = row["fname"].strip()
            camera = row["camera"].strip()

            test_labels[filename] = camera

    print(f"Test labels loaded: {len(test_labels)}")

    # Save a clean copy for our evaluation script
    evaluation_file = OUTPUT_DATASET / "new_test_labels.csv"

    with open(
        evaluation_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.writer(f)

        writer.writerow(["fname", "camera"])

        for filename, camera in test_labels.items():
            writer.writerow([filename, camera])

    print(f"Saved labels: {evaluation_file}")


# ============================================================
# PART 4
# DATASET SUMMARY
# ============================================================

print("\n")
print("=" * 70)
print("FINAL DATASET SUMMARY")
print("=" * 70)

total_train = 0
total_val = 0

for i, cls in enumerate(CLASSES):

    train_folder = OUTPUT_DATASET / "train" / cls
    val_folder = OUTPUT_DATASET / "val" / cls

    train_count = len(get_images(train_folder))
    val_count = len(get_images(val_folder))

    total_train += train_count
    total_val += val_count

    print(
        f"{i:2d} | "
        f"{cls:28s} | "
        f"Train: {train_count:4d} | "
        f"Val: {val_count:4d}"
    )

print("-" * 70)

print(f"TOTAL TRAIN: {total_train}")
print(f"TOTAL VAL  : {total_val}")

print("\n")
print("=" * 70)
print("DATASET PREPARATION COMPLETE")
print("=" * 70)

print("\nOutput:")
print(OUTPUT_DATASET)

print("\n16 Classes:")
for i, cls in enumerate(CLASSES):
    print(f"{i}: {cls}")

print("\nNew test images:")
print("dataset_new/test")

print("\nNew test labels:")
print("expanded_dataset/new_test_labels.csv")