import random
import shutil
from pathlib import Path

# ==============================
# SETTINGS
# ==============================

SEED = 42
random.seed(SEED)

SOURCE = Path("SCIMD-6") / "SCIMD-6"
OUTPUT = Path("dataset")

CLASSES = [
    "Motog64_5G",
    "Motog85_5G",
    "Nothing_A001",
    "Realme8_Pro",
    "Redmi14C_5G",
    "Xiaomi_M2101K6P"
]

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp"
}


# ==============================
# CREATE OUTPUT FOLDERS
# ==============================

for split in ["train", "val", "test"]:
    for class_name in CLASSES:
        (OUTPUT / split / class_name).mkdir(
            parents=True,
            exist_ok=True
        )


# ==============================
# PROCESS EACH PHONE MODEL
# ==============================

for class_name in CLASSES:

    source_dir = SOURCE / class_name

    if not source_dir.exists():
        print(f"ERROR: Missing folder: {source_dir}")
        continue

    images = [
        p for p in source_dir.rglob("*")
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTENSIONS
    ]

    random.shuffle(images)

    total = len(images)

    train_end = int(total * TRAIN_RATIO)
    val_end = int(total * (TRAIN_RATIO + VAL_RATIO))

    train_images = images[:train_end]
    val_images = images[train_end:val_end]
    test_images = images[val_end:]

    print("\n================================")
    print(class_name)
    print("================================")
    print("Total :", total)
    print("Train :", len(train_images))
    print("Val   :", len(val_images))
    print("Test  :", len(test_images))

    splits = {
        "train": train_images,
        "val": val_images,
        "test": test_images
    }

    for split_name, split_images in splits.items():

        destination = OUTPUT / split_name / class_name

        for image_path in split_images:

            destination_file = destination / image_path.name

            shutil.copy2(
                image_path,
                destination_file
            )


print("\n================================")
print("DATASET PREPARATION COMPLETE")
print("================================")