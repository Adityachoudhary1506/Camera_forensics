import cv2
import numpy as np
from pathlib import Path
from tqdm import tqdm


SOURCE = Path("dataset")
OUTPUT = Path("dataset_forensic")

SPLITS = [
    "train",
    "val",
    "test"
]

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp"
}


def create_residual(image_path, output_path):

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_COLOR
    )

    if image is None:
        return False

    image = image.astype(
        np.float32
    )

    # Gaussian low-pass filtering
    blurred = cv2.GaussianBlur(
        image,
        (5, 5),
        0
    )

    # High-frequency residual
    residual = (
        image - blurred
    )

    # Shift around zero
    residual = (
        residual + 128
    )

    residual = np.clip(
        residual,
        0,
        255
    )

    residual = residual.astype(
        np.uint8
    )

    # Save
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cv2.imwrite(
        str(output_path),
        residual
    )

    return True


# ============================================================
# PROCESS DATASET
# ============================================================

total = 0
successful = 0
failed = 0


for split in SPLITS:

    split_path = SOURCE / split

    if not split_path.exists():

        print(
            f"Skipping missing split: {split}"
        )

        continue


    classes = [
        p for p in split_path.iterdir()
        if p.is_dir()
    ]


    for class_dir in classes:

        images = [
            p for p in class_dir.rglob("*")
            if p.is_file()
            and p.suffix.lower()
            in IMAGE_EXTENSIONS
        ]


        print(
            f"\nProcessing {split}/{class_dir.name}"
        )

        for image_path in tqdm(
            images
        ):

            relative_path = (
                image_path.relative_to(
                    SOURCE
                )
            )

            output_path = (
                OUTPUT / relative_path
            )

            total += 1

            try:

                success = create_residual(
                    image_path,
                    output_path
                )

                if success:
                    successful += 1
                else:
                    failed += 1

            except Exception as e:

                failed += 1

                print(
                    f"\nError: {image_path}"
                )

                print(e)


print("\n" + "=" * 60)

print(
    "FORENSIC RESIDUAL DATASET COMPLETE"
)

print("=" * 60)

print(
    f"Total images : {total}"
)

print(
    f"Successful   : {successful}"
)

print(
    f"Failed       : {failed}"
)

print(
    f"Output       : {OUTPUT}"
)