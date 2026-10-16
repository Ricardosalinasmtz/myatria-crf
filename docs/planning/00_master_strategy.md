# MYATRIA-CRF: Master Strategy

Authoritative project plan. It replaces the former `Initial_Prompt.md` (written for Windows, PowerShell and VS Code), which was retired on 2026-10-15 after being fully ported here and into `docs/data_dictionary.md`.

## 1. Goal, scope, non-goals

Find correlations and associations between **baseline patient variables** (CRF) and the **detection of atrial fibrillation (AF)** in the MY-ATRIA study.

- **Primary outcome:** `AF_rilevato` (English: `af_detected`) = AF detected in the 12-lead Holter or the manually reviewed 7-lead Holter. Includes brief AF (BAF).
- **Cohort:** patients with `Pz_Escluso == "No"`, which gives 637 patients (47 AF-positive, 7.4%).
- **Outcome is a parameter.** No analysis code hard-codes the outcome column. A later BAF analysis must be a one-line change.
- **Non-goals:** the BAF analysis, extraction of features from `Commenti`, and exploratory machine learning are future work only.
- **Cautious interpretation:** observational study with few events. Report associations, never causation.

### Study background
- Single-center, observational, prospective study (Stroke Center, Ospedale Maggiore, Bologna). Patients with recent ischaemic stroke (IS) or TIA and no AF history.
- 792 enrolled, 155 removed (insufficient Holter data), 637 analysed.
- Monitoring for 7 days: first 24 h with a 12-lead Holter (Welch Allyn H12+, columns `*_H12`), then 6 days with a 7-lead Holter (Welch Allyn H3+, columns `*_H3`).
- Definitions: clinical AF = episode of at least 30 s. BAF = AF or atrial flutter episode shorter than 30 s. Atrial flutter counts as AF.
- Local copy of the paper: `docs/references/MYATRIA-rationale.pdf`. DOI: https://doi.org/10.26502/fccm.92920489. Registration: https://clinicaltrials.gov/study/NCT04963647. Guideline: 2024 ESC AF Guidelines, https://doi.org/10.1093/eurheartj/ehae176.
- Statistics planned in the paper: descriptive statistics; univariate and multivariate logistic regression (the multivariate model uses factors associated in the univariate step); Wilcoxon or t-test for continuous variables; Fisher exact or chi-square for dichotomous variables; odds ratios; significance at p < 0.05.

## 2. Environment (Linux, OpenClaw, conda-forge)

| Item | Setting |
|---|---|
| OS and shell | Linux, bash |
| Distribution | Miniforge in `~/miniforge3` (conda 26.7.2). Activate with `source ~/miniforge3/bin/activate` |
| Project env | `/home/ricardo/projects/myatria-crf/.venv`, created with `conda create -p ... -c conda-forge python=3.12`. Python 3.12.15 |
| Specs | `environment.yml` (conda-forge, version ranges) and `pyproject.toml` (PEP 440 specifiers, ruff and pytest configuration) |
| Libraries | pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, seaborn, openpyxl, tabulate, pytest, pytest-cov, ruff |
| Code style | PEP 8, enforced with ruff (lint and format) |

Rules:
- Install everything into `.venv`. Prefer `conda install -p <env> -c conda-forge <pkg>`. Use `.venv/bin/python -m pip` only for packages missing from conda-forge. After any change, refresh `environment.yml` and `pyproject.toml`.
- Agents invoke `/home/ricardo/projects/myatria-crf/.venv/bin/python` by absolute path. No shell activation state to lose after a reboot.
- **Session-start check (mandatory):** run `.venv/bin/python -c "import sys; print(sys.executable)"` and confirm the path is inside the project. Then read `MEMORY-myatria-crf.md` and the latest `docs/planning/XX_phase_summary.md`. Do not install or run anything if the check fails.
- Long outputs go to a file in `tmp/` with a descriptive name (for example `tmp/pytest_out.txt`), then read the file.
- Use absolute paths in commands. In code use `pathlib.Path` built from a `PROJECT_ROOT` constant in `config.py`, never hard-coded separators.
- Deleting: move files to `trash/` instead of using `rm`. The only exception so far is the one-time deletion of the old `.git`, approved by the user on 2026-10-12.
- Ask before destructive or hard-to-reverse actions (`git push`, `git reset --hard`, force operations, history rewrites).
- In messages to the user, write abbreviations in full on first use.

## 3. Data layers and privacy

| Layer | Path | Content | Git |
|---|---|---|---|
| Raw | `data/raw/` | original `.txt` and `.xlsx` (read-only, never modified). Contains sensitive free text in `Commenti` and `Note` | **never tracked** (`data/raw/`, `*.xlsx` ignored) |
| Anonymized | `data/anonymized/myatria_crf_anonymized.tsv` | raw minus `Commenti` and `Note` (792 rows, 61 columns), same Italian names and codes (`Si`, `No`, `NR`, `DC`, blank) | **tracked**: git diffs show every data-quality correction |
| Processed | `data/processed/` | English names, binary encoding, derived variables | **tracked** (regenerable from the anonymized file) |

- `scripts/make_anonymized.py` builds the anonymized layer from raw. It is the only code that reads raw.
- All analysis code reads the anonymized file, so a fresh clone can run everything.
- Before each commit, check that no `Commenti` or `Note` text is in tracked files. Files in `tmp/` that contain such text (for example the old profile files) stay untracked.
- `ID_Paziente` stays as the pseudonymous key.
- The `.xlsx` is reference only. Ask the user before using any extra column from it.
- Data corrections: any change to a value is made in the anonymized layer by a documented commit, never in raw. Patient 571 already has `Mod_Rankin_Score` corrected from 7 to 1 by the user in both raw files.

## 4. Data-handling rules

Full column dictionary: `docs/data_dictionary.md`.

- `Si` becomes 1, `No` becomes 0 (nullable `Int8`). `Sesso` becomes `male` (1 = M).
- `NR` (not recorded) and blank both become `<NA>`. The original code is kept in `data/processed/missing_codes.csv` (patient, column, original code), so the distinction survives in the data-quality report.
- Never replace a missing value with 0, a default, or an imputed value in processed data.
- `AF_in_H3_Manually` stays a 3-level categorical. In the anonymized layer the codes stay `Si`, `No`, `DC`; in the processed layer `af_h3_manual` uses English labels `Yes`, `No`, `TBC` (`DC` = "Da confermare" = to be confirmed). A derived `af_h3_manual_pos` is 1 for Yes, 0 for No, `<NA>` for TBC. The round-trip test includes the `DC` to `TBC` mapping.
- `AF_rilevato` was computed in Excel as OR(`AF_in_H12` = Si, `AF_in_H3_Manually` = Si). It is recomputed and asserted equal in a test.
- Translation is a documented 1:1 mapping, lossless except `NR` and blank to `<NA>`. A round-trip test reproduces the anonymized file exactly.
- Giorni_Monitoraggio_H3 up to 7 is legitimate (some patients removed the recorder after 7 days). Not a data error.
- All patients with 0 hours of 12-lead or 0 days of 7-lead monitoring are excluded patients. No included patient has zero monitoring.
- BMI = weight_kg / (height_cm / 100)^2, only when both are present, otherwise `<NA>`. Only 497 of 637 included patients have a BMI.
- Out-of-range values (for example mRS above 6) become `<NA>` and are logged in the data-quality report.

### Score columns (confirmed from the user's Access VBA code, `docs/references/HASBLED_CHDDSVAS_CIRS_vba.txt`)
- `HASBLED`: hypertension, prior stroke, renal impairment, hepatic impairment, bleeding predisposition, labile INR, age above 65, drugs predisposing to bleeding (`Farmaci_Sanguinamento`), alcohol (`Alcolici`), 1 point each.
- `CHDDSVAS` (CHA₂DS₂-VASc): heart failure 1, hypertension 1, age above 74 = 2, diabetes 1, prior stroke 2, vascular disease 1, age 65 to 74 = 1, female 1.
- `CIRS_Comorbidita`: number of the 14 CIRS systems with score above 2.
- `CIRS_Severita`: sum of the 14 system scores divided by the number of systems with score above 0, rounded to 2 decimals (0 if none).
- **Suspected bug in the user's VBA (under investigation, 2026-10-16):** in the Genito_Urinarie block the sum line reads `y = y + CIRS_Urinarie` while the tests around it use `CIRS_Genito_Urinarie`. If `CIRS_Urinarie` does not exist in the Access table, the GU score was never added to the sum. Data supports this: of 90 patients with `CIRS_Genito_Urinarie > 0`, 87 stored `CIRS_Severita` values match the formula with GU left out of the sum and none match it with GU included. The user will check whether the field `CIRS_Urinarie` exists. The VBA file in `docs/references/` stays as written.
- **Mismatches between stored and recomputed scores:** `CIRS_Severita` 123 of 792 (102 in included patients): 87 (73 included) match the code as written, i.e. GU missing from the sum; 36 (29 included) match neither version and are probably items edited after the score was computed. `CHDDSVAS` 10, `HASBLED` 4, `CIRS_Comorbidita` 2 mismatches are unrelated to the GU line. 110 of 637 included patients have at least one mismatch, 7 of them AF-positive.
- **Policy (user decision):** the stored CRF values are used in the primary analysis. In the sensitivity analysis the scores are recomputed from the recorded items. For `CIRS_Severita` the recomputation uses the **intended** formula (GU included), not the VBA as written, because the written code only reproduces the stored values; the exact definition stays pending the user's investigation. The data-quality report lists all mismatches with patient IDs. Raw data is never modified.
- **HAS-BLED and `FANS_Antiaggreganti` (pending the physicians):** the VBA uses `Farmaci_Sanguinamento` for the HAS-BLED drugs item and ignores `FANS_Antiaggreganti` (NSAIDs and antiplatelets). Among included patients 234 have FANS = Si, 73 of them also `Farmaci_Sanguinamento` = Si. The CRF hypertension item is any hypertension, while standard HAS-BLED uses uncontrolled hypertension; also to be raised with the physicians. A HAS-BLED variant including FANS is a sensitivity candidate once the rule is confirmed.

### Open data items
- Patient 240: excluded with no exclusion reason recorded. Logged in the data-quality report, not blocking. The user is looking for the reason.
- `Giorni_Monitoraggio_H3` and `Ore_Monitoraggio_H12` for excluded patients are not analysed.

## 5. Statistical analysis plan

Reporting follows STROBE (https://www.strobe-statement.org/). TRIPOD for any predictive modeling (https://www.tripod-statement.org/).

1. **Cohort flow:** 792 enrolled, 155 excluded (by reason), 637 analysed.
2. **Table 1** stratified by outcome: continuous variables as mean ± SD and median [IQR], binary and categorical variables as n (%), plus the missing count per variable.
3. **Univariate associations** of each candidate variable with the outcome:
   - continuous and ordinal: Mann-Whitney U and Welch t-test
   - binary and categorical: Fisher exact test (preferred given 47 events), chi-square as a check
   - univariable logistic regression: odds ratio, 95% confidence interval, p-value
   - effect sizes: rank-biserial correlation, Cramér's V or phi
   - raw p-values and Benjamini-Hochberg adjusted p-values
4. **Predictor correlations:** Spearman matrix for continuous and ordinal variables, phi or Cramér's V for categorical pairs, heatmap, variance inflation factors.
5. **Multivariable logistic regression:**
   - candidates from the univariate step (p < 0.05, with p < 0.10 and a clinically chosen set as checks)
   - about 4 to 5 predictors at most (47 events); consider penalised logistic regression (L1/L2, or Firth if a maintained implementation is available)
   - never put a composite score and its components in the same model (CHA₂DS₂-VASc with its components, HAS-BLED with its components, CIRS severity with the CIRS items)
   - report odds ratios with 95% confidence intervals, AUC with bootstrap interval, calibration plot, and a goodness-of-fit check
6. **Sensitivity analyses:**
   - (a) exclude the 111 patients whose negative outcome depends on an unconfirmed 7-lead result (`af_h12 = No` and `af_h3_manual = DC`)
   - (b) adjust for monitoring duration
   - (c) complete-case versus multiple imputation (see below)
   - (d) secondary outcomes: `af_h12` alone, and `af_h3_manual = Si`
   - (e) recomputed scores instead of stored scores (see section 4; `CIRS_Severita` with the intended formula, GU included)
   - (f) HAS-BLED variant including `FANS_Antiaggreganti` (only after the physicians confirm the rule)
   - The list of named score variants (stored, recomputed, HAS-BLED with FANS) is fixed before any outcome analysis, to avoid trying many variants.
7. **Missing data (user approved):** complete-case per model is the primary analysis, documented per model. Multiple imputation (for example `sklearn.impute.IterativeImputer` or `statsmodels` MICE) is a sensitivity analysis only, for models where missingness matters (BMI, weight, height). The data-quality phase tests whether missingness is associated with the outcome (Fisher test on missing indicators).
8. **Exploratory machine learning:** future work, not part of this project.

## 6. Figures, tables, naming

- Every figure comes from one function in `src/myatria_crf/plots.py` that takes data and parameters and returns a matplotlib `Figure`. One saver function writes files.
- `scripts/run_all.py` regenerates every processed file, table and figure from the anonymized data with one command.
- Names: `reports/figures/pXX_NN_<outcome>_<slug>.png` (300 dpi, SVG where useful) and `reports/tables/pXX_NN_<slug>.csv` plus `.md`, where XX is the phase and NN the sequence number.
- English labels, units, n per group, outcome name in titles. Fixed random seed from `config.py`, non-interactive backend (`Agg`), no manual edits of outputs.

## 7. Testing

- Tests live in `tests/` (pytest conventions, shared fixtures in `conftest.py`, small synthetic data in `tests/fixtures/`). Configuration in `pyproject.toml` (`testpaths`, `pythonpath = ["src"]`).
- Tests that need raw data skip when it is absent. Everything else runs on the anonymized file.
- Minimum tests: loader returns 792 × 61 with unique IDs; translation round trip is lossless; `<NA>` counts equal blank plus `NR` counts; BMI is `<NA>` when weight or height is missing; recomputed `af_detected` equals stored `AF_rilevato`; cohort filter gives 637 rows and 47 positives; out-of-range rules on synthetic data; patient 571 has mRS 1; statistical helpers match known answers (for example an odds ratio from a 2×2 table); plot functions return a Figure and file names follow the convention; anonymized file contains no `Commenti` or `Note` column.
- Before every commit run:
  `.venv/bin/python -m pytest -q tests > tmp/pytest_out.txt 2>&1` and `.venv/bin/ruff check . > tmp/ruff_out.txt 2>&1`.

## 8. Project structure (authoritative)

```
myatria-crf/
├── README.md
├── MEMORY-myatria-crf.md          # project memory, read at every session start
├── environment.yml  pyproject.toml  .gitignore  .gitattributes
├── .venv/                         # conda-forge env (ignored)
├── data/
│   ├── raw/                       # original files, read-only, NOT tracked
│   ├── anonymized/                # raw minus Commenti and Note, tracked
│   └── processed/                 # English, encoded, derived, tracked
├── docs/
│   ├── planning/                  # 00_master_strategy.md, XX_phase_plan.md, XX_phase_summary.md
│   ├── references/                # paper PDF, VBA scoring code
│   └── data_dictionary.md
├── src/myatria_crf/               # importable package: config, io, translate, cleaning, stats, models, plots
├── scripts/                       # command-line entry points: make_anonymized.py, run_all.py
├── tests/
├── reports/figures/  reports/tables/  reports/af_correlation_report.md
├── tmp/                           # scratch and command output (ignored)
└── trash/                         # recoverable deletions (ignored)
```

`src/myatria_crf/` holds reusable logic. `scripts/` only calls it in order and contains no statistics or cleaning rules.

## 9. Git workflow

- Fresh repository on branch `main`, created 2026-10-15 (the old repository was deleted with the user's approval). Identity comes from the global config.
- `.gitignore` covers `.venv/`, `data/raw/`, `*.xlsx`, `tmp/*`, `trash/*` (folders kept with `.gitkeep`) and caches. `.gitattributes` sets LF line endings.
- One commit per phase, after tests pass, with message `phase-XX: short summary` and a bullet list of changes. Commit more often after meaningful steps.
- **In interactive work, show the changes to the user and let them review before committing.** Never `git push` unless the user asks.
- Per phase: plan file, steps, tests pass, summary file, memory update, commit.
- **Remote `origin`:** `git@github.com:Ricardosalinasmtz/myatria-crf.git` (added 2026-10-16; the GitHub repository is empty, so the first push needs no `pull --rebase`). SSH form because this machine authenticates to GitHub with a key. Only the user pushes, on request.
- **SSH key:** `~/.ssh/id_ed25519_github_macbook` (passphrase-protected). `~/.ssh/config` has a `Host github.com` block pointing to it with `IdentitiesOnly yes`. Before a push the user unlocks the key in their own terminal: `SSH_AUTH_SOCK=/run/user/1000/gnupg/S.gpg-agent.ssh ssh-add ~/.ssh/id_ed25519_github_macbook`. The explicit socket is needed because the agent that my exec sessions read differs from the one a plain `ssh-add` writes to. If a push fails with `Permission denied (publickey)`, re-run that line first (gpg-agent drops keys after idle). Checked 2026-10-16: the key is loaded and `git ls-remote origin` succeeds (empty repository).
- Never track the `.venv`, raw data or `tmp/` content; check `git status` before any push. Planning docs are committed before code.
- Project memory (`MEMORY-myatria-crf.md`) is updated at the end of each step or phase: current phase and step, user decisions, data findings, working commands, pitfalls.

## 10. Roles and delegation

- **toph-data-analyst:** Phases 0 to 5 as one persistent session (code accumulates in `src/myatria_crf/`).
- **katara-document-writer:** Phase 6 report from the final tables and figures.
- **aang-auditor:** audit at the end of Phase 2 (data quality) and Phase 5 (statistics).
- **sokka-orchestrator:** briefs each agent (project name, location, structure, memory file, git rule, these data rules), verifies that planning docs exist before work, and relays all questions to the user. Any ambiguity about a column, value or clinical definition is asked to the user, never guessed.

## 11. Phase roadmap

For every phase: plan file, steps, tests pass, summary file, memory update, commit.

| Phase | Name | Deliverables | Acceptance |
|---|---|---|---|
| 0 | Setup and strategy | repo, `.venv`, env files, folder layout, anonymized file, this strategy, data dictionary, first commit | env check passes; anonymized file identical to raw minus 2 columns; no free text in tracked files |
| 1 | Loading and translation | `io.py`, `translate.py`, processed dataset, `missing_codes.csv`, tests | 792 × 61 loaded; lossless round trip |
| 2 | Data quality and cohort | `cleaning.py`, cohort flow, missingness report (blank and `NR` separately, by outcome), score mismatch table, BMI, tests; **audit** | 637 patients and 47 positives; mismatches listed with IDs |
| 3 | Descriptive statistics | Table 1 by outcome, distribution plots, tests | table and figures regenerate from one command |
| 4 | Univariate and correlations | univariate tests, odds ratios, BH correction, heatmaps, variance inflation factors, forest plot, tests | tables match synthetic known answers |
| 5 | Multivariable and sensitivity | models, penalised alternative, sensitivity analyses (a to e), ROC and calibration; **audit** | events-per-variable respected; limitations stated |
| 6 | Final report | `reports/af_correlation_report.md`, `run_all.py` verified from a clean state, README finalised | clean-clone reproduction |

## 12. Risks and open questions

- Few events (47): unstable multivariable models. Keep them small and say so.
- 111 patients are negative only because the 7-lead result is "to be confirmed". Sensitivity analysis (a) covers this.
- Missing weight and height limit BMI to 497 of 637 patients.
- Stored score mismatches (section 4) in 17.3% of included patients; the `CIRS_Severita` bug is under investigation.
- Open: reason for patient 240's missing exclusion reason (not blocking).
- Open: whether the `.xlsx` extra columns are needed (default: not used).

## 13. Glossary of discussion labels

Labels used during the planning discussion (2026-10-12 to 2026-10-16), kept so the decisions stay understandable later.

| Label | Question or decision | Resolution |
|---|---|---|
| E1 | Python environment | conda-forge via Miniforge, project env `.venv` |
| E2 | Keep `data/` out of git? | Raw never tracked; anonymized and processed layers tracked (changed 2026-10-15) |
| E3 | Optional exploratory machine learning | Future work only |
| E4 | Missing-data strategy | Complete-case per model as primary; multiple imputation as sensitivity analysis |
| Q1 | Is `Farmaci_Sanguinamento` the HAS-BLED drugs item? | Yes (VBA code) |
| Q2 | Is `Predisposizione_Sanguinamento` the HAS-BLED bleeding item? | Yes (VBA code) |
| Q3 | Is `Alcolici` the HAS-BLED alcohol item? | Yes (VBA code) |
| Q4 | Meaning of `CIRS_Comorbidita` | Number of the 14 CIRS systems with score above 2 |
| Q5 | Meaning of `CIRS_Severita` | Sum of the 14 scores / number of systems above 0, 2 decimals (the VBA as written drops the GU score, suspected bug) |
| Q6 | Is `CHDDSVAS` the CHA₂DS₂-VASc score? | Yes |
| Q7 | Is `HASBLED` the HAS-BLED score? | Yes |
| Q8 | Why does `Giorni_Monitoraggio_H3` reach 7 days? | Legitimate: some patients removed the recorder after 7 days |
| Q9 | Zero-monitoring patients in the cohort | None: all are excluded patients |
| D1 | Is `CIRS_Urinarie` the same field as `CIRS_Genito_Urinarie`? | Reopened 2026-10-16: suspected VBA bug, the user is checking the Access table |
| D2 | Which score values in the analysis? | Stored CRF values primary; recomputed scores as sensitivity analysis |
| D3 | What to do with stored scores that disagree with the formulas? | Keep stored values, list all mismatches with patient IDs in the Phase 2 report, never modify raw data |
