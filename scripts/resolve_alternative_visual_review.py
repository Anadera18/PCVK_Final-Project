"""Promote visually verified Bali and Sidoluhur fabric samples for the demo set.

Only fabric-focused examples move into the alternative clean dataset. Product,
mannequin, hand-held, collage, and obvious duplicate examples remain in review.
"""
from __future__ import annotations

import csv
import shutil
from pathlib import Path


ROOT = Path(r"D:\BI\pcvkdataset_alternative_clean")
SOURCE = ROOT / "_review" / "possible_person"

# Selected after reviewing the generated contact sheets. The lists intentionally
# exclude obvious product/mannequin shots and visually repeated samples.
APPROVED = {
    "bali": {
        "1.jpg", "2.jpg", "4.jpg", "5.jpg", "6.jpg", "7.jpg", "8.jpg", "9.jpg",
        "10.jpg", "11.jpg", "12.jpg", "13.jpg", "14.jpg", "15.jpg", "16.jpg",
        "17.jpg", "18.jpg", "19.jpg", "20.jpg", "21.jpg", "22.jpg", "23.jpg",
        "24.jpg", "26.jpg", "28.jpg", "29.jpg", "30.jpg", "31.jpg", "32.jpg",
        "33.jpg", "34.jpg", "35.jpg", "38.jpg", "39.jpg", "40.jpg", "41.jpg",
        "42.jpg", "43.jpg", "44.jpg", "46.jpg", "47.jpg", "48.jpg", "50.jpg",
    },
    "sidoluhur": {
        "1.jpg", "4.jpg", "6.jpg", "7.jpg", "8.jpg", "9.jpg", "10.jpg", "12.jpg",
        "13.jpg", "15.jpg", "17.jpg", "22.jpg", "24.jpg", "31.jpg", "34.jpg",
        "35.jpg", "39.jpg", "40.jpg", "41.jpg", "42.jpg", "44.jpg", "46.jpg",
        "48.jpg", "50.jpg",
    },
}


def main() -> None:
    rows = []
    for label, filenames in APPROVED.items():
        target_folder = ROOT / "clean" / label
        target_folder.mkdir(parents=True, exist_ok=True)
        for filename in sorted(filenames):
            source = SOURCE / label / filename
            target = target_folder / filename
            if source.exists() and not target.exists():
                shutil.move(str(source), str(target))
                rows.append((label, filename, "promoted", "visual_review_fabric_focused", str(target)))
            elif target.exists():
                rows.append((label, filename, "already_clean", "visual_review_fabric_focused", str(target)))
            else:
                rows.append((label, filename, "missing", "not_found_in_review", str(target)))

    audit = ROOT / "alternative_visual_review_log.csv"
    with audit.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("class", "file", "decision", "reason", "target"))
        writer.writerows(rows)
    print(f"Wrote {audit}")


if __name__ == "__main__":
    main()
