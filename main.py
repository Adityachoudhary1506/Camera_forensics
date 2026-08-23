import os
import json
import datetime

import numpy as np
import torch
import torch.nn as nn

from PIL import Image, ImageFilter
from torchvision import transforms, models


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_PATH = "models/camera_model_16class.pth"

RESULTS_DIR = "forensic_reports"

IMAGE_SIZE = 224

# IMPORTANT:
# This is only a warning threshold.
# Confidence does NOT prove forensic certainty.
UNKNOWN_THRESHOLD = 50.0


# ============================================================
# MANUFACTURER DATABASE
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
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    print("\nLoading forensic model...")

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE
    )

    class_names = checkpoint["class_names"]

    num_classes = checkpoint["num_classes"]

    image_size = checkpoint.get(
        "image_size",
        IMAGE_SIZE
    )

    # Same architecture used during training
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

    model = model.to(
        DEVICE
    )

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

    print("Model loaded successfully.")

    print(
        "Classes:",
        num_classes
    )

    print(
        "Validation Accuracy:",
        checkpoint.get(
            "best_val_accuracy",
            "N/A"
        )
    )

    return (
        model,
        class_names,
        transform,
        image_size
    )


# ============================================================
# IMAGE STATISTICS
# ============================================================

def image_statistics(image):

    array = np.asarray(
        image
    ).astype(
        np.float32
    )

    mean_value = float(
        array.mean()
    )

    std_value = float(
        array.std()
    )

    minimum = int(
        array.min()
    )

    maximum = int(
        array.max()
    )

    width, height = image.size

    return {

        "width": width,

        "height": height,

        "mean_pixel": mean_value,

        "pixel_std": std_value,

        "min_pixel": minimum,

        "max_pixel": maximum
    }


# ============================================================
# NOISE RESIDUAL
# ============================================================

def generate_noise_residual(
    image,
    output_path
):

    gray = image.convert(
        "L"
    )

    # Low-frequency image estimate
    blurred = gray.filter(
        ImageFilter.GaussianBlur(
            radius=2
        )
    )

    original = np.asarray(
        gray,
        dtype=np.float32
    )

    smooth = np.asarray(
        blurred,
        dtype=np.float32
    )

    # High-frequency residual
    residual = (
        original - smooth
    )

    residual_abs = np.abs(
        residual
    )

    min_value = residual_abs.min()

    max_value = residual_abs.max()

    if max_value > min_value:

        normalized = (

            (residual_abs - min_value)
            /
            (max_value - min_value)
            *
            255

        )

    else:

        normalized = np.zeros_like(
            residual_abs
        )

    normalized = normalized.astype(
        np.uint8
    )

    residual_image = Image.fromarray(
        normalized
    )

    residual_image.save(
        output_path
    )

    noise_mean = float(
        residual.mean()
    )

    noise_std = float(
        residual.std()
    )

    return {

        "noise_mean": noise_mean,

        "noise_std": noise_std
    }


# ============================================================
# MODEL PREDICTION
# ============================================================

def predict_image(
    image,
    model,
    class_names,
    transform
):

    image_tensor = transform(
        image
    )

    image_tensor = image_tensor.unsqueeze(
        0
    )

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

        top_probabilities, top_indices = torch.topk(

            probabilities,

            k=min(
                5,
                len(class_names)
            ),

            dim=1
        )

    results = []

    for i in range(
        top_indices.shape[1]
    ):

        index = top_indices[
            0,
            i
        ].item()

        camera = class_names[
            index
        ]

        confidence = (

            top_probabilities[
                0,
                i
            ].item()
            *
            100

        )

        manufacturer = MANUFACTURERS.get(
            camera,
            "Unknown"
        )

        results.append({

            "rank": i + 1,

            "camera": camera,

            "manufacturer": manufacturer,

            "confidence": confidence

        })

    return results


# ============================================================
# SAVE JSON REPORT
# ============================================================

def save_json_report(
    image_path,
    results,
    statistics,
    noise,
    report_path
):

    best = results[0]

    report = {

        "timestamp":
            datetime.datetime.now().isoformat(),

        "input_image":
            image_path,

        "predicted_manufacturer":
            best["manufacturer"],

        "predicted_camera":
            best["camera"],

        "confidence":
            best["confidence"],

        "top_predictions":
            results,

        "image_statistics":
            statistics,

        "noise_analysis":
            noise,

        "model":
            "EfficientNet-B0",

        "number_of_classes":
            16,

        "metadata_used":
            False,

        "note":
            "Prediction is model-based camera attribution "
            "and should not be treated as absolute forensic proof."
    }

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            report,
            f,
            indent=4
        )


# ============================================================
# SAVE TEXT REPORT
# ============================================================

def save_text_report(
    image_path,
    results,
    statistics,
    noise,
    report_path
):

    best = results[0]

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            "=" * 70
            + "\n"
        )

        f.write(
            "DIGITAL CAMERA FORENSICS REPORT\n"
        )

        f.write(
            "=" * 70
            + "\n\n"
        )

        f.write(
            f"Analysis Time : "
            f"{datetime.datetime.now()}\n"
        )

        f.write(
            f"Input Image   : "
            f"{image_path}\n\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "PRIMARY RESULT\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            f"Manufacturer : "
            f"{best['manufacturer']}\n"
        )

        f.write(
            f"Camera Model : "
            f"{best['camera']}\n"
        )

        f.write(
            f"Confidence   : "
            f"{best['confidence']:.4f}%\n\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "TOP 5 PREDICTIONS\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        for result in results:

            f.write(

                f"{result['rank']}. "
                f"{result['camera']} | "
                f"{result['manufacturer']} | "
                f"{result['confidence']:.4f}%\n"

            )

        f.write("\n")

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "IMAGE STATISTICS\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            f"Width       : "
            f"{statistics['width']}\n"
        )

        f.write(
            f"Height      : "
            f"{statistics['height']}\n"
        )

        f.write(
            f"Mean Pixel  : "
            f"{statistics['mean_pixel']:.4f}\n"
        )

        f.write(
            f"Pixel Std   : "
            f"{statistics['pixel_std']:.4f}\n"
        )

        f.write(
            f"Min Pixel   : "
            f"{statistics['min_pixel']}\n"
        )

        f.write(
            f"Max Pixel   : "
            f"{statistics['max_pixel']}\n\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "NOISE RESIDUAL ANALYSIS\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            f"Noise Mean : "
            f"{noise['noise_mean']:.6f}\n"
        )

        f.write(
            f"Noise Std  : "
            f"{noise['noise_std']:.6f}\n\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "FORENSIC FEATURES\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "[+] Pixel-level characteristics\n"
        )

        f.write(
            "[+] Sensor/image noise patterns\n"
        )

        f.write(
            "[+] Camera imaging pipeline traces\n"
        )

        f.write(
            "[+] Demosaicing/compression characteristics\n"
        )

        f.write(
            "[+] Deep-learning feature representation\n\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "FORENSIC LIMITATION\n"
        )

        f.write(
            "-" * 70
            + "\n"
        )

        f.write(
            "This system performs closed-set camera attribution\n"
        )

        f.write(
            "among the 16 camera classes used during training.\n"
        )

        f.write(
            "The prediction does not prove the physical camera\n"
        )

        f.write(
            "with absolute certainty.\n"
        )

        f.write(
            "Additional forensic evidence should be considered.\n"
        )

        f.write(
            "\n"
            + "=" * 70
            + "\n"
        )


# ============================================================
# MAIN FORENSIC ANALYSIS
# ============================================================

def analyze_image(
    image_path,
    model,
    class_names,
    transform
):

    if not os.path.exists(
        image_path
    ):

        print(
            "\nERROR: Image not found:"
        )

        print(
            image_path
        )

        return

    try:

        image = Image.open(
            image_path
        ).convert(
            "RGB"
        )

    except Exception as e:

        print(
            "\nERROR opening image:"
        )

        print(e)

        return


    # --------------------------------------------------------
    # CREATE REPORT DIRECTORY
    # --------------------------------------------------------

    os.makedirs(
        RESULTS_DIR,
        exist_ok=True
    )


    base_name = os.path.splitext(
        os.path.basename(
            image_path
        )
    )[0]


    residual_path = os.path.join(

        RESULTS_DIR,

        base_name
        +
        "_noise_residual.png"

    )


    json_path = os.path.join(

        RESULTS_DIR,

        base_name
        +
        "_report.json"

    )


    text_path = os.path.join(

        RESULTS_DIR,

        base_name
        +
        "_report.txt"

    )


    # --------------------------------------------------------
    # PREDICTION
    # --------------------------------------------------------

    results = predict_image(

        image,

        model,

        class_names,

        transform

    )


    best = results[0]


    # --------------------------------------------------------
    # STATISTICS
    # --------------------------------------------------------

    statistics = image_statistics(
        image
    )


    # --------------------------------------------------------
    # NOISE
    # --------------------------------------------------------

    noise = generate_noise_residual(

        image,

        residual_path

    )


    # --------------------------------------------------------
    # UNKNOWN CHECK
    # --------------------------------------------------------

    if best["confidence"] < UNKNOWN_THRESHOLD:

        status = (
            "UNKNOWN / LOW CONFIDENCE"
        )

    else:

        status = (
            "SUPPORTED CAMERA CLASS"
        )


    # ========================================================
    # DISPLAY
    # ========================================================

    print("\n")

    print(
        "=" * 70
    )

    print(
        "DIGITAL CAMERA FORENSICS"
    )

    print(
        "=" * 70
    )

    print()

    print(
        "Input:"
    )

    print(
        image_path
    )

    print()

    print(
        "Original Image:"
    )

    print(
        f"{image.size[0]} x {image.size[1]}"
    )


    print("\n")

    print(
        "-" * 70
    )

    print(
        "PRIMARY RESULT"
    )

    print(
        "-" * 70
    )

    print(
        f"Manufacturer : "
        f"{best['manufacturer']}"
    )

    print(
        f"Camera/Model : "
        f"{best['camera']}"
    )

    print(
        f"Confidence   : "
        f"{best['confidence']:.4f}%"
    )

    print(
        f"Status       : "
        f"{status}"
    )


    # ========================================================
    # TOP 5
    # ========================================================

    print("\n")

    print(
        "-" * 70
    )

    print(
        "TOP 5 CAMERA PREDICTIONS"
    )

    print(
        "-" * 70
    )

    for result in results:

        print(

            f"{result['rank']}. "
            f"{result['camera']:28s} "
            f"{result['confidence']:8.4f}% "
            f"| {result['manufacturer']}"

        )


    # ========================================================
    # FORENSIC FEATURES
    # ========================================================

    print("\n")

    print(
        "-" * 70
    )

    print(
        "FORENSIC ANALYSIS"
    )

    print(
        "-" * 70
    )

    print(
        "✓ Pixel-level image characteristics"
    )

    print(
        "✓ Sensor/image noise residual"
    )

    print(
        "✓ Camera imaging pipeline patterns"
    )

    print(
        "✓ Demosaicing/compression traces"
    )

    print(
        "✓ Deep-learning feature representation"
    )


    print("\n")

    print(
        "Noise residual standard deviation:"
    )

    print(
        f"{noise['noise_std']:.6f}"
    )


    # ========================================================
    # REPORT FILES
    # ========================================================

    save_json_report(

        image_path,

        results,

        statistics,

        noise,

        json_path

    )


    save_text_report(

        image_path,

        results,

        statistics,

        noise,

        text_path

    )


    print("\n")

    print(
        "-" * 70
    )

    print(
        "REPORTS GENERATED"
    )

    print(
        "-" * 70
    )

    print(
        "Text Report:"
    )

    print(
        text_path
    )

    print()

    print(
        "JSON Report:"
    )

    print(
        json_path
    )

    print()

    print(
        "Noise Residual:"
    )

    print(
        residual_path
    )


    print("\n")

    print(
        "=" * 70
    )


# ============================================================
# PROGRAM
# ============================================================

def main():

    print(
        "\n"
        + "=" * 70
    )

    print(
        "      DIGITAL CAMERA FORENSICS SYSTEM"
    )

    print(
        "=" * 70
    )


    print(
        "\nDevice:",
        DEVICE
    )


    if torch.cuda.is_available():

        print(
            "GPU:",
            torch.cuda.get_device_name(0)
        )


    model, class_names, transform, image_size = (
        load_model()
    )


    print("\n")

    print(
        "Supported Camera Classes:"
    )

    for i, name in enumerate(
        class_names
    ):

        print(
            f"{i:2d}: {name}"
        )


    print("\n")

    while True:

        image_path = input(
            "Enter evidence image path "
            "(or 'exit'): "
        ).strip()


        if image_path.lower() == "exit":

            print(
                "\nExiting forensic system..."
            )

            break


        image_path = image_path.strip(
            '"'
        )

        image_path = image_path.strip(
            "'"
        )


        analyze_image(

            image_path,

            model,

            class_names,

            transform

        )


if __name__ == "__main__":

    main()