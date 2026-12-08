"""Fit the deployed Batik Lens model with every reviewed image.

This script is deliberately separate from ``train_clean_random_forest.py``.
The latter owns the independent 80/20 hold-out measurement; this script uses
all reviewed images for the final app model and reports cross-validation plus
training-set performance with unambiguous labels.
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score


PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))
from train_clean_random_forest import (  # noqa: E402
    CLASSES,
    MODELS,
    RESULTS,
    SEED,
    augmented_features,
    image_features,
    load_paths,
    make_pipeline,
)


FIXED_PARAMETERS = {
    "rf__class_weight": "balanced",
    "rf__max_depth": None,
    "rf__max_features": "sqrt",
    "rf__min_samples_leaf": 1,
    "rf__n_estimators": 400,
}


def backup_existing_model() -> Path:
    """Make a recoverable copy of the model currently used by the backend."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = MODELS / "backups" / f"before_full_data_deploy_{timestamp}"
    backup.mkdir(parents=True, exist_ok=True)
    for filename in ("best_model.joblib", "scaler.joblib", "labels.joblib"):
        source = MODELS / filename
        if source.exists():
            shutil.copy2(source, backup / filename)
    return backup


def main() -> None:
    """Evaluate consistently, then fit an augmented model on all reviewed data."""
    MODELS.mkdir(exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    paths, labels = load_paths()
    original_features = np.asarray([image_features(path) for path in paths])

    # Parameters were selected by the prior hold-out workflow. This CV estimate
    # is useful for a fuller-data check, but it is not an independent test score.
    cross_validation = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    evaluation_pipeline = make_pipeline(FIXED_PARAMETERS)
    cv_macro_f1 = cross_val_score(
        evaluation_pipeline,
        original_features,
        labels,
        scoring="f1_macro",
        cv=cross_validation,
        n_jobs=-1,
    )
    cv_accuracy = cross_val_score(
        evaluation_pipeline,
        original_features,
        labels,
        scoring="accuracy",
        cv=cross_validation,
        n_jobs=-1,
    )
    cv_predictions = cross_val_predict(
        evaluation_pipeline,
        original_features,
        labels,
        cv=cross_validation,
        n_jobs=-1,
    )

    augmented_features_all, augmented_labels = [], []
    for path, label in zip(paths, labels):
        for features in augmented_features(path):
            augmented_features_all.append(features)
            augmented_labels.append(label)
    augmented_features_all = np.asarray(augmented_features_all)
    augmented_labels = np.asarray(augmented_labels)

    deployed_pipeline = make_pipeline(FIXED_PARAMETERS)
    deployed_pipeline.fit(augmented_features_all, augmented_labels)
    raw_training_predictions = deployed_pipeline.predict(original_features)

    backup = backup_existing_model()
    joblib.dump(deployed_pipeline.named_steps["rf"], MODELS / "best_model.joblib")
    joblib.dump(deployed_pipeline.named_steps["scaler"], MODELS / "scaler.joblib")
    joblib.dump(list(deployed_pipeline.named_steps["rf"].classes_), MODELS / "labels.joblib")

    metrics = {
        "purpose": "Final deployment model fitted on all reviewed images.",
        "dataset_counts": {label: int(sum(labels == label)) for label in CLASSES},
        "original_image_count": int(len(paths)),
        "augmented_training_image_count": int(len(augmented_features_all)),
        "fixed_parameters": FIXED_PARAMETERS,
        "five_fold_cross_validation": {
            "macro_f1_mean": float(cv_macro_f1.mean()),
            "macro_f1_std": float(cv_macro_f1.std()),
            "accuracy_mean": float(cv_accuracy.mean()),
            "accuracy_std": float(cv_accuracy.std()),
            "note": "Useful estimate after fitting the parameter choice; not an independent held-out test.",
        },
        "out_of_fold_metrics": {
            "macro_f1": float(f1_score(labels, cv_predictions, average="macro")),
            "accuracy": float(accuracy_score(labels, cv_predictions)),
        },
        "training_set_metrics_not_for_presentation_as_accuracy": {
            "macro_f1": float(f1_score(labels, raw_training_predictions, average="macro")),
            "accuracy": float(accuracy_score(labels, raw_training_predictions)),
            "note": "These images participated in fitting, so this shows fit rather than generalisation.",
        },
        "independent_holdout_reference": {
            "accuracy": 0.6666666666666666,
            "macro_f1": 0.6328205128205129,
            "note": "From train_clean_random_forest.py before this all-data deployment fit.",
        },
        "previous_model_backup": str(backup),
    }
    output = RESULTS / "full_dataset_deployment_metrics.json"
    output.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
