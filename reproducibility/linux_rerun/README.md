# Independent Linux rerun of the v30.5 analysis

This folder holds the scripts used to rerun the full database-provenance analysis from its raw inputs on a
separate Linux machine, and the comparison of that rerun with the frozen results in `results/`. Nothing outside
this folder is changed: the pipeline, `results/` and `FILE_MANIFEST.csv` are untouched.

## What the orchestrator does

`scripts/dbprov_repro.sh` runs eight stages in order. Each stage checks its own outcome and the script stops with
`STOPPED: <reason>` if a check fails; running it again resumes, skipping finished stages, and the pipeline
resumes from its checkpoints.

| Stage | What it does | Checked before moving on |
|---|---|---|
| 1 Pre-flight | Python 3.11 environment with the recorded package versions | Repository matches `FILE_MANIFEST.csv`; smoke test; pymatgen and jarvis-tools absent; RAM + swap and free space |
| 2 MOF inputs | Links the MOF source tree (`data_raw`) into the data root | No macOS `._` files |
| 3 External inputs | Downloads JARVIS-DFT, JARVIS CFID, MP 2020, OQMD, AFLOW-2 and Matbench into the layout the pipeline expects | Matbench SHA-256 against the published hashes; OQMD size against the original run |
| 4 Preflight | Writes the 30-case identity-audit input; resolves every input exactly as the pipeline will | All inputs found; path-based database/modality labels identical to those under the original data root; MOF files match the historical file list |
| 5 Run | `database_imprint_pipeline.py` with the recorded settings | Exit code 0 and the completion message |
| 6 Presentation pass | `finalize_publication_outputs.py` on the rerun | Its own QA gates (a refusal is recorded, not fatal) |
| 7 Compare | Rerun vs `results/` | Report written |
| 8 Package | Report archive with home paths replaced by `~` | — |

## Files

| File | Purpose |
|---|---|
| `scripts/dbprov_repro.sh` | The orchestrator. Folder locations are the variables at the top |
| `scripts/fetch_external.py` | Downloads and lays out the external inputs; resumable |
| `scripts/preflight.py` | Resolves every input as the pipeline will, without fitting models |
| `scripts/compare_rerun.py` | Compares every frozen table and source-data sheet cell by cell (numbers within relative 1e-9 = IDENTICAL, 1e-4 = CLOSE; folder prefixes and row order ignored), re-applies the 17 headline checks of `scripts/check_release.py`, renders the main figures side by side |
| `scripts/verify_repo.py` | `FILE_MANIFEST.csv` check that accepts CRLF or LF line endings |
| `scripts/SHA256SUMS.txt` | Hashes of the scripts as run |
| `rerun_v30_5_<date>/` | Results of a rerun: report, summary, differing cells, figure renders, environment, stage timings |

Stage 0 of the orchestrator writes the four helper scripts from copies embedded in it; the copies here are the
same files, kept separately for reading.

## Requirements

- Linux with Python 3.11, git and curl.
- About 30 GB for the external inputs and 40 GB for the run outputs; RAM + swap of at least 28 GB.
- The MOF source tree used by the original analysis (`data_raw` with `arc_mof`, `core_mof_2024`, `core_mof_2025`,
  `csd_mof_collection`, `mofsimplify`, `mosaec_db`, `qmof`). It is third-party data and is not redistributed here.
- Network access to figshare and ml.materialsproject.org.

## Running it

1. Edit the folder variables at the top of `scripts/dbprov_repro.sh` (`REPO`, `DATA`, `OUT_BASE`, `CRMOF_RAW`, `S1`).
2. Run it inside tmux, as the full run takes about a day on four cores:
   `tmux new -s dbprov "bash dbprov_repro.sh 2>&1 | tee -a dbprov_repro.log"`

Keep the data root at a neutral path. The pipeline assigns database and modality labels from words in each file's
full path (`valid`, `process`, `charge`, `2024`, …); stage 4 checks that the chosen folders don't change them.

## Assumptions and known differences from the original run

- External input versions are those identified from the frozen tables: JARVIS-DFT 3D 2025-09-24, JARVIS CFID 3D
  2021-08-18, JARVIS MP 2020, CFID OQMD 460k, CFID AFLOW-2 and Matbench v0.1 (`mp_e_form`, `mp_gap`). Matbench is
  verified against the published SHA-256. JARVIS files have no published hash, so their SHA-256 is recorded in the
  run's `external_inputs_manifest.csv`.
- The 30-case identity-audit input (`Table_S60_crosswalk_human_audit_FINAL.csv`) is not in the repository. It is
  rebuilt from the reviewer columns of `results/source_tables/Table_S79_crosswalk_final_human_audit.csv`.
- The AFLOW-2 `metadata/` files are rebuilt from Table S80B (provenance text only).
- pymatgen and jarvis-tools are deliberately absent, as in the original environment; either would change formula
  and element handling.
- Settings: seed 42, `--comprehensive-level publication`, `--save-mode thorough`, `--ram-mode light`, `--n-jobs 2`.
- The original run was on Windows; its lightgbm and openpyxl versions were not recorded.
- `scripts/check_release.py` reports a length mismatch on any git checkout. `FILE_MANIFEST.csv` records hashes of
  files with Windows (CRLF) line endings, while `.gitattributes` makes git store 32 CSV/MD/TXT files with LF. The
  contents are the same: `verify_repo.py` matches all manifest files once line endings are allowed to differ. Since release 1.1.0, `check_release.py` itself compares text files with line endings normalised, so it passes on a git checkout.
