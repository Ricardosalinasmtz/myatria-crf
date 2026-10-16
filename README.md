# myatria-crf

Association analysis between baseline CRF variables and AF detection in the MY-ATRIA study (637 analysed patients). Plan: `docs/planning/00_master_strategy.md`. Column meanings: `docs/data_dictionary.md`.

## Setup (Linux, Miniforge)
    source ~/miniforge3/bin/activate
    conda env create -p .venv -f environment.yml     # or reuse the existing .venv
    .venv/bin/python -c "import sys; print(sys.executable)"   # must point inside this project

## Data
- `data/raw/` original files, never tracked (contain sensitive free text). Place them there by hand.
- `.venv/bin/python scripts/make_anonymized.py` builds `data/anonymized/myatria_crf_anonymized.tsv` (tracked).

## Tests and lint
    .venv/bin/python -m pytest -q tests
    .venv/bin/ruff check .

## Reproduce all outputs
    .venv/bin/python scripts/run_all.py     # added in a later phase
