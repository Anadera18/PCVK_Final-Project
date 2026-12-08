"""Reproducibly train Batik Lens on the reviewed working dataset.

The deployed model keeps the backend-compatible 114-feature baseline. HOG and
Gabor features are evaluated separately on the training set only.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import cv2
import joblib
import matplotlib.pyplot as plt
import numpy as np
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from skimage.feature import hog

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "backend"))
from classifier import center_crop_square, extract_features, preprocess_image  # noqa: E402

DATA = Path(os.environ.get("BATIK_DATA_ROOT", r"D:\BI\pcvkdataset_clean")) / os.environ.get(
    "BATIK_DATA_SUBDIR", "clean"
)
MODELS = PROJECT / "models"
RESULTS = PROJECT / "results" / "retraining"
CLASSES = os.environ.get(
    "BATIK_CLASSES",
    "parang,kawung,megamendung,cendrawasih,ceplok",
).split(",")
SEED = 42
RUN_NAME = os.environ.get("BATIK_RUN_NAME", "cleaned")
PARALLEL_JOBS = int(os.environ.get("BATIK_PARALLEL_JOBS", "-1"))
RUN_EXTRA_EXPERIMENT = os.environ.get("BATIK_RUN_EXTRA_EXPERIMENT", "1") == "1"


def image_features(path: Path, with_extra: bool = False) -> np.ndarray:
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Unreadable image: {path}")
    processed = preprocess_image(image)
    values = [extract_features(processed["gray"], processed["hsv"])]
    if with_extra:
        values.extend([hog_features(processed["gray"]), gabor_features(processed["gray"])])
    return np.concatenate(values).astype(np.float32)


def hog_features(gray: np.ndarray) -> np.ndarray:
    return hog(
        gray,
        orientations=9,
        pixels_per_cell=(16, 16),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)


def gabor_features(gray: np.ndarray) -> np.ndarray:
    values = []
    for theta in (0, np.pi / 4, np.pi / 2, 3 * np.pi / 4):
        for wavelength in (8, 16):
            kernel = cv2.getGaborKernel((21, 21), 4.0, theta, wavelength, 0.5, 0, ktype=cv2.CV_32F)
            response = cv2.filter2D(gray, cv2.CV_32F, kernel)
            values.extend((float(response.mean()), float(response.std())))
    return np.asarray(values, dtype=np.float32)


def augmented_features(path: Path) -> list[np.ndarray]:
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


def load_paths():
    paths, labels = [], []
    for label in CLASSES:
        for path in sorted((DATA / label).glob("*")):
            if path.is_file():
                paths.append(path)
                labels.append(label)
    return np.asarray(paths, dtype=object), np.asarray(labels)


def make_pipeline(params: dict | None = None) -> Pipeline:
    # GridSearchCV owns parallelism; one worker per forest avoids nested jobs.
    model = RandomForestClassifier(random_state=SEED, n_jobs=1)
    pipeline = Pipeline([("scaler", StandardScaler()), ("rf", model)])
    if params:
        pipeline.set_params(**params)
    return pipeline


def tune(features, labels, cv):
    grid = {
        "rf__n_estimators": [200, 400],
        "rf__max_depth": [None, 20],
        "rf__min_samples_leaf": [1, 2],
        "rf__max_features": ["sqrt", 0.7],
        "rf__class_weight": [None, "balanced"],
    }
    search = GridSearchCV(
        make_pipeline(),
        grid,
        scoring="f1_macro",
        cv=cv,
        n_jobs=PARALLEL_JOBS,
        refit=True,
    )
    search.fit(features, labels)
    return search


def save_confusion(labels, predicted):
    matrix = confusion_matrix(labels, predicted, labels=CLASSES)
    figure, axis = plt.subplots(figsize=(7, 6))
    image = axis.imshow(matrix, cmap="Blues")
    figure.colorbar(image, ax=axis)
    axis.set(xticks=range(len(CLASSES)), yticks=range(len(CLASSES)), xticklabels=CLASSES, yticklabels=CLASSES, xlabel="Predicted", ylabel="Actual", title="Random Forest — cleaned dataset")
    plt.setp(axis.get_xticklabels(), rotation=35, ha="right")
    for row in range(matrix.shape[0]):
        for column in range(matrix.shape[1]):
            axis.text(column, row, matrix[row, column], ha="center", va="center")
    figure.tight_layout()
    figure.savefig(RESULTS / f"confusion_matrix_random_forest_{RUN_NAME}.png", dpi=160)
    plt.close(figure)
    return matrix.tolist()


def main():
    MODELS.mkdir(exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    paths, labels = load_paths()
    train_paths, test_paths, train_labels, test_labels = train_test_split(
        paths, labels, test_size=.2, random_state=SEED, stratify=labels
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    baseline_train = np.asarray([image_features(path) for path in train_paths])
    baseline_test = np.asarray([image_features(path) for path in test_paths])
    baseline_search = tune(baseline_train, train_labels, cv)
    baseline_cv = cross_val_score(
        clone(baseline_search.best_estimator_),
        baseline_train,
        train_labels,
        scoring="f1_macro",
        cv=cv,
        n_jobs=PARALLEL_JOBS,
    )

    # The extra experiment is optional because it does not deploy to the
    # backend: the app deliberately remains on the 114-feature baseline.
    extra_train = None
    extra_search = None
    extra_cv = None
    if RUN_EXTRA_EXPERIMENT:
        extra_train = np.asarray([image_features(path, with_extra=True) for path in train_paths])
        extra_search = tune(extra_train, train_labels, cv)
        extra_cv = cross_val_score(
            clone(extra_search.best_estimator_),
            extra_train,
            train_labels,
            scoring="f1_macro",
            cv=cv,
            n_jobs=PARALLEL_JOBS,
        )

    augmented_x, augmented_y = [], []
    for path, label in zip(train_paths, train_labels):
        for feature in augmented_features(path):
            augmented_x.append(feature)
            augmented_y.append(label)
    final_pipeline = make_pipeline(baseline_search.best_params_)
    final_pipeline.fit(np.asarray(augmented_x), np.asarray(augmented_y))
    predictions = final_pipeline.predict(baseline_test)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = MODELS / "backups" / f"before_clean_retrain_{timestamp}"
    backup.mkdir(parents=True, exist_ok=True)
    for filename in ("best_model.joblib", "scaler.joblib", "labels.joblib"):
        source = MODELS / filename
        if source.exists():
            shutil.copy2(source, backup / filename)
    joblib.dump(final_pipeline.named_steps["rf"], MODELS / "best_model.joblib")
    joblib.dump(final_pipeline.named_steps["scaler"], MODELS / "scaler.joblib")
    joblib.dump(list(final_pipeline.named_steps["rf"].classes_), MODELS / "labels.joblib")

    settings = {
        "preprocessing": "centre crop to square, resize 128x128, grayscale and HSV, Gaussian blur 5x5, grayscale histogram equalization",
        "baseline_features": {"glcm": 80, "lbp": 10, "hsv_histogram": 64, "total": 114},
        "deployed_model": "Random Forest baseline only; HOG and Gabor are reported as a separate experiment",
        "seed": SEED,
        "best_params": baseline_search.best_params_,
    }
    (MODELS / "feature_settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")

    report = classification_report(test_labels, predictions, labels=CLASSES, output_dict=True, zero_division=0)
    metrics = {
        "dataset_counts": {label: int(sum(labels == label)) for label in CLASSES},
        "train_count_original": int(len(train_paths)),
        "train_count_after_augmentation": int(len(augmented_x)),
        "test_count": int(len(test_paths)),
        "test_accuracy": float(accuracy_score(test_labels, predictions)),
        "test_macro_f1": float(f1_score(test_labels, predictions, average="macro")),
        "cross_validation": {
            "baseline_macro_f1_mean": float(baseline_cv.mean()),
            "baseline_macro_f1_std": float(baseline_cv.std()),
            "extra_hog_gabor_macro_f1_mean": float(extra_cv.mean()) if extra_cv is not None else None,
            "extra_hog_gabor_macro_f1_std": float(extra_cv.std()) if extra_cv is not None else None,
        },
        "best_baseline_params": baseline_search.best_params_,
        "best_extra_params": extra_search.best_params_ if extra_search is not None else None,
        "feature_lengths": {
            "baseline": int(baseline_train.shape[1]),
            "extra": int(extra_train.shape[1]) if extra_train is not None else None,
        },
        "classification_report": report,
        "confusion_matrix": save_confusion(test_labels, predictions),
        "old_result_comparison": "Indicative only: this cleaned test set differs from the previous 48-image hold-out set.",
    }
    (RESULTS / f"metrics_{RUN_NAME}.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps({key: metrics[key] for key in ("dataset_counts", "test_accuracy", "test_macro_f1", "cross_validation", "feature_lengths")}, indent=2))


if __name__ == "__main__":
    main()
