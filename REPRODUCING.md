# REPRODUCING — PRIME-DS

This document explains how a third party reproduces the numbers, tables and figures in the
accompanying article, **and states precisely what cannot be reproduced from this repository alone
and why**. It is written for someone who has the repository, an internet connection, and no prior
knowledge of the project.

---

## 0. What is reproducible, and what is not

| | Status | See |
|---|---|---|
| Layer B (structural alerts) | **reproducible** — pure code | — |
| Layer D (read-across) | **reproducible, but not from code alone** — its analogue pool *is* the Layer A record index, so the index must be rebuilt first | §2.2, §3.3 |
| Schemes 2–4 | **reproducible** — drawn by executing the engine's own rule strings | §3.10 |
| Scheme 1 | **reproducible** — traced from the live branch order in `p66` | §3.10 |
| Figure 1 | **reproducible** — the architecture diagram `s25` draws. It is a drawing, not a derivation: it depicts the layers rather than reading them out of the code | §3.10 |
| **Layer C (statistical model)** | **reproducible** — `s27` restores the published split and retrains. It then verifies the rebuild against the released model, *if you have that model* (§2.1); without it the restore still runs and `s27` exits 4 rather than 0 | §2.4, §3.2 |
| Applicability domain, `d_max` — Tables 5, 6, 9; Figure 4 | reproducible from the restored training set, or from the released fingerprint cache | §2.1, §3.2 |
| Tables 7, 8, 10; Tables S1–S4 | **reproducible** once the inputs above are in place | §3.8, §3.11 |
| Layer A (experimental record index) | **reproducible** — rebuilt from the published seed plus the restored training split | §2.2, §3.3 |
| The four-layer ensemble rows of Tables 2, 4, 5 | **the pipeline that produces them runs only after the index is rebuilt** — without it Layers A and D never fire and you measure Layers B+C. See §9 item 4 for the one respect in which a rebuilt index is not the index the article used | §3.3, §9 |
| Tables 2 and 4 — commercial comparison | **not reproducible** without Derek Nexus and Sarah Nexus licences | §8 |

The **code** is complete and public, and so are the split manifest and the record-index seed. The
**raw Ames structures** are not redistributed, because the upstream compilation states no licence —
but `s27` rebuilds exactly the structures the article used by joining the manifest to the source
dataset, so the absence does not block reproduction. The **record index is not redistributed
either**, for the same reason: it embeds the training structures and their labels. It is rebuilt
instead, in §3.3, from the published seed and the restored training split. The **trained model** is
archived separately as a convenience and as the reference the rebuild is checked against. The
**commercial-tool columns** cannot be regenerated without a licence.

Read §3.3 before you quote any four-layer number. Layers A and D are inert until the index exists,
and an ensemble measured without them is a Layer B+C ensemble, not the one the article reports.

---

## 1. Environment

Python **3.11 – 3.13**; the results in the article were produced under Python 3.12. The pinned
`scikit-learn` requires ≥ 3.11.

| File | Use |
|---|---|
| `requirements.txt` | development; **lower bounds only** |
| `배포/requirements-dist.txt` | **use this one to reproduce the article.** Exact pins |

```bash
git clone https://github.com/Kookmin-IPL/prime-ds.git
cd prime-ds
python -m venv .venv
# Windows:  .venv\Scripts\activate       POSIX:  source .venv/bin/activate
pip install -r 배포/requirements-dist.txt
```

Two pins must not be changed, and the file says why:

- `scikit-learn==1.9.0` — the released model pickle records `_sklearn_version = '1.9.0'`. Another
  version either warns and continues (a silent wrong answer) or fails outright. **`s27` compares
  against that pickle, so a different version is the second thing to suspect if the comparison
  fails.**
- `rdkit==2026.03.6` — the fingerprint caches were written under this version, and tautomer
  canonicalisation feeds the InChIKey that `s27` joins on.

### 1.1 Additional packages

| Package | Needed by |
|---|---|
| `scipy` | `s11` (`scipy.stats.binomtest` — the exact binomial test, Wilson intervals, bootstrap MCC intervals), `s18` |
| `matplotlib` | `s23`, `s24` |
| `cairosvg` | `s25` |
| `PyTDC` | **optional** — only when `s27` fetches the source dataset itself. Pass `--input <file>` instead if you already have it |

`scipy`, `matplotlib` and `cairosvg` are listed in `requirements.txt`. **`배포/requirements-dist.txt`
pins `scipy` only** — it is the distribution list for the application, and the figure scripts are
not part of the distribution. If you install from the pinned list, add the other two before §3.10:

```bash
pip install matplotlib cairosvg
```

`PyTDC` is in neither list: it is named in a comment only, so that the pinned environment carries no
network dependency. Pass `s27 --input <file>` instead and you never need it.

### 1.2 ⚠ Do not commit the structures you rebuild

The Ames structures and labels are **not committed to this repository**, because the upstream
compilation states no licence (`NOTICE` §2). That is a statement about this git repository, not a
claim that the structures are secret: the 1,288 validation structures and their observed Ames
labels are published as **Table S3 of Additional file 1** to the article, and `data/README.md`
records the split itself. What must stay out of version control is the **training** set, which is
published nowhere, and any file that carries it. `.gitignore` guards the places this repository's
own scripts write them, but if you add paths of your own, keep them out too. The files to watch,
all produced by the steps below:

- the restored splits (`ames_train.csv`, `ames_validation.csv`) wherever you put them
- `data/pipeline_validation_results.csv` and `…_<tag>.csv` — their columns include `smiles` and
  `actual_ames` for all 1,288 validation compounds
- `data/validation_recheck_log.txt`, `data/ames_validation.csv.before_recheck`,
  `data/ames_setup_report.txt`
- `cache/m7_empirical.db`, once §3.3 has rebuilt it — it embeds the training structures and
  labels. `.gitignore:50` excludes `cache/` wholesale, so this one is already covered
- whatever directory the TDC loader downloads into

Before any commit:

```bash
git status --short
git check-ignore -v <the files above>
```

Keeping the reproduction working directory **outside the clone** avoids the question entirely: set
`PRIME_PAPER_DIR` to a folder elsewhere on disk (§2.3).

---

## 2. Files the repository does not contain

### 2.1 Released artifacts — optional, but they save time

These are archived on Zenodo under **doi:10.5281/zenodo.23492615**. That is the concept DOI: it
always resolves to the most recent version of the deposit, so it stays correct as the deposit is
revised. The current version is **1.1.0**, deposited alongside the article. It holds two archives:
`prime-ds-source-v1.1.0.zip`, a snapshot of this code, and `prime-ds-artifacts-v1.1.zip`, the three
files below. Version 1.0.0 carried the code only, so check which version the DOI resolves to before
concluding that a file is missing.

| Path to restore it to | What it is | If you do not have it |
|---|---|---|
| `models/ames_ecfp_rf.pkl` | Layer C random forest | `s27` rebuilds an equivalent model (§3.2). **Without the released pickle, `s27` cannot verify the rebuild**, so download it if you can |
| `cache/ad_train_fps.pkl` | ECFP4 fingerprints of the 5,309 training structures | `p73` rebuilds it from the restored training set on first use |
| `models/tox21_ecfp_rf_sklearn.pkl` | Tox21 SR-p53 baseline, used **only** for the endpoint-ablation arm | `s6` builds it (§3.4) |

Unpack so that `models/` and `cache/` sit beside `p00_flask_app.py`. The application starts without
them and warns; the affected layer is simply inert.

**`cache/m7_empirical.db` is deliberately not among them.** The Layer A record index embeds the
5,308 training structures and their Ames labels — that is how many of the manifest's 5,309 training
compounds appear in it, counted on `inchikey` — so depositing it would publish the training set
that `NOTICE` §2 and `README.md` state is published nowhere. Rebuild it instead — §3.3 — which
takes one command more and gives you a *better* index than the released one (§2.2).

**Note on the validation cohort.** The 1,288-compound validation set was built with the twelve
compounds already present in the record index removed, so that Layer A could not answer from a
record instead of a prediction; `data/README.md` states that none of the cohort is answerable from
Layer A. **Restoring the split therefore does not need the index**, which is why `s27` runs before
§3.3. The benchmark tables are a different matter: Layer D draws its analogue pool from the index
(`p51_prime_backend_core.py:392-399`, reached from `p69_read_across_arbitration.py:180-187`), so
the four-layer rows of Tables 2, 4 and 5 do need it.

`cache/substruct_primary.pkl` is also absent. It backs the Search module's substructure index and is
built from the PubChem record cache (`data/CID*.csv`, also not published). **No assessment layer
reads it, and no table or figure depends on it.** You do not need it.

### 2.2 `data/m7_empirical_seed.csv` — the record index is rebuilt from this

`p60_m7_empirical_db.py` builds `cache/m7_empirical.db` from `data/m7_empirical_seed.csv`, and
`p61_build_m7_empirical_db.py` is the one-line entry point. The CSV is in the repository: 50
curated records — 29 from the Hansen benchmark, 12 from Tox21 and 9 from ISSCAN — and no
TDC-derived structures.

**These 50 rows are correct as published.** They are not the damaged input that
`s3_fix_layer_a_carcinogens.py` was written to repair: the compound names that contain commas are
properly quoted and `p60:138-139` reads the file with `csv.DictReader`, so nothing is split across
columns, and all eight of the structures in `s3`'s `CORRECTIONS` table already hold their corrected
values here. (`s3`'s own docstring says ten; the table has eight.) **Do not run `s3` on an index built from this seed** — see §3.3, which explains what it
would overwrite.

Running `p61` on its own gives you these 50 records and nothing else; `s2` then adds the training
split (§3.3).

### 2.3 The working directory

**Fourteen files** resolve paths under a working folder named `논문자료` ("paper materials") which
`.gitignore` excludes. Set `PRIME_PAPER_DIR` to point it anywhere you like — **a folder outside the
clone is the safest choice** (§1.2):

```bash
# Windows:  set PRIME_PAPER_DIR=C:\prime-ds-work
export PRIME_PAPER_DIR=/path/to/prime-ds-work
```

Every script honours this variable except `s20`, which has no command-line override for its
answer-key path; see the note on `s20` below. The steps that follow carry a ⚠ where this matters.

Create this layout; the steps say what goes where:

```
$PRIME_PAPER_DIR/
  01_데이터셋/        ames_train.csv · ames_validation.csv          ← s27 writes these
  02_검증결과/        pipeline_validation_results.csv · report_ames.txt · report_tox21.txt
                     rule_inventory.csv · external_tools/
  03_사례연구/        the four case-study CSVs
  05_원고/                                                          ← s23 and s26 write here
```

#### ⚠ `s20_verify_open_items.py` needs special care

**`s20` is the only script that ignores `PRIME_PAPER_DIR`.** It checks open items against the answer key and the
external-tool exports, and when it cannot find them it **skips those checks and still reports
success**. You get a clean-looking half result with no error. Run it with the variable **unset**, so
that every path points inside the clone and the inputs are where it expects:

```bash
# Windows:  set PRIME_PAPER_DIR=
unset PRIME_PAPER_DIR
python s20_verify_open_items.py
```

Then read its report and confirm that each of its four checks actually ran.

### 2.4 Do not re-run `s1_setup_layer_c_ames.py` — run `s27` instead

`s1` is the script that originally drew the scaffold split and trained Layer C. `README.md` and
`data/README.md` both say **do not re-run it**: it draws a fresh split and retrains, "which
detaches every number in the article from the code that produced it."

> **Re-training is not a reproduction path. Restoring is.**

The split algorithm itself is deterministic (§4.1), so the warning is not about randomness. It is
about the split's *inputs*: `s1` excludes from the validation set any compound already present in
the record index, so the split depends on the state of `cache/m7_empirical.db` on the day it was
drawn.

`data/ames_split_manifest.csv` sidesteps that entirely, because it records the **final** assignment
— after standardisation, de-duplication, the scaffold split, the removal of 27 fingerprint
duplicates and the removal of the 12 record-index compounds. Nothing has to be re-derived.
`s27_restore_split_from_manifest.py` joins that manifest to the source dataset, retrains under the
recorded settings, and **asserts that its predictions match the released model on every validation
compound it can fingerprint** — all 1,288, less any for which RDKit fails to produce a fingerprint,
a case `s27:1089-1094` reports rather than hides (§3.2).

**What that proves, and what it does not.** A pass demonstrates that the published artifacts alone
reproduce the **split and the Layer C model** — that is, Layer C's standalone performance and the
Layer C columns of the comparison tables. It is not a demonstration that the whole article is
reproducible: the record index, the commercial predictions and the case studies are separate
questions, each covered in its own section here.

---

## 3. Run order

Each step gives ⓐ the command, ⓑ its inputs, ⓒ what it writes and where, ⓓ the table or figure it
feeds. Runtime and size are discussed once, in §7.

**🌐** needs network · **🔒** needs a commercial licence · **⚠** see §2.3.

### 3.1 Step 1 — check the environment

```bash
python -c "import p63_deepchem_predictor as d; print(d.active_model_label()); print(d.active_endpoint())"
```

If you downloaded the released model (§2.1), the label must name the Ames model; if it names Tox21,
check that `PRIME_LAYER_C_MODEL` is unset. For the resolved path and the `scikit-learn` version
recorded in the pickle:

```bash
python -c "import json, p63_deepchem_predictor as d; print(json.dumps(d.model_status(), default=str, indent=2))"
```

### 3.2 Step 2 — restore the split and the Layer C model 🌐

```bash
python s27_restore_split_from_manifest.py
#   or, if you already have the source dataset:
python s27_restore_split_from_manifest.py --input <file>
```

ⓐ as above · ⓑ `data/ames_split_manifest.csv` (in the repository, 6,597 rows, 335 KB) and the TDC
AMES dataset (`doi:10.7910/DVN/21LKWG`, Harvard Dataverse) 🌐, plus `models/ames_ecfp_rf.pkl` for
the verification step if you have it.

ⓒ `$PRIME_PAPER_DIR/01_데이터셋/ames_train.csv` (5,309 rows) and `ames_validation.csv` (1,288 rows),
a run log `ames_restore_report.txt` beside them, and the rebuilt model as
**`models/ames_ecfp_rf_restored.pkl`** — a separate filename, so the released pickle is never
overwritten. It also writes `data/ames_train.csv` and `data/ames_validation.csv` (`s27:902-903`),
which is what `s2` and `s4` read, and `data/frozen/ames_validation_v1.csv` with its `.sha256`
(`s27:978-995`), which is what the hash check in §4.4 compares against. **All of those carry
structures and labels — see §1.2 before any commit.**

ⓓ the dataset description in the Methods section, and the verification that underpins every Layer C
figure.

It stops rather than guess. The exit codes are worth knowing if you script this:

| Code | Meaning |
|---:|---|
| 0 | the rebuild matched the released model on all 1,288 validation compounds |
| 1 | a prerequisite or input problem: a missing package, a missing manifest, or manifest counts that disagree with the documented 6,597 / 5,309 / 1,288 |
| 2 | the join failed — a manifest compound could not be recovered from the source, or a label disagreed |
| 3 | **the comparison failed** — the rebuilt model and the released model disagree |
| 4 | the restore succeeded but the comparison did not run — the released pickle was absent, or you passed `--no-verify`. `s27:232` keeps this separate from 0 on purpose |

So a script can treat 0 as "verified" and 4 as "restored but unverified" without reading the report.

If the comparison fails, suspect in this order: **① the training row order** (re-run with
`--row-order manifest`), ② the `scikit-learn` version, ③ the `rdkit` version — though a version
mismatch in RDKit usually fails earlier, at the join.

#### Where the restored files go next

Later steps read from different places, and **you do not need to copy anything into `data/`**:

| Step | How it gets the restored data |
|---|---|
| `s11`, `s12`, `p73` | read `$PRIME_PAPER_DIR/01_데이터셋/` directly — `s27` already wrote there |
| `s5` | **takes the path as an argument** (§3.4) |
| `s2`, `s4` | read `data/`, which `s27` has already written (`s27:902-903`). No override is needed |

`data/frozen/ames_validation_v1.csv` and its `.sha256` are **not published**, but `s27` writes them
(`s27:978-995`), so they exist once step 2 has run. `s2` and `s4` prefer the frozen copy when
present and fall back to the working copy; `s5:54` prefers the working copy. The chain runs either
way.

Once `$PRIME_PAPER_DIR/01_데이터셋/ames_train.csv` exists, `p73_applicability_domain.py` rebuilds
`cache/ad_train_fps.pkl` by itself on first use and caches it. ⚠

### 3.3 Step 3 — Layer A record index

**This step is required for any four-layer number.** Layers A and D both read the index, so until
it exists you can reproduce Layer B and Layer C but not the ensemble. It is two commands:

```bash
python p61_build_m7_empirical_db.py        # 3a — the 50 curated records from data/m7_empirical_seed.csv
python s2_build_layer_a_from_ames.py       # 3b — add the training split that s27 restored
```

#### ⛔ Do not run `s3_fix_layer_a_carcinogens.py`

`s3` was a one-time repair of an **earlier** seed, and the repository publishes the repaired state.
Its match keys are the *old, wrong* structures. Only one of them still matches anything in the
published seed — and that one match is a correct record it would destroy:

| `s3` list | entries | matched in the published seed | effect |
|---|---:|---:|---|
| `CORRECTIONS` (`s3:41-59`) | 8 | **1** | `CORRECTIONS[2]` (`s3:47-48`) keys on `c1ccc(N=Nc2ccccc2)cc1`, which is the **correct Azobenzene** structure in seed row 14. `s3` renames that record `4-Aminobiphenyl` and replaces its structure, destroying Azobenzene and duplicating a record already correct in row 13. The other 7 match nothing |
| `NAME_FIXES` | 5 | 4 | The four that match are keyed on SMILES and set names the seed already carries, so they change nothing. The fifth keys on a structure the seed does not hold — it names `1,2,4-Trinitrobenzene` where the seed has `1,3,5-Trinitrobenzene` |
| `DELETE_SMILES` | 2 | 0 | `N=Nc1ccc(N)cc1` and `N=Nc1ccccc1` are absent; nothing is deleted |

Run it and you get **one silent corruption, four no-op renames, and ten "target not found"
warnings**. There is nothing in the published seed for it to repair.

**This is also why the released index is not the one to prefer.** It was built before the seed was
repaired, so it carries the damage: `4-Aminobiphenyl` appears **twice** and `Azobenzene` is
**absent**, and the duplicate's `source` reads `Legacy curated`. An index rebuilt from the published
seed has 50 distinct compounds, Azobenzene among them, and nine ISSCAN records rather than eight
plus one unattributed. Neither compound appears anywhere in the article or its additional files, and
no validation compound is answerable from Layer A by construction (§6) — but a rebuilt index differs
from the released one by that single record in the Layer D analogue pool, and that is the one
difference to keep in mind when a borderline read-across call does not match.

- **3b** ⓑ `data/ames_train.csv`, which `s27` wrote in step 2 (`s27:902-903`) · ⓒ rewrites the
  index, backs up to `cache/m7_empirical.db.backup`. It refuses to run if the training and
  validation sets overlap on InChIKey, which is the circularity guard. **Keep the result out of
  version control** (§1.2): it embeds the training structures and labels.

`s4_recheck_validation_set.py` re-checks the validation set against the modified index and fills an
`excluded_reason` column rather than deleting rows, so the exclusion count and reason stay visible.
It reads and writes `data/`.

### 3.4 Step 4 — pipeline validation

```bash
python s5_run_pipeline_validation.py "$PRIME_PAPER_DIR/01_데이터셋/ames_validation.csv"
```

`s5` takes the validation file as a positional argument, so point it at what `s27` produced.

ⓑ that file, `models/ames_ecfp_rf.pkl` (or the restored pickle, renamed), `cache/m7_empirical.db` ·
ⓒ **`data/pipeline_validation_results.csv`** and `data/pipeline_validation_report.txt` — the output
path is fixed. **That CSV contains `smiles` and `actual_ames`; see §1.2 before committing anything**
· ⓓ the per-compound calls behind **Tables 2, 3, 4, 5** and **Figure 3**, and the ensemble /
Layer B / Layer C comparison reproduced in `README.md`.

The report header records the SHA-256 and row count of the validation file it read, and the path,
mtime and size of the model file it loaded. Keep it — §4.4 uses it.

For the endpoint-ablation arm of **Table 3**, run a second pass against the Tox21 model:

```bash
# Windows:  set PRIME_LAYER_C_MODEL=tox21
PRIME_LAYER_C_MODEL=tox21 python s5_run_pipeline_validation.py --tag tox21 "$PRIME_PAPER_DIR/01_데이터셋/ames_validation.csv"
```

If you do not have `models/tox21_ecfp_rf_sklearn.pkl`, build it:

```bash
python s6_retrain_layer_c_model.py          # 🌐
```

**`s6` does not retrain the Ames model** despite its name — it trains the Tox21 SR-p53 baseline. It
downloads `tox21.csv.gz` from `deepchemdata.s3-us-west-1.amazonaws.com` into `models/` on first run
🌐, trains on the whole set for the deployed pickle, and separately holds out a stratified 20% to
report honest baseline metrics. It sets `PRIME_LAYER_C_MODEL=tox21` **for the whole process**, so
start a fresh shell afterwards.

Then copy into `$PRIME_PAPER_DIR/02_검증결과/`: `pipeline_validation_results.csv`, and the two
reports as `report_ames.txt` and `report_tox21.txt`. Step 5 reads them there.

### 3.5 Step 5 — statistics and applicability domain ⚠

```bash
python s11_stats_ad_analysis.py
```

ⓑ, all under `$PRIME_PAPER_DIR`: `01_데이터셋/ames_train.csv`, `01_데이터셋/ames_validation.csv`
(both from `s27`), `02_검증결과/pipeline_validation_results.csv`, `report_ames.txt`,
`report_tox21.txt`, and three case-study outputs from step 8 —
`03_사례연구/excipient_case_study_results.csv`, `binary_compatibility_pairs.csv`,
`case_study_report.txt`. **Step 8 writes to `data/`; copy those three across first.**

ⓒ `02_검증결과/statistics_and_ad_report.txt`, `statistics_and_ad.json`,
`ad_tanimoto_validation.csv`. It writes only these three and overwrites nothing else.

ⓓ **Table 5**, the inputs to **Figures 3 and 4**, and the confusion matrices, Wilson intervals,
McNemar tests with Holm correction, ROC-AUC, PR-AUC and threshold sweep reported in the Results.

### 3.6 Step 6 — engine-change audit (optional; authors only) ⚠

```bash
PRIME_LAYER_C_MODEL=ames python s12_replay_validation_fixed_engine.py
```

ⓑ a **baseline `pipeline_validation_results.csv` from the 2026-08-21 engine** — **not published, so
a third party cannot run this step** — and `data/m7_empirical_seed.csv`, which is in the repository ·
ⓒ `replay_fixed_engine_report.txt`, `.csv`, `.json` · ⓓ the before/after engine comparison. **No
numbered table depends on it.**

It asserts that the newly computed `layer_c_prob` matches the baseline for every row, which proves
the model was held fixed and the differences came only from the engine.

### 3.7 Step 7 — rule inventory ⚠

```bash
python s19_rule_inventory.py
```

ⓑ the engine modules themselves — it reads source and parses every SMIRKS it finds with RDKit ·
ⓒ `rule_inventory.txt`, `rule_inventory.csv` · ⓓ the rule counts in the Methods section, and
**Table S2** via `s26`.

Fully reproducible — it depends on nothing but the code. `s19:46-48` writes into
`$PRIME_PAPER_DIR/02_검증결과/`, which is exactly where `s26:26` looks, so nothing needs copying.

### 3.8 Step 8 — case studies

All four are self-contained: the structures are hard-coded. They do need Layers A and C, and
`d_max`.

```bash
python s7_run_case_study.py                  # → Table 7
python s8_run_excipient_case_study.py        # → whole-formulation screening, Results
python s9_run_binary_compatibility_study.py  # → Table 8
python s21_run_ds_process_case_study.py      # → Table 6
```

ⓒ into `data/`: `case_study_results.csv` / `_report.txt`,
`excipient_case_study_results.csv` / `_report.txt`, `binary_compatibility_report.txt` /
`binary_compatibility_pairs.csv` / `binary_vs_matrix_comparison.csv`,
`ds_process_case_study_results.csv` / `_report.txt`. These contain structures the platform
generated, not dataset structures.

`s9` defaults to `--basis collapsed` (positional isomers folded on both sides); `--basis raw` gives
unfolded counts. **Table 8 is the collapsed basis** — its caption says so, and the basis used is
recorded in the report and the CSV.

Copy all four result CSVs into `$PRIME_PAPER_DIR/03_사례연구/`, then:

```bash
python s22_generation_benefit.py             # honours PRIME_PAPER_DIR
```

ⓑ the four case-study CSVs only · ⓒ `generation_benefit_report.txt`,
`generation_benefit_table.csv` · ⓓ **Tables 9 and 10**. The `d_max` column of Table 9 comes from
`p73`.

### 3.9 Step 9 — endpoint-ablation paired tests ⚠

```bash
python s18_ablation_paired_tests.py
```

ⓑ `data/pipeline_validation_results.csv` and `data/pipeline_validation_results_tox21.csv`, both
from step 4 · ⓒ `ablation_paired_tests_report.txt`, `.json` · ⓓ the paired tests in **Table 3**.
Same bootstrap settings as `s11` (2,000 resamples, seed 20260903). It also asserts that Layer B is
identical across the two arms, which it must be, since the rule layer does not depend on the Layer
C model.

### 3.10 Step 10 — figures and schemes

```bash
python s23_make_figures.py      # honours PRIME_PAPER_DIR (s23:34)
python s24_make_schemes.py
python s25_make_diagrams.py
```

| Script | Inputs | Writes (600 dpi PNG) | Paper |
|---|---|---|---|
| `s23` | `02_검증결과/ad_tanimoto_validation.csv`, `statistics_and_ad.json` (step 5) | `$PRIME_PAPER_DIR/05_원고/figures/Figure2_layerC_discrimination.png`, `Figure3_applicability_domain.png` | **Figures 3 and 4** |
| `s24` | the SMIRKS strings held in `p41_degradation_smirks_rules` and `p30_reaction_engine` | `figures/Scheme2_hydrolysis.png`, `Scheme3_nitrosation.png`, `Scheme4_oxidation.png` (beside the script) | **Schemes 2–4** |
| `s25` | the branch order in `p66_ich_m7` | `figures/Figure1_architecture.png`, `Scheme1_ich_m7_decision_tree.png` (beside the script) | **Figure 1, Scheme 1** |

**The filenames are off by one against the article.** `s23` writes `Figure2_*` and `Figure3_*`;
these became **Figures 3 and 4** after the interface screenshot took the Figure 2 slot.
`README.md` says the same. Figure 2 itself is a screenshot of the running application and is not
produced by a script.

`s24` and `s25` are fully reproducible — they execute the strings the engine actually holds and
trace the live branch order, so they cannot drift from the code.

### 3.11 Step 11 — supplementary workbook

```bash
python s26_build_supplementary.py            # honours PRIME_PAPER_DIR (s26:25)
```

ⓑ the Table S1 source note — published with the repository as `data/table_s1_alert_exceptions.md`
and read from there (`s26:42`) — plus `02_검증결과/rule_inventory.csv` (step 7),
`pipeline_validation_results.csv`, `ad_tanimoto_validation.csv`, and the four case-study CSVs ·
ⓒ **`$PRIME_PAPER_DIR/05_원고/PRIME-DS_Supplementary_Tables.xlsx`** · ⓓ **Tables S1–S4**.

### 3.12 Step 12 — commercial-tool comparison 🔒 ⚠

```bash
python s13_export_for_external_tools.py
#   → run Derek Nexus 6.6.0 and Sarah Nexus 5.1.0 under your own licence
python s14_score_external_tools.py --derek <derek.tsv> --sarah <sarah.tsv>
```

**Toxtree needs no licence**, so this is the one comparator arm a third party can finish. `s14`
takes it on the same footing (`s14:327-329`); add `--toxtree-col` if the alert column is not
detected automatically (`s14:256`):

```bash
python s14_score_external_tools.py --toxtree <toxtree.tsv>
```

`s14:344-345` requires at least one of the three, so the Toxtree arm runs on its own.

⚠ `s13` takes `--source` for its input but writes its output to a fixed folder, and `s14` reads from
a fixed folder too (§2.3). ⓓ **Tables 2 and 4.** See §8.

`s15`, `s16`, `s17` and `s20` are diagnostics downstream of `s14`; see §2.3 for `s20`. They are
not the source of any numbered table in the article.

---

## 4. Determinism

### 4.1 The split is not seeded — it is deterministic

`s1_setup_layer_c_ames.py` defines `SPLIT_SEED = 42`, but that constant is used **only** by
`--split random`, which is not the published split. The published split is `--split scaffold`, the
default, and its function `scaffold_split()` is documented and written as deterministic and
seed-independent: scaffold groups are sorted by `(-len(group), first_index)` and filled greedily. No
random number is drawn anywhere in it.

So `SPLIT_SEED = 42` is **not** the provenance of the released split. Do not cite it as such. What
makes `s1` non-reproducible is the state of the record index at the time — which is why `s27`
restores from the manifest instead (§2.4).

### 4.2 Seeds that do govern published numbers

| Constant | Value | Where | Governs |
|---|---|---|---|
| `RF_SEED` | `0` | `s1:70`, passed as `RandomForestClassifier(n_estimators=100, random_state=0)` at `s1:587`; `s27` uses the same | the Layer C model |
| `SEED` | `20260903` | `s11:112` | the 2,000-resample bootstrap MCC and difference intervals in Table 5 and the Results; `s18` reuses it |
| `BOOTSTRAP_N` | `2000` | `s11:111` | as above |
| `SEED` | `20260904` | `s12:77` | the engine-change audit bootstrap |
| `HOLDOUT_SEED` | `42` | `s6:57`, with `random_state=0` on the classifier at `s6:117` | the Tox21 baseline holdout |
| `SPLIT_SEED` | `42` | `s1:68` | **only** `--split random`, which the article does not use |

**The training row order matters as much as the seed.** A random forest built on the same rows in a
different order is a different forest, because the bootstrap draw maps the random stream onto row
indices. `s27` reproduces the source dataset's row order by default and offers `--row-order
manifest` to isolate this if the verification fails.

### 4.3 Parameters that must match

| | Value | Where it is defined |
|---|---|---|
| Fingerprint radius and size | Morgan radius 2, 2048 bits | `p63:147-148` (`FP_RADIUS`, `FP_BITS`) |
| Chirality | `useChirality=False` | **stated in `s1:14` and `s1:495`; the code does not pass the argument and relies on the RDKit `GetMorganGenerator` default.** If you reimplement the featurisation, pass it explicitly |
| Applicability-domain threshold | `d_max < 0.30` → out of domain | `s11:AD_THRESHOLD` and `p73:AD_THRESHOLD` — the two must be changed together or not at all |
| Layer C inference threshold | 0.70 | `p65` |
| Layer C escalation threshold | 0.85 | `p65` |
| Positive classes | ICH M7 Class 1, 2, 3 | `s5`, `s12` |
| Training / validation size | 5,309 / 1,288 (588 positive, 700 negative) | `data/README.md`, `README.md` |

### 4.4 Confirming you got the same numbers

1. **Let `s27` do it.** Exit code 0 with a verification line in the report means the restored model
   predicts identically to the released one across all 1,288 validation compounds. That is the
   strongest check available, and it needs nothing but the public manifest, the source dataset and
   the released pickle.
2. **Check against the published aggregate.** `README.md` states, for the 1,288-compound
   scaffold-separated set: Layer B alone 74.5 / 69.0 / 71.5 / MCC 0.433; Layer C alone
   71.1 / 81.0 / 76.5 / 0.524; four-layer ensemble 80.8 / 67.0 / 73.3 / 0.478
   (sensitivity / specificity / concordance / MCC). These twelve numbers come straight out of
   step 4.
3. **`s5`'s report header pins the model** — it records `PRIME_LAYER_C_MODEL`, and the path, mtime
   and size of the pickle actually loaded.
4. **Run step 4 twice.** With the seeds above fixed and the model loaded from a pickle, two runs in
   the same environment must produce byte-identical `pipeline_validation_results.csv`.
5. **Validation-set hash.** `s4` and `s5` recompute the SHA-256 of the frozen validation file and
   record it. `data/frozen/ames_validation_v1.sha256` is not published, so compare your own two
   runs with each other instead, or use check 1.
6. **If a number is close but not equal**, suspect the environment before the code: an unpinned
   `scikit-learn` loading the pickle, or an `rdkit` other than 2026.03.6 regenerating fingerprints.
   Both fail quietly rather than loudly.

Ensemble specificity is **below** rule-layer specificity. That is not an error: upgrade-only
consensus passes every rule-layer false positive through unchanged. It is a property of the ICH M7
combination rule.

---

## 5. Steps that need the network 🌐

| Step | Host | What is sent |
|---|---|---|
| §2.1 download the released artifacts (optional) | Zenodo | nothing |
| §3.2 `s27` | Harvard Dataverse via the TDC loader | nothing |
| §3.4 `s6` | `deepchemdata.s3-us-west-1.amazonaws.com` (`tox21.csv.gz`, `p63:75`) | nothing |

Nothing in the reproduction chain sends a structure anywhere. The assessment itself is entirely
local.

The **application** has three further network touchpoints, none of which any step above uses: the
PubChem REST cross-match (`p25`) sends the queried structure or name to NCBI; the Ketcher drawing
canvas is an iframe from a third-party public deployment, so structures drawn there pass through a
host the authors do not control; and the degradation-tree view loads Cytoscape.js from cdnjs. See
"What leaves the machine" in `README.md`. For regulated work, self-host Ketcher and vendor the
Cytoscape bundle.

---

## 6. Expected totals

| | |
|---|---|
| Source compilation | 7,278 records |
| After standardisation, de-duplication on `inchikey14`, removal of conflicting-label scaffolds | 6,636 |
| 80:20 Murcko scaffold split | 5,309 train / 1,327 evaluation |
| less 27 whose ECFP4 was identical to a training compound | 1,300 |
| less 12 already in the Layer A record index | **1,288** |
| Manifest rows | 6,597 |
| Layer A index | 5,324 records, of which 5,274 are the TDC training split |

All from `data/README.md` and `README.md`; `NOTICE` carries the provenance, not the totals.
**`s27` does not check all of them.** It stops on the
manifest counts (6,597 / 5,309 / 1,288) and on any compound it cannot recover; the 7,278 and 6,636
figures it only **warns** about (`s27:791-792`, `s27:812-814`), and the 1,327 / 27 / 12 / 5,324 /
5,274 figures it does not examine at all. Check those against `data/README.md` yourself.

The 50 curated records are counted differently in the seed and in the released index, and both
total 50. The seed holds 29 Hansen, 12 Tox21 and 9 ISSCAN — 50 distinct compounds. The released
index holds 29 Hansen, 12 Tox21, 8 ISSCAN and one record whose source reads `Legacy curated`,
because `s3` overwrote Azobenzene there (§3.3); its `4-Aminobiphenyl` is duplicated and its
Azobenzene is missing. **An index you rebuild from the seed matches the seed, not the released
index.** `NOTICE` and `README.md` quote the seed.

---

## 7. Runtime and size

Runtime depends on hardware. Two steps dominate: `s27` (§3.2) standardises the whole source
compilation with RDKit tautomer canonicalisation before fingerprinting and training, and `s11`
(§3.5) performs a 5,309 × 1,288 Tanimoto comparison followed by 2,000 bootstrap resamples.
Everything else scales with the number of compounds parsed. The released artifacts and all script
outputs together are small enough to sit in a working directory without special provision.


---

## 8. The commercial comparison cannot be reproduced without a licence 🔒

**Tables 2 and 4 contain columns that only a Lhasa Limited licensee can regenerate.** Derek Nexus
6.6.0 and Sarah Nexus 5.1.0 are commercial software. Their per-compound predictions were generated
under licence and are **not** redistributed here; `NOTICE` §3 and `.gitignore` both record this. The
article reports them in aggregate only, and per-compound outputs are available from the
corresponding author on reasonable request.

**Table 8 is not affected** — it is the 1:1 binary compatibility study produced by `s9`, which is
self-contained (§3.8).

What *is* public is the comparison's fairness machinery, and it is worth stating plainly, because it
is the part a reviewer would otherwise have to take on trust:

- `s13_export_for_external_tools.py` standardises the validation set once with RDKit and exports it
  as an SD file, so every tool sees the identical structures. That is the premise Tables 2 and 4
  rest on.
- It writes **four** files (`s13:114-116,207-208`), and the blinding is in how they are split:
  `ames_validation_blinded.sdf` and `ames_validation_blinded.smi` carry only `PRIME_ID` and the
  structure and are what go into the commercial tools; `ames_validation_key.csv` holds the answers
  and is used only after the predictions are in; `ames_validation_export_manifest.txt` records the
  run. The person running the predictions
  cannot see the ground truth.
- `s14_score_external_tools.py` implements the scoring convention verbatim: Derek positive at
  EQUIVOCAL or above; Sarah reported **twice**, once with equivocal calls folded into negative and
  once with them excluded and coverage stated; combined positive if either is. Identical metric
  definitions to `s11` (Cooper et al. 1979, Wilson intervals).

A licensee can reproduce those columns end to end. A non-licensee can audit the export, the blinding
and the scoring code, and must take the commercial predictions themselves from the article's
aggregate tables.

Toxtree 3.1.0 (GPL-2.0) was also run as a benchmark. The distribution is not redistributed here
(`.gitignore`: `toxtree_sources/`), but it is freely obtainable, so that arm is reproducible.
Per-compound Toxtree predictions may be released on request; they were omitted for size.

---

## 9. Known gaps

Four things in this document cannot be settled from the repository alone.

| | What | Why |
|---|---|---|
| 1 | Runtime and size figures (§7) | Hardware-dependent; the two dominant steps are named instead |
| 2 | `s20` ignores `PRIME_PAPER_DIR` (§2.3) | Its answer-key path has no command-line override. Run it with the variable unset |
| 3 | That the artifacts in Zenodo version 1.1.0 are bit-for-bit the ones used for the article (§2.1) | Their SHA-256 sums are recorded in `README-artifacts.txt` inside the deposit, so you can check a download against them; nothing here re-derives the artifacts themselves |
| 4 | Whether a rebuilt record index reproduces the released one exactly (§3.3) | The released index predates the seed repair, so it differs by one record. The article's numbers were produced with the released index; a rebuild is the better index but has not been re-run end to end against every reported figure |

Everything else in this document has been checked against the code and the committed files. Where a
claim rests on a specific line, the line is cited so you can check it without running anything.
