# Data dictionary: MYATRIA CRF

Source: `data/raw/MYATRIA-05-AUG-2021-qry_Pazienti.txt` (tab-delimited, UTF-8, 792 rows × 63 columns, decimal point `.`). The anonymized layer drops `Commenti` and `Note` (61 columns). Parse with a proper CSV parser: the raw file has multi-line quoted text (3890 physical lines for 792 rows).

## Value conventions
| Code | Meaning | Processed value |
|---|---|---|
| `Si` | Yes | 1 |
| `No` | No | 0 |
| `NR` | not recorded | `<NA>` (original code kept in `data/processed/missing_codes.csv`) |
| blank | no data | `<NA>` (same side table) |
| `DC` | "Da confermare", to be confirmed (only `AF_in_H3_Manually`) | anonymized layer keeps `DC`; processed layer uses English label `TBC` |

## Data correction log
- Patient `ID_Paziente = 571`: `Mod_Rankin_Score` changed from 7 (invalid) to 1 by the user, in both raw files, before the project started.

## Columns
Meanings of the score-related columns were confirmed by the user's Access VBA code (`docs/references/HASBLED_CHDDSVAS_CIRS_vba.txt`). Open points are flagged in the rows themselves.

| Italian column | English name | Meaning and values |
|---|---|---|
| `ID_Paziente` | `patient_id` | unique ID (792 distinct), pseudonymous key |
| `Pz_Escluso` | `excluded` | Si = 155, No = 637. Cohort filter: keep No |
| `Criteria_Esclusione` | `exclusion_reason` | "Dati mancanti" 130, "Decisione del Paziente" 13, "Altro" 11, blank 1 (patient 240). For the cohort flow only |
| `Commenti` | not kept | free-text Holter report, sensitive, removed from anonymized layer |
| `Note` | not kept | free text, sensitive, removed from anonymized layer |
| `Sesso` | `male` | M = 1, F = 0 |
| `Eta` | `age` | years |
| `Peso` | `weight_kg` | blank in 66 of 792 (56 of 637 included) |
| `Altezza` | `height_cm` | blank in 168 of 792 (139 of 637 included) |
| `Razza` | `ethnicity` | Caucasica, Asiatica, Africana, Indoamericana (Caucasian, Asian, African, Indigenous American) |
| `Motivo_Ricovero` | `admission_reason` | IS (ischaemic stroke) or TIA |
| `Palpitazioni` | `palpitations` | Si/No/NR |
| `Letargia` | `lethargy` | Si/No/NR |
| `Dispnea` | `dyspnea` | Si/No/NR |
| `Insonnia` | `insomnia` | Si/No/NR |
| `Vertigini` | `dizziness` | Si/No/NR |
| `Oppressione_Toracica` | `chest_tightness` | Si/No/NR |
| `Ipertensione` | `hypertension` | Si/No |
| `Diabete` | `diabetes` | Si/No/NR |
| `Malattia_Vascolare` | `vascular_disease` | Si/No/NR |
| `Precedente_Stroke` | `prior_stroke` | Si/No/NR |
| `Familiarita_FA` | `family_history_af` | Si/No/NR |
| `Ipertiroidismo` | `hyperthyroidism` | Si/No/NR |
| `BPCO` | `copd` | chronic obstructive pulmonary disease, Si/No/NR |
| `Insufficienza_Cardiaca` | `heart_failure` | Si/No/NR |
| `Cardiopatia_Valvolare` | `valvular_heart_disease` | Si/No/NR |
| `Disfunzione_Sistolica` | `systolic_dysfunction` | Si/No/NR |
| `Farmaci_Sanguinamento` | `bleeding_predisposing_drugs` | HAS-BLED drugs item (confirmed by VBA code) |
| `Predisposizione_Sanguinamento` | `bleeding_predisposition` | HAS-BLED bleeding item (confirmed by VBA code) |
| `Apnea_Notturna` | `sleep_apnea` | Si/No/NR |
| `Fumo_Tabacco` | `smoking` | Si/No/NR |
| `Alcolici` | `alcohol_use` | HAS-BLED alcohol item (confirmed by VBA code) |
| `Droghe` | `drug_use` | recreational drugs, Si/No/NR |
| `Renale_Compromessa` | `renal_impairment` | Si/No |
| `Epatica_Compromessa` | `hepatic_impairment` | Si/No |
| `Anticoagulante` | `anticoagulant` | Si/No/NR |
| `INR_Labile` | `labile_inr` | Si/No/NR |
| `FANS_Antiaggreganti` | `nsaids_antiplatelets` | Si/No/NR. Not part of the HAS-BLED VBA code; possible HAS-BLED drugs item, pending the physicians (sensitivity candidate) |
| `CIRS_Cardiaca` | `cirs_cardiac` | Cumulative Illness Rating Scale item, 0 to 4 |
| `CIRS_Ipertensione` | `cirs_hypertension` | 0 to 4 |
| `CIRS_Vascolare` | `cirs_vascular` | 0 to 4 |
| `CIRS_Respiratoria` | `cirs_respiratory` | 0 to 4 |
| `CIRS_Occhio_Orecchio` | `cirs_eye_ear` | 0 to 4 |
| `CIRS_Gastrointestinale_Sup` | `cirs_gi_upper` | 0 to 4 |
| `CIRS_Gastrointestinale_Inf` | `cirs_gi_lower` | 0 to 4 |
| `CIRS_Epatiche` | `cirs_hepatic` | 0 to 4 |
| `CIRS_Renali` | `cirs_renal` | 0 to 4 |
| `CIRS_Genito_Urinarie` | `cirs_genitourinary` | 0 to 4. The user's VBA adds `CIRS_Urinarie` to the severity sum instead of this field (suspected bug, under investigation) |
| `CIRS_Moscolo_Scheletriche` | `cirs_musculoskeletal` | 0 to 4 |
| `CIRS_Nervoso` | `cirs_nervous` | 0 to 4 |
| `CIRS_Endocrino_Metaboliche` | `cirs_endocrine_metabolic` | 0 to 4 |
| `CIRS_Psichiatrico` | `cirs_psychiatric` | 0 to 4 |
| `CIRS_Comorbidita` | `cirs_comorbidity_index` | number of the 14 systems with score above 2 (0 to 4 observed). 2 stored values differ from the recomputed value |
| `CIRS_Severita` | `cirs_severity_index` | intended: sum of the 14 items / number of items above 0, rounded to 2 decimals, 0 if none. 123 stored values differ from this (102 in included patients): 87 match the VBA as written (GU missing from the sum, suspected bug), 36 match neither |
| `CHDDSVAS` | `cha2ds2_vasc` | CHA₂DS₂-VASc, 0 to 8 observed. 10 stored values differ from the recomputed value |
| `HASBLED` | `has_bled` | HAS-BLED, 0 to 5 observed (formula max 9). 4 stored values differ from the recomputed value. The VBA ignores `FANS_Antiaggreganti` (to be checked with the physicians) |
| `Mod_Rankin_Score` | `mrs` | modified Rankin Scale, valid 0 to 6, observed 0 to 4 |
| `NIHSS` | `nihss` | NIH Stroke Scale, 0 to 42 |
| `Ore_Monitoraggio_H12` | `h12_monitoring_hours` | hours of 12-lead Holter (first 24 h). 0 only in excluded patients |
| `Giorni_Monitoraggio_H3` | `h3_monitoring_days` | days of 7-lead Holter, 0 to 7. 7 is legitimate (recorder removed after 7 days). 0 only in excluded patients |
| `AF_in_H12` | `af_h12` | AF in the 12-lead Holter, Si/No |
| `AF_in_H3_Manually` | `af_h3_manual` | AF in the 7-lead Holter after manual review: Si / No / DC in the anonymized layer, Yes / No / TBC in the processed layer (3-level categorical) |
| `AF_rilevato` | `af_detected` | **primary outcome** = Si if `AF_in_H12 = Si` or `AF_in_H3_Manually = Si` |
| (derived) | `af_h3_manual_pos` | 1 if `af_h3_manual` = Yes, 0 if No, `<NA>` if TBC |
| (derived) | `bmi` | weight_kg / (height_cm / 100)^2 when both present |

## Verified profile (re-run on Linux, 2026-10-12)
- Included patients (n = 637):

| `AF_in_H12` | `AF_in_H3_Manually` | `AF_rilevato` | n |
|---|---|---|---|
| No | No | No | 479 |
| No | DC | No | 111 |
| No | Si | Si | 16 |
| Si | No | Si | 8 |
| Si | DC | Si | 12 |
| Si | Si | Si | 11 |

  (Codes shown as in the anonymized layer; in the processed layer `DC` is `TBC`.) 47 of 637 positive (7.4%). The 111 No/DC patients are negative only because the 7-lead result is unconfirmed (sensitivity analysis).
- Blank cells in all 792 rows: `Peso` 66, `Altezza` 168, `Criteria_Esclusione` 638 (expected, filled only for excluded). No whitespace-only cells.
- `NR` appears in 24 columns, most often `Familiarita_FA` (41 of 792; 35 of 637 included), then `Palpitazioni` 20, `Alcolici` 19, `Vertigini` 19, `Insonnia` 19, `Oppressione_Toracica` 19.
- Excluded patient without a reason: patient 240.
