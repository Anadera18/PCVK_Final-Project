"""Create an auditable summary and removal contact sheets for the working data."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import cv2
import numpy as np


SOURCE = Path(r"D:\BI\pcvkdataset")
WORKING = Path(r"D:\BI\pcvkdataset_clean")
CLASSES = ("parang", "kawung", "megamendung", "cendrawasih", "ceplok")
SOURCE_NAMES = {
    "parang": "batik-parang",
    "kawung": "batik-kawung",
    "megamendung": "batik-megamendung",
    "cendrawasih": "batik-cendrawasih",
    "ceplok": "batik-ceplok",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def image_files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)


def counts_by_class(root: Path) -> dict[str, int]:
    return {label: len(image_files(root / label)) for label in CLASSES}


def counts_by_reason(root: Path) -> Counter:
    return Counter({folder.name: len(image_files(folder)) for folder in root.iterdir() if folder.is_dir()})


def contact_sheet(reason: str, files: list[Path], output: Path) -> None:
    """Save up to 12 representative images for a removal reason."""
    chosen = files[:12]
    tile_width, tile_height, columns = 190, 160, 4
    rows = max(1, (len(chosen) + columns - 1) // columns)
    sheet = np.full((rows * tile_height, columns * tile_width, 3), 245, dtype=np.uint8)
    for index, path in enumerate(chosen):
        image = cv2.imread(str(path))
        if image is None:
            image = np.full((120, 170, 3), 210, dtype=np.uint8)
            label = "unreadable"
        else:
            image = cv2.resize(image, (170, 120), interpolation=cv2.INTER_AREA)
            label = path.parent.name
        row, column = divmod(index, columns)
        top, left = row * tile_height, column * tile_width
        sheet[top + 5 : top + 125, left + 10 : left + 180] = image
        cv2.putText(sheet, label[:23], (left + 8, top + 145), cv2.FONT_HERSHEY_SIMPLEX, .38, (30, 30, 30), 1, cv2.LINE_AA)
    cv2.imwrite(str(output / f"{reason}_examples.jpg"), sheet)


def markdown_table(title: str, values: dict[str, int]) -> list[str]:
    lines = [f"### {title}", "", "| Class | Count |", "| --- | ---: |"]
    lines.extend(f"| {label.title()} | {values[label]} |" for label in CLASSES)
    lines.append(f"| **Total** | **{sum(values.values())}** |")
    return lines


def main() -> None:
    reports = WORKING / "_reports" / "removal_examples"
    reports.mkdir(parents=True, exist_ok=True)
    source_counts = {label: len(image_files(SOURCE / SOURCE_NAMES[label])) for label in CLASSES}
    clean_counts = counts_by_class(WORKING / "clean")
    removed = counts_by_reason(WORKING / "_removed")
    review = counts_by_reason(WORKING / "_review")

    for reason, count in sorted(removed.items()):
        if count:
            contact_sheet(reason, image_files(WORKING / "_removed" / reason), reports)

    lines = [
        "# Batik Lens Dataset Cleaning Report",
        "",
        "The original `D:\\BI\\pcvkdataset` was read only; this report covers the separate working copy.",
        "",
        "## Checks applied",
        "",
        "- Reject unreadable files and images with a short side below 64 pixels.",
        "- Detect exact duplicates using file content and near duplicates with average/difference perceptual hashes.",
        "- Flag possible people using Haar face detection, OpenCV HOG people detection, and a conservative skin-colour ratio; all flags were visually reviewed.",
        "- Send suspicious labels and cross-label hash collisions to `_review`; do not use them for training.",
        "- Add only visually checked Wikimedia Commons images with licence/source information in `added_images_manifest.csv`.",
        "",
    ]
    lines.extend(markdown_table("Original selected source images", source_counts))
    lines.extend([""])
    lines.extend(markdown_table("Final trainable working images", clean_counts))
    lines.extend([
        "",
        "### Removal reasons",
        "",
        "| Reason | Count | Example sheet |",
        "| --- | ---: | --- |",
    ])
    for reason, count in sorted(removed.items()):
        example = f"`_reports/removal_examples/{reason}_examples.jpg`" if count else "—"
        lines.append(f"| {reason.replace('_', ' ')} | {count} | {example} |")
    lines.extend([
        "",
        "### Awaiting manual review",
        "",
        "| Reason | Count |",
        "| --- | ---: |",
    ])
    for reason, count in sorted(review.items()):
        lines.append(f"| {reason.replace('_', ' ')} | {count} |")
    lines.extend([
        "",
        "## Audit files",
        "",
        "- `cleaning_log.csv` — automatic screening decisions.",
        "- `visual_review_log.csv` — manual review outcomes.",
        "- `incoming_review_log.csv` — accepted/rejected external candidate decisions.",
        "- `candidate_images_manifest.csv` and `added_images_manifest.csv` — external provenance and licences.",
        "- `cross_label_collision_correction.csv` — two uncertain Ceplok/Parang collisions restored to review.",
        "",
        "## Further source review (8 December 2026)",
        "",
        "- Wikimedia Commons was searched with strict label and licence checks. Its remaining explicit Cendrawasih and Ceplok matches were already present, duplicates, or held for review.",
        "- The Mendeley Data CC BY 4.0 collection `5hp2dg7n3m` contains Kawung, Megamendung and Parang only. It was not imported because it cannot improve the two scarce classes and its stated collection method aggregates Google Images.",
        "- Public Roboflow copies list all five labels, but their project descriptions do not document original-image provenance. They were not imported automatically; a public licence label alone is not sufficient to establish quality or independence here.",
        "",
        "The target of 100 images per class was not met without adding doubtful material. The model should therefore be presented as a prototype and retrained after further verified, balanced collection.",
    ])
    report = WORKING / "cleaning_report.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {report}")
    print(f"Wrote contact sheets to {reports}")


if __name__ == "__main__":
    main()
