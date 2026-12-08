"""Final classical-model comparison for the strongest exploratory motif group.

This script is intentionally non-deploying. It uses one previously fixed
stratified holdout and reports its result as exploratory because the motif group
was selected after source-data screening.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = Path(r"D:\BI\pcvkdataset")
RESULTS = PROJECT / "results" / "retraining"
CLASSES = ("megamendung", "parang", "celup", "lasem", "sidomukti")
SEED = 42
sys.path.insert(0, str(PROJECT / "scripts"))
from features import augmented_features, image_features  # noqa: E402


def model_suite() -> dict[str, Pipeline]:
    """Return candidate classical classifiers with scaling inside each pipeline."""
    return {
        "rf_baseline_114": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=500,
                        class_weight="balanced",
                        max_features="sqrt",
                        random_state=SEED,
                        n_jobs=1,
                    ),
                ),
            ]
        ),
        "svm_rbf_baseline_114": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", SVC(C=5, kernel="rbf", class_weight="balanced")),
            ]
        ),
        "svm_linear_baseline_114": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", SVC(C=.5, kernel="linear", class_weight="balanced")),
            ]
        ),
        "svm_rbf_hog_gabor": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", SVC(C=2, kernel="rbf", class_weight="balanced")),
            ]
        ),
    }


def main() -> None:
    """Compare models while keeping the test images entirely unaugmented."""
    paths, labels = [], []
    for label in CLASSES:
        for path in sorted((SOURCE / f"batik-{label}").glob("*")):
            if path.is_file() and cv2.imread(str(path)) is not None:
                paths.append(path)
                labels.append(label)
    paths = np.asarray(paths, dtype=object)
    labels = np.asarray(labels)
    train_paths, test_paths, train_labels, test_labels = train_test_split(
        paths, labels, test_size=.2, random_state=SEED, stratify=labels
    )

    baseline_train, augmented_labels = [], []
    for path, label in zip(train_paths, train_labels):
        for values in augmented_features(path):
            baseline_train.append(values)
            augmented_labels.append(label)
    baseline_test = np.asarray([image_features(path) for path in test_paths])

    # HOG + Gabor is evaluated only as a candidate. It cannot be sent to the
    # existing 114-feature backend without changing the API feature extractor.
    extra_train = []
    for path, label in zip(train_paths, train_labels):
        original = image_features(path, with_extra=True)
        extra_train.extend([original] * 4)
    extra_test = np.asarray([image_features(path, with_extra=True) for path in test_paths])

    outcomes = {}
    for name, classifier in model_suite().items():
        train_x = np.asarray(extra_train) if name == "svm_rbf_hog_gabor" else np.asarray(baseline_train)
        test_x = extra_test if name == "svm_rbf_hog_gabor" else baseline_test
        classifier.fit(train_x, augmented_labels)
        predicted = classifier.predict(test_x)
        outcomes[name] = {
            "holdout_accuracy": float(accuracy_score(test_labels, predicted)),
            "holdout_macro_f1": float(f1_score(test_labels, predicted, average="macro")),
            "feature_length": int(train_x.shape[1]),
            "backend_compatible": name != "svm_rbf_hog_gabor",
        }

    output = {
        "purpose": "Final exploratory model comparison; current app model was not changed.",
        "classes": list(CLASSES),
        "counts": {label: int(sum(labels == label)) for label in CLASSES},
        "holdout_images": int(len(test_paths)),
        "training_images_after_augmentation": int(len(augmented_labels)),
        "results": outcomes,
        "warning": "The class group and models were tested after earlier screening. Treat these as experimental, not a final independent benchmark.",
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    destination = RESULTS / "candidate_group_classifier_comparison.json"
    destination.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
