"""Image loading, prediction, quality checks and explanation heatmaps."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from .labels import CLASS_NAMES

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = Path(os.environ.get("PLANT_MODEL_PATH", ROOT / "trained_plant_disease_model.keras"))
LOW_CONFIDENCE = 0.60


class InvalidImageError(ValueError):
    pass


def open_image(source) -> Image.Image:
    """Open an upload or path as an upright RGB image."""
    try:
        image = Image.open(source)
        image = ImageOps.exif_transpose(image)  # phone photos are often rotated via EXIF
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")
            image = Image.alpha_composite(Image.new("RGBA", image.size, "white"), image)
        return image.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise InvalidImageError("This file is not a readable image.") from exc


def load_model(path: Path = MODEL_PATH):
    import tensorflow as tf  # imported lazily so tests of pure logic stay fast

    model = tf.keras.models.load_model(path)
    if model.output_shape[-1] != len(CLASS_NAMES):
        raise ValueError(f"Model has {model.output_shape[-1]} outputs; expected {len(CLASS_NAMES)}.")
    return model


def input_size(model) -> tuple[int, int]:
    _, height, width, _ = model.input_shape
    return width, height


def to_array(image: Image.Image, size: tuple[int, int]) -> np.ndarray:
    """Resize to the model's input. Values stay 0-255; models rescale internally if needed."""
    return np.asarray(image.resize(size, Image.Resampling.BILINEAR), dtype=np.float32)


def predict(model, images: list[Image.Image], batch_size: int = 32) -> np.ndarray:
    """Return probabilities with shape (len(images), number of classes)."""
    batch = np.stack([to_array(image, input_size(model)) for image in images])
    return model.predict(batch, batch_size=batch_size, verbose=0)


def top_k(probabilities: np.ndarray, k: int = 3, crop_prefix: str | None = None) -> list[tuple[str, float]]:
    """Best k (label, probability) pairs, optionally restricted to one crop and renormalised."""
    probs = np.array(probabilities, dtype=np.float64)
    if crop_prefix:
        mask = np.array([name.split("___")[0] == crop_prefix for name in CLASS_NAMES])
        probs = np.where(mask, probs, 0.0)
        total = probs.sum()
        if total > 0:
            probs = probs / total
        k = min(k, int(mask.sum()))
    order = np.argsort(probs)[::-1][:k]
    return [(CLASS_NAMES[i], float(probs[i])) for i in order]


def quality_warnings(image: Image.Image) -> list[str]:
    """Cheap checks for photos the model is likely to get wrong."""
    warnings = []
    if min(image.size) < 128:
        warnings.append("The image is very small; use a higher-resolution photo.")
    small = np.asarray(image.resize((256, 256)), dtype=np.float32)
    gray = small.mean(axis=2)
    if gray.mean() < 50:
        warnings.append("The image is very dark.")
    elif gray.mean() > 220:
        warnings.append("The image is very bright or washed out.")
    laplacian = (4 * gray[1:-1, 1:-1] - gray[:-2, 1:-1] - gray[2:, 1:-1]
                 - gray[1:-1, :-2] - gray[1:-1, 2:])
    if laplacian.var() < 30:
        warnings.append("The image looks blurry or has very little detail.")
    hsv = np.asarray(image.resize((256, 256)).convert("HSV"), dtype=np.float32)
    plant_like = (hsv[..., 0] > 14) & (hsv[..., 0] < 120) & (hsv[..., 1] > 50) & (hsv[..., 2] > 40)
    if plant_like.mean() < 0.10:
        warnings.append("Very little leaf-like colour found. Is this a close-up of a leaf?")
    return warnings


def occlusion_heatmap(model, image: Image.Image, class_index: int, grid: int = 8) -> Image.Image:
    """Overlay showing which regions support the prediction.

    Each cell of a grid is greyed out in turn; the bigger the drop in confidence,
    the redder the cell. Works with any model architecture.
    """
    width, height = input_size(model)
    base = to_array(image, (width, height))
    batch = np.repeat(base[None], grid * grid + 1, axis=0)  # last entry stays untouched
    ys = np.linspace(0, height, grid + 1, dtype=int)
    xs = np.linspace(0, width, grid + 1, dtype=int)
    for row in range(grid):
        for col in range(grid):
            batch[row * grid + col, ys[row]:ys[row + 1], xs[col]:xs[col + 1]] = base.mean(axis=(0, 1))
    scores = model.predict(batch, batch_size=32, verbose=0)[:, class_index]
    drop = np.clip(scores[-1] - scores[:-1], 0, None).reshape(grid, grid)
    if drop.max() > 0:
        drop = drop / drop.max()
    heat = Image.fromarray((drop * 255).astype(np.uint8)).resize(image.size, Image.Resampling.BICUBIC)
    alpha = np.asarray(heat, dtype=np.float32)[..., None] / 255 * 0.6
    red = np.array([255, 30, 0], dtype=np.float32)
    blended = np.asarray(image, dtype=np.float32) * (1 - alpha) + red * alpha
    return Image.fromarray(blended.astype(np.uint8))


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_model_info(path: Path = MODEL_PATH) -> dict | None:
    """Metrics saved by train.py, only if they belong to this exact model file."""
    info_path = path.with_suffix(".json")
    if not (path.exists() and info_path.exists()):
        return None
    info = json.loads(info_path.read_text())
    return info if info.get("sha256") == file_sha256(path) else None
