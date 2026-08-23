import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


# ============================================================
# SELECT ONE TEST IMAGE
# ============================================================

image_path = Path(
    "dataset/test/Redmi14C_5G"
)

images = list(image_path.glob("*.jpg"))

if len(images) == 0:
    images = list(image_path.glob("*.jpeg"))

if len(images) == 0:
    images = list(image_path.glob("*.png"))

if len(images) == 0:
    raise RuntimeError("No image found.")


image_file = images[0]

print("Analyzing:")
print(image_file)


# ============================================================
# LOAD IMAGE
# ============================================================

image = cv2.imread(
    str(image_file)
)

if image is None:
    raise RuntimeError("Could not load image.")


image_rgb = cv2.cvtColor(
    image,
    cv2.COLOR_BGR2RGB
)


# ============================================================
# CONVERT TO FLOAT
# ============================================================

image_float = image_rgb.astype(
    np.float32
)


# ============================================================
# GAUSSIAN BLUR
# ============================================================

blurred = cv2.GaussianBlur(
    image_float,
    (5, 5),
    0
)


# ============================================================
# NOISE RESIDUAL
# ============================================================

residual = (
    image_float - blurred
)


# ============================================================
# AMPLIFY RESIDUAL FOR VISUALIZATION
# ============================================================

residual_display = np.abs(
    residual
)

residual_display = np.mean(
    residual_display,
    axis=2
)


# Normalize

residual_display = cv2.normalize(
    residual_display,
    None,
    0,
    255,
    cv2.NORM_MINMAX
)


residual_display = residual_display.astype(
    np.uint8
)


# ============================================================
# SAVE
# ============================================================

Path("results").mkdir(
    exist_ok=True
)

output_path = (
    "results/noise_residual_demo.png"
)

cv2.imwrite(
    output_path,
    residual_display
)


# ============================================================
# DISPLAY
# ============================================================

plt.figure(
    figsize=(12, 5)
)

plt.subplot(1, 2, 1)

plt.imshow(image_rgb)

plt.title(
    "Original Image"
)

plt.axis("off")


plt.subplot(1, 2, 2)

plt.imshow(
    residual_display,
    cmap="gray"
)

plt.title(
    "Noise Residual"
)

plt.axis("off")


plt.tight_layout()

plt.savefig(
    "results/noise_residual_comparison.png",
    dpi=200
)

plt.show()


print("\nNoise residual saved:")
print(
    "results/noise_residual_comparison.png"
)