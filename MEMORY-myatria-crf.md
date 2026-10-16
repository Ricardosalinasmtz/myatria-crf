# MEMORY-myatria-crf.md

Project-specific memory for the MYATRIA CRF data analysis. Plan: `docs/planning/00_master_strategy.md`. Column meanings: `docs/data_dictionary.md`.
<!-- project: github.com/Ricardosalinasmtz/sokka-orchestrator -->

## Current status (2026-10-16)
- **Phase 0 built and staged, awaiting the user's diff review, then commit `phase-00: ...`** (no push). Contents: fresh git repo (`main`), `.venv` (conda-forge, Python 3.12.15, pandas 3.0.6, scipy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1, ruff 0.17.0), folder layout, strategy, data dictionary, `scripts/make_anonymized.py`, anonymized data (792 x 61), README, `environment.yml`, `pyproject.toml`. ruff clean, 0 free-text leaks in tracked files.
- Next: commit, write `docs/planning/01_phase_plan.md`, brief toph-data-analyst for Phase 1 (loading and translation).
- Env check: `.venv/bin/python -c "import sys;print(sys.executable)"`. `conda create` took about 10 min (slow transaction step, not hung).

## Open items
- **Suspected bug in the user's VBA** (`docs/references/HASBLED_CHDDSVAS_CIRS_vba.txt`, lines 123-128): `y = y + CIRS_Urinarie` instead of `CIRS_Genito_Urinarie`. The user will check whether the field `CIRS_Urinarie` exists in the Access table. Until then the sensitivity analysis recomputes `CIRS_Severita` with the intended formula (GU included).
- `FANS_Antiaggreganti` possibly belongs in HAS-BLED (drugs item); also the CRF hypertension item is "any" while HAS-BLED uses uncontrolled hypertension. The user will ask the physicians. Sensitivity candidate (f).
- Patient 240: excluded, no exclusion reason recorded. Not blocking; logged in the Phase 2 data-quality report. The user is looking for the reason.

## Decisions
- Labels E1-E4, Q1-Q9, D1-D3 used in the discussion are explained in `docs/planning/00_master_strategy.md`, section 13 (glossary).
- Git remote (2026-10-16): `origin` = `git@github.com:Ricardosalinasmtz/myatria-crf.git` (empty repo, `git ls-remote` works). Key `~/.ssh/id_ed25519_github_macbook`; before a push the user runs `SSH_AUTH_SOCK=/run/user/1000/gnupg/S.gpg-agent.ssh ssh-add ~/.ssh/id_ed25519_github_macbook` in their own terminal; if push fails with `Permission denied (publickey)`, repeat it. Details in the strategy, section 9. Never push without the user's request.
- Environment: Miniforge (`~/miniforge3`, conda 26.7.2), project env `.venv` (Python 3.12) created with `conda create -p`. Agents call `.venv/bin/python` by absolute path (2026-10-12).
- Git: clean repository. The old scaffold repo (commit `27dcdba`) was deleted with the user's one-time permission, bypassing the never-delete rule for that case only (2026-10-12). Interactive commits: show the diff, the user approves, never push.
- Data layers (2026-10-15): `data/raw/` and `*.xlsx` never tracked (sensitive free text). `data/anonymized/` (raw minus `Commenti` and `Note`, Italian codes) and `data/processed/` (English, encoded) are tracked. `Commenti` and `Note` are not analysed.
- Encoding (approved): `Si`/`No` to 1/0 (nullable Int8); `NR` and blank to `<NA>` with original codes in `data/processed/missing_codes.csv`; `DC` kept as a category, shown as `TBC` in the processed layer (anonymized layer keeps `DC`; approved 2026-10-16); derived `af_h3_manual_pos`.
- `Initial_Prompt.md` fully ported to the strategy and dictionary, then moved to `trash/` (untracked, holds Windows paths).
- Optional exploratory machine learning: future work only. BAF as outcome: future work (outcome is a parameter).
- Missing data (approved 2026-10-12): complete-case per model is primary; multiple imputation only as sensitivity analysis for BMI, weight, height; test whether missingness relates to the outcome.
- Scores (2026-10-15): Q1-Q7 resolved from the user's Access VBA code. Stored CRF values are the primary analysis; recomputed scores are the sensitivity analysis; full mismatch table with patient IDs in the Phase 2 report; raw data never modified (D2 and D3 confirmed). Fix the list of named score variants (stored, recomputed, HAS-BLED with FANS) before any outcome analysis.
- `Giorni_Monitoraggio_H3` up to 7 is legitimate (recorder removed after 7 days). All zero-monitoring patients (12-lead 0 h: 36; 7-lead 0 d: 67) are excluded; no included patient has zero monitoring.

## Key data facts (verified on Linux)
- Raw `.txt`: UTF-8, 792 rows x 63 columns, 0 malformed rows, unique IDs, patient 571 `Mod_Rankin_Score` = 1 (corrected by the user from 7 in both raw files). Cohort 637 included, 47 AF-positive (7.4%); 111 negatives depend on an unconfirmed (`DC`) 7-lead result.
- Blank cells only in `Peso` (66), `Altezza` (168), `Criteria_Esclusione` (638), `Note` (671). BMI available for 497 of 637 included.
- Score mismatches stored vs recomputed (all 792 / included 637): `CIRS_Severita` 123 / 102 (87 / 73 match the VBA as written, GU missing from the sum; 36 / 29 match neither, probably items edited later); `CIRS_Comorbidita` 2 / 1; `HASBLED` 4 / 4; `CHDDSVAS` 10 / 10. 110 of 637 included patients (17.3%) have at least one mismatch, 7 AF-positive.
- `FANS_Antiaggreganti` = Si in 234 included patients; 73 of them also have `Farmaci_Sanguinamento` = Si.

## Learnings and pitfalls
- The raw file has 3890 physical lines for 792 rows (multi-line quoted `Commenti`). Line-based readers break; use a proper CSV parser.
- The `Cols: 1 1 1 ...` line in the old Windows `data_profile.txt` was a print artifact (63 flags, not counts); its value counts were all correct.
- My 2026-10-15 claim that the GU mismatches were "stale values, not a bug" was wrong; the data pattern (87 of 90 GU>0 rows match the sum without GU, none with it) points to the VBA line. Check the code against the data before explaining a mismatch.
- Keep the memory file free of superseded text: edit entries in place instead of appending "(superseded)" lines.
