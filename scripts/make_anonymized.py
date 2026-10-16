"""Build the anonymized CRF copy: raw file minus the free-text columns.

Reads  data/raw/MYATRIA-05-AUG-2021-qry_Pazienti.txt  (never modified)
Writes data/anonymized/myatria_crf_anonymized.tsv      (tracked in git)

Only the columns Commenti and Note are removed. Every other cell is written
exactly as read (all values kept as strings, no NA conversion), so a git diff of
the output shows precisely what a data-quality correction changed.
"""

from __future__ import annotations

import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "data" / "raw" / "MYATRIA-05-AUG-2021-qry_Pazienti.txt"
OUT = PROJECT_ROOT / "data" / "anonymized" / "myatria_crf_anonymized.tsv"
DROP = ("Commenti", "Note")
EXPECTED_ROWS, EXPECTED_COLS = 792, 63


def main() -> None:
    with RAW.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t", quotechar='"'))
    header, data = rows[0], rows[1:]
    assert len(header) == EXPECTED_COLS, len(header)
    assert len(data) == EXPECTED_ROWS, len(data)
    assert all(len(r) == len(header) for r in data)
    keep = [i for i, h in enumerate(header) if h not in DROP]
    assert len(keep) == EXPECTED_COLS - len(DROP)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(
            fh, delimiter="\t", quotechar='"', lineterminator="\n"
        )
        writer.writerow([header[i] for i in keep])
        for r in data:
            writer.writerow([r[i] for i in keep])
    print(f"wrote {OUT} ({len(data)} rows x {len(keep)} cols)")


if __name__ == "__main__":
    main()
