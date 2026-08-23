import os
import uuid
import numpy as np
from PIL import Image, ImageFilter

# ============================================================
# DIGITAL CAMERA FORENSICS - IMAGE & NOISE RESIDUAL PIPELINE
# ============================================================

def compute_image_statistics(pil_image: Image.Image) -> dict:
    """
    Computes statistical properties of the image channels (RGB).
    These features represent fundamental optical and sensor characteristics.
    """
    rgb_img = pil_image.convert("RGB")
    width, height = rgb_img.size
    img_array = np.array(rgb_img, dtype=np.float32)

    # Channel mean & std
    mean_r = float(np.mean(img_array[:, :, 0]))
    mean_g = float(np.mean(img_array[:, :, 1]))
    mean_b = float(np.mean(img_array[:, :, 2]))

    std_r = float(np.std(img_array[:, :, 0]))
    std_g = float(np.std(img_array[:, :, 1]))
    std_b = float(np.std(img_array[:, :, 2]))

    # Global brightness & contrast
    grayscale = img_array.mean(axis=2)
    brightness = float(np.mean(grayscale))
    contrast = float(np.std(grayscale))

    return {
        "width": width,
        "height": height,
        "aspect_ratio": round(width / max(height, 1), 4),
        "mean_rgb": [round(mean_r, 2), round(mean_g, 2), round(mean_b, 2)],
        "std_rgb": [round(std_r, 2), round(std_g, 2), round(std_b, 2)],
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2)
    }

def generate_noise_analysis(pil_image: Image.Image, output_dir: str = "static/noise_residuals", url_prefix: str = "/static/noise_residuals") -> dict:
    """
    Extracts sensor noise residual pattern from image content:
    1. Converts image to RGB grayscale channel.
    2. Applies a 3x3 median denoising filter to estimate signal content.
    3. Subtracts denoised signal from raw image to obtain sensor noise residual (PRNU proxy).
    4. Saves visualization PNG and computes noise variance & Signal-to-Noise Ratio (SNR).
    """
    os.makedirs(output_dir, exist_ok=True)

    rgb_img = pil_image.convert("RGB")
    
    # 1. Generate noise residual image
    # Denoise using 3x3 Median Filter
    denoised_img = rgb_img.filter(ImageFilter.MedianFilter(size=3))
    
    raw_np = np.array(rgb_img, dtype=np.float32)
    denoised_np = np.array(denoised_img, dtype=np.float32)
    
    # Residual = Raw - Denoised
    residual_np = raw_np - denoised_np
    
    # Calculate noise metrics
    noise_var = float(np.var(residual_np))
    noise_std = float(np.std(residual_np))
    signal_var = float(np.var(raw_np))
    snr_db = round(float(10 * np.log10(signal_var / (noise_var + 1e-6))), 2)

    # Amplified visualization for display
    vis_np = np.abs(residual_np) * 4.0 + 128.0 # Center around mid-gray
    vis_np = np.clip(vis_np, 0, 255).astype(np.uint8)
    vis_img = Image.fromarray(vis_np)

    # 2. Save noise residual image to static directory
    unique_filename = f"noise_{uuid.uuid4().hex[:10]}.png"
    save_path = os.path.join(output_dir, unique_filename)
    vis_img.save(save_path, format="PNG")

    residual_url = f"{url_prefix}/{unique_filename}"

    return {
        "residual_image_url": residual_url,
        "noise_variance": round(noise_var, 4),
        "noise_std": round(noise_std, 4),
        "snr_db": snr_db,
        "description": "Photo-Response Non-Uniformity (PRNU) & high-frequency sensor noise residual pattern."
    }
