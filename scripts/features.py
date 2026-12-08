"""Shared feature extraction used by the Batik Lens training scripts.

Both the exploratory comparison and the deployment script must build exactly the
same 114-feature vector that the backend uses. The functions live here so no old
model-training module needs to be kept around.
"""
from __future__ import annotations

from pathlib import Path
import sys

import cv2
import numpy as np
from skimage.feature import hog


PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "backend"))
from classifier import center_crop_square, extract_features, preprocess_image  # noqa: E402


def image_features(path: Path, with_extra: bool = False) -> np.ndarray:
    """Build the backend-compatible 114-feature vector for one image."""
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Unreadable image: {path}")
    processed = preprocess_image(image)
    values = [extract_features(processed["gray"], processed["hsv"])]
    if with_extra:
        values.extend([hog_features(processed["gray"]), gabor_features(processed["gray"])])
    return np.concatenate(values).astype(np.float32)


def hog_features(gray: np.ndarray) -> np.ndarray:
    """HOG descriptor used only by the optional comparison experiment."""
    return hog(
        gray,
        orientations=9,
        pixels_per_cell=(16, 16),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)


def gabor_features(gray: np.ndarray) -> np.ndarray:
    """Gabor responses used only by the optional comparison experiment."""
    values = []
    for theta in (0, np.pi / 4, np.pi / 2, 3 * np.pi / 4):
        for wavelength in (8, 16):
            kernel = cv2.getGaborKernel((21, 21), 4.0, theta, wavelength, 0.5, 0, ktype=cv2.CV_32F)
            response = cv2.filter2D(gray, cv2.CV_32F, kernel)
            values.extend((float(response.mean()), float(response.std())))
    return np.asarray(values, dtype=np.float32)


def augmented_features(path: Path) -> list[np.ndarray]:
    """Original plus flip, rotation, and brightness training variants."""
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Unreadable image: {path}")
    square = center_crop_square(image)
    height, width = square.shape[:2]
    rotation = cv2.getRotationMatrix2D((width / 2, height / 2), 10, 1.0)
    rotated = cv2.warpAffine(square, rotation, (width, height), borderMode=cv2.BORDER_REFLECT)
    brighter = cv2.convertScaleAbs(square, alpha=1.0, beta=18)
    variants = [square, cv2.flip(square, 1), rotated, brighter]
    features = []
    for item in variants:
        processed = preprocess_image(item)
        features.append(extract_features(processed["gray"], processed["hsv"]))
    return features
