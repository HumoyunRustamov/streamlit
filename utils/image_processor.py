"""OpenCV yordamida tasvirga ishlov berish va sun'iy buzilish (test) funksiyalari."""

from __future__ import annotations

import io
import time
from pathlib import Path
from typing import BinaryIO

import cv2
import numpy as np
from PIL import Image

PREPROCESSING_MODES: list[str] = [
    "Asl holat (Original RGB)",
    "O‘lchamni o‘zgartirish (Resize - 1.5x / 0.5x)",
    "Kontrastni oshirish (CLAHE - xira yozuvlar uchun)",
    "Shovqinni tozalash (Gaussian / Non-Local Means Denoising)",
    "Keskinlashtirish (Sharpening + Kontrast)",
]

DEGRADATION_MODES: list[str] = [
    "Buzilishsiz (Asl tasvir)",
    "Gaussian shovqin qo‘shish",
    "Tuz-qalampir shovqini (Salt & Pepper)",
    "Kontrastni pasaytirish (Xira tasvir)",
    "O‘lchamni kichraytirish (0.4x Downscale)",
    "Kombinatsiyalangan buzilish (Shovqin + Past kontrast)",
]


def load_image_rgb(source: Path | str | BinaryIO) -> tuple[np.ndarray, float]:
    """Tasvirni RGB formatdagi NumPy massiviga yuklaydi va hajmini (KB) qaytaradi."""
    if isinstance(source, (str, Path)):
        path = Path(source)
        raw_bytes = path.read_bytes()
    else:
        source.seek(0)
        raw_bytes = source.read()

    size_kb = len(raw_bytes) / 1024.0
    pil_image = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    return np.array(pil_image, dtype=np.uint8), size_kb


def image_to_png_bytes(image_rgb: np.ndarray) -> bytes:
    """RGB NumPy massivini PNG baytlariga o‘giradi."""
    pil_image = Image.fromarray(image_rgb.astype(np.uint8), mode="RGB")
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    return buffer.getvalue()


def get_image_stats(image_rgb: np.ndarray, raw_size_kb: float | None = None) -> dict[str, float | int]:
    """Tasvirning kengligi, balandligi va hajmi (KB) haqida ma'lumot qaytaradi."""
    height, width = image_rgb.shape[:2]
    size_kb = raw_size_kb if raw_size_kb is not None else len(image_to_png_bytes(image_rgb)) / 1024.0
    return {
        "width": int(width),
        "height": int(height),
        "size_kb": round(float(size_kb), 1),
    }


def _apply_clahe(image_rgb: np.ndarray, clip_limit: float) -> np.ndarray:
    """LAB rang fazosida L-kanalga CLAHE kontrast oshirishni qo‘llaydi."""
    lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=float(clip_limit), tileGridSize=(8, 8))
    l_enhanced = clahe.apply(l_channel)
    merged = cv2.merge((l_enhanced, a_channel, b_channel))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)


def _apply_sharpening(image_rgb: np.ndarray, clip_limit: float) -> np.ndarray:
    """Matn va chiziqlarni keskinlashtiradi hamda yengil kontrast qo‘shadi."""
    contrasted = _apply_clahe(image_rgb, max(1.2, clip_limit * 0.7))
    blurred = cv2.GaussianBlur(contrasted, (0, 0), sigmaX=1.2)
    sharpened = cv2.addWeighted(contrasted, 1.55, blurred, -0.55, 0)
    return np.clip(sharpened, 0, 255).astype(np.uint8)


def process_image(
    image_rgb: np.ndarray,
    mode: str,
    scale_factor: float = 1.5,
    clahe_clip: float = 2.5,
    denoise_strength: int = 10,
) -> tuple[np.ndarray, float]:
    """Tanlangan OpenCV usuli asosida tasvirga ishlov beradi va vaqtni (ms) qaytaradi."""
    start_time = time.perf_counter()

    if mode == PREPROCESSING_MODES[0]:
        result = image_rgb.copy()
    elif mode == PREPROCESSING_MODES[1]:
        height, width = image_rgb.shape[:2]
        new_w = max(64, int(round(width * scale_factor)))
        new_h = max(64, int(round(height * scale_factor)))
        interp = cv2.INTER_CUBIC if scale_factor >= 1.0 else cv2.INTER_AREA
        result = cv2.resize(image_rgb, (new_w, new_h), interpolation=interp)
    elif mode == PREPROCESSING_MODES[2]:
        result = _apply_clahe(image_rgb, clahe_clip)
    elif mode == PREPROCESSING_MODES[3]:
        h_val = float(max(3, denoise_strength))
        denoised = cv2.fastNlMeansDenoisingColored(
            image_rgb, None, h=h_val, hColor=h_val, templateWindowSize=7, searchWindowSize=21
        )
        result = cv2.GaussianBlur(denoised, (3, 3), sigmaX=0.5)
    elif mode == PREPROCESSING_MODES[4]:
        result = _apply_sharpening(image_rgb, clahe_clip)
    else:
        result = image_rgb.copy()

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    return result, round(elapsed_ms, 2)


def _add_gaussian_noise(image_rgb: np.ndarray, sigma: float = 24.0) -> np.ndarray:
    rng = np.random.default_rng(seed=42)
    noise = rng.normal(0.0, sigma, image_rgb.shape)
    noisy = image_rgb.astype(np.float32) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)


def _add_salt_pepper_noise(image_rgb: np.ndarray, amount: float = 0.04) -> np.ndarray:
    rng = np.random.default_rng(seed=42)
    noisy = image_rgb.copy()
    h, w = noisy.shape[:2]
    num_pixels = int(h * w * amount)

    salt_y = rng.integers(0, h, num_pixels)
    salt_x = rng.integers(0, w, num_pixels)
    noisy[salt_y, salt_x] = [255, 255, 255]

    pepper_y = rng.integers(0, h, num_pixels)
    pepper_x = rng.integers(0, w, num_pixels)
    noisy[pepper_y, pepper_x] = [0, 0, 0]
    return noisy


def _reduce_contrast(image_rgb: np.ndarray, alpha: float = 0.35, beta: float = 115.0) -> np.ndarray:
    faded = image_rgb.astype(np.float32) * alpha + beta
    return np.clip(faded, 0, 255).astype(np.uint8)


def apply_synthetic_degradation(image_rgb: np.ndarray, degradation_mode: str) -> np.ndarray:
    """Tajriba-sinov laboratoriyasi uchun tasvir sifatini sun'iy ravishda pasaytiradi."""
    if degradation_mode == DEGRADATION_MODES[0]:
        return image_rgb.copy()
    if degradation_mode == DEGRADATION_MODES[1]:
        return _add_gaussian_noise(image_rgb, sigma=28.0)
    if degradation_mode == DEGRADATION_MODES[2]:
        return _add_salt_pepper_noise(image_rgb, amount=0.05)
    if degradation_mode == DEGRADATION_MODES[3]:
        return _reduce_contrast(image_rgb, alpha=0.32, beta=125.0)
    if degradation_mode == DEGRADATION_MODES[4]:
        h, w = image_rgb.shape[:2]
        return cv2.resize(
            image_rgb,
            (max(80, int(w * 0.4)), max(60, int(h * 0.4))),
            interpolation=cv2.INTER_AREA,
        )
    if degradation_mode == DEGRADATION_MODES[5]:
        faded = _reduce_contrast(image_rgb, alpha=0.38, beta=110.0)
        return _add_gaussian_noise(faded, sigma=20.0)
    return image_rgb.copy()

