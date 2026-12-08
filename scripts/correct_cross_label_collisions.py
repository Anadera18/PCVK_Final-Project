"""Move uncertain cross-label perceptual-hash collisions back to review.

Perceptual hashes are useful for near duplicates within a class, but a collision
across motif labels must be manually reviewed rather than removed as a duplicate.
This script never touches the original source dataset.
"""
from __future__ import annotations

import csv
import shutil
from pathlib import Path


ROOT = Path(r"D:\BI\pcvkdataset_clean")
SOURCE = ROOT / "_removed" / "near_duplicate" / "ceplok"
TARGET = ROOT / "_review" / "cross_label_duplicate" / "ceplok"
AUDIT = ROOT / "cross_label_collision_correction.csv"
FILES = (
    "commons_95120398_Collectie_NMvWereldculturen_RV-847-48_Batikpatroon_Ceplok_liring_voor_1891.jpg.jpg",
    "commons_95120547_Collectie_NMvWereldculturen_RV-847-70_Batikpatroon_Ceplok_danureja_voor_1891.jpg.jpg",
)


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    rows = []
    for filename in FILES:
        source = SOURCE / filename
        target = TARGET / filename
        if source.exists() and not target.exists():
            shutil.move(str(source), str(target))
            rows.append((filename, "moved_to_review", str(source), str(target)))
        elif target.exists():
            rows.append((filename, "already_in_review", str(source), str(target)))
        else:
            rows.append((filename, "not_found", str(source), str(target)))

    with AUDIT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("file", "decision", "previous_location", "review_location"))
        writer.writerows(rows)
    print(f"Wrote {AUDIT}")


if __name__ == "__main__":
    main()
