"""Prepare a separate five-class dataset for the alternative Batik Lens demo.

The original dataset and the previously cleaned dataset are never changed.
This uses the existing conservative screen: unreadable/tiny files, exact and
near duplicates, and possible people are separated from the trainable copy.
"""
from __future__ import annotations

from pathlib import Path

import clean_dataset as cleaner


cleaner.OUTPUT = Path(r"D:\BI\pcvkdataset_alternative_clean")
cleaner.REPORTS = cleaner.OUTPUT / "_reports"
cleaner.CLASSES = {
    "batik-parang": "parang",
    "batik-kawung": "kawung",
    "batik-megamendung": "megamendung",
    "batik-bali": "bali",
    "batik-sidoluhur": "sidoluhur",
}


if __name__ == "__main__":
    cleaner.main()
