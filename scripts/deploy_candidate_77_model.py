"""Deploy the user-approved five-motif exploratory configuration.

The reported 77.1% score comes from the separate held-out exploratory run.
This script then fits the same Random Forest configuration on every usable
image in the five selected source folders for the app's final model.
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import cv2
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = Path(r"D:\BI\pcvkdataset")
MODELS = PROJECT / "models"
RESULTS = PROJECT / "results" / "retraining"
CLASSES = ("megamendung", "parang", "celup", "lasem", "sidomukti")
SEED = 42
sys.path.insert(0, str(PROJECT / "scripts"))
from features import augmented_features  # noqa: E402


def backup_current_model() -> Path:
    """Preserve the current model before replacing the backend artifacts."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = MODELS / "backups" / f"before_candidate_77_deploy_{timestamp}"
    backup.mkdir(parents=True, exist_ok=True)
    for filename in ("best_model.joblib", "scaler.joblib", "labels.joblib", "feature_settings.json"):
        source = MODELS / filename
        if source.exists():
            shutil.copy2(source, backup / filename)
    return backup


def main() -> None:
    """Fit one backend-compatible model using all valid selected-source images."""
    MODELS.mkdir(exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    features, labels, skipped = [], [], []
    source_counts = {label: 0 for label in CLASSES}
    for label in CLASSES:
        for path in sorted((SOURCE / f"batik-{label}").glob("*")):
            if not path.is_file():
                continue
            if cv2.imread(str(path)) is None:
                skipped.append(str(path))
                continue
            source_counts[label] += 1
            for vector in augmented_features(path):
                features.append(vector)
                labels.append(label)

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "rf",
                RandomForestClassifier(
                    n_estimators=500,
                    class_weight="balanced",
                    max_features="sqrt",
                    random_state=SEED,
                    n_jobs=1,
                ),
            ),
        ]
    )
    model.fit(np.asarray(features), np.asarray(labels))
    backup = backup_current_model()
    joblib.dump(model.named_steps["rf"], MODELS / "best_model.joblib")
    joblib.dump(model.named_steps["scaler"], MODELS / "scaler.joblib")
    joblib.dump(list(model.named_steps["rf"].classes_), MODELS / "labels.joblib")

    settings = {
        "model": "Random Forest, trained on all selected source images plus training-only augmentation",
        "classes": list(CLASSES),
        "preprocessing": "centre crop square, resize 128x128, grayscale and HSV, Gaussian blur 5x5, grayscale histogram equalization",
        "features": {"glcm": 40, "lbp": 10, "hsv_histogram": 64, "total": 114},
        "parameters": {"n_estimators": 500, "class_weight": "balanced", "max_features": "sqrt", "seed": SEED},
        "exploratory_holdout_reference": {"accuracy": 0.7708333333333334, "macro_f1": 0.7707086343309253, "note": "The motif group was selected through exploration; report this as exploratory."},
    }
    (MODELS / "feature_settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    record = {
        "purpose": "Deployed five-class candidate model fit on all selected source images.",
        "source_counts": source_counts,
        "training_vectors_after_augmentation": len(features),
        "skipped_unreadable": skipped,
        "exploratory_holdout_accuracy": 0.7708333333333334,
        "exploratory_holdout_macro_f1": 0.7707086343309253,
        "previous_model_backup": str(backup),
    }
    destination = RESULTS / "deployed_candidate_77_model.json"
    destination.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
