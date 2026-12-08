"""Assemble the reviewed alternative five-class training copy.

Parang, Kawung, and Megamendung come from the existing reviewed dataset.
Bali and Sidoluhur come from the separate alternative visual review. Sources
remain intact because this script only copies into ``training``.
"""
from __future__ import annotations

import csv
import shutil
from pathlib import Path


CURRENT = Path(r"D:\BI\pcvkdataset_clean") / "clean"
ALTERNATIVE = Path(r"D:\BI\pcvkdataset_alternative_clean")
DESTINATION = ALTERNATIVE / "training"
SOURCE_MAP = {
    "parang": CURRENT / "parang",
    "kawung": CURRENT / "kawung",
    "megamendung": CURRENT / "megamendung",
    "bali": ALTERNATIVE / "clean" / "bali",
    "sidoluhur": ALTERNATIVE / "clean" / "sidoluhur",
}


def main() -> None:
    rows = []
    for label, source in SOURCE_MAP.items():
        target_folder = DESTINATION / label
        target_folder.mkdir(parents=True, exist_ok=True)
        for image in sorted(source.glob("*")):
            if not image.is_file():
                continue
            target = target_folder / image.name
            if not target.exists():
                shutil.copy2(image, target)
            rows.append((label, str(image), str(target)))

    manifest = ALTERNATIVE / "alternative_training_manifest.csv"
    with manifest.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("class", "source", "training_copy"))
        writer.writerows(rows)
    print(f"Wrote {manifest}")
    for label in SOURCE_MAP:
        print(f"{label}: {len(list((DESTINATION / label).glob('*')))}")


if __name__ == "__main__":
    main()
