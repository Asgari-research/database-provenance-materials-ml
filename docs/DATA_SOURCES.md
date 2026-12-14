# External datasets and provenance

The full pipeline consumes third-party source data that are **not redistributed** here. The included outputs preserve the values used in the study, not the complete upstream record-level data. Obtain input archives directly from their maintainers, record versions and download checksums, and check access conditions before redistributing derived files.

| Source | Role in the analysis | Starting point |
|---|---|---|
| CoRE MOF 2024 | MOF materials, descriptors and adsorption/heat-capacity transfer | https://zenodo.org/records/14510695 |
| CoRE MOF 2025 | Additional database-provenance contrasts | https://zenodo.org/records/15621349 |
| QMOF | Feature-scope and same-functional-family ablation | https://github.com/Andrew-S-Rosen/QMOF |
| ARC-MOF | MOF representation and database-shift comparisons | Primary ARC-MOF archive; record exact download URL/version before rerun |
| MOSAEC-DB and CSD-derived collections | Source contrasts and MOF records | Official database/data-availability locations; CSD access may have restrictions |
| JARVIS-DFT | Inorganic cross-source regression and descriptors | https://jarvis.nist.gov/ |
| Materials Project and Matbench | Source contrasts and controlled formation-energy/band-gap shifts | https://materialsproject.org/ and https://matbench.materialsproject.org/ |
| OQMD | Pre-frozen formation-energy external validation | https://oqmd.org/ |
| AFLOW-2 CFID archive | Pre-frozen band-gap validation and label-availability sensitivity | https://ndownloader.figshare.com/files/25453265 |

The AFLOW-2 direct source URL comes from the supplied `Table_S80B_AFLOW2_download_provenance.csv`, which also records a 420,135-entry archive, a 24,000-record sample reservoir, 192 harmonized CFID features and 3,485 usable primary band-gap labels. The source table retains historical Windows paths. These paths describe the authors' prior local filesystem and are **not** usable download instructions.

The sources do not all share equivalent target definitions or structure identities. The frozen study explicitly excludes AFLOW formation-energy-like fields from the selected formation-energy transfer task. Material match adjudications are preserved in the 30-case audit and must not be extended by automatic name/formula matching without new evidence.

## Required input layout

The pipeline recursively discovers MOF tables under `--data-root`. Dedicated external loaders look under `<data-root>/paper1_database_imprint/raw/jarvis/` and `<data-root>/paper1_database_imprint/raw/matbench/`. AFLOW-2 is expected in its own `raw/jarvis/aflow2/` subtree, with associated provenance metadata. Use the pipeline's preflight messages to identify further required files.

## Input versions used for the frozen run

The external inputs below were identified from the frozen tables and used by the independent rerun (`reproducibility/linux_rerun/scripts/fetch_external.py` downloads and lays them out). Matbench files are checked against their published SHA-256; the JARVIS archives have no published hash, so the rerun records their SHA-256 in its `external_inputs_manifest.csv`.

| Input | File | Download | Records |
|---|---|---|---|
| JARVIS-DFT 3D, 2025-09-24 | `jdft_3d-9-24-2025.json.zip` | https://ndownloader.figshare.com/files/64391379 | |
| JARVIS CFID 3D, 2021-08-18 | `cfid_3d-8-18-2021.json.zip` | https://ndownloader.figshare.com/files/29205201 | 55,723 |
| Materials Project-derived (JARVIS `mp_3d_2020`) | `all_mp.json.zip` | https://ndownloader.figshare.com/files/26791259 | 126,335 |
| OQMD (JARVIS CFID, 460k) | `CFID_OQMD_460k.json.zip` | https://ndownloader.figshare.com/files/24981170 | 460,046 |
| AFLOW-2 (JARVIS CFID) | `CFID_AFLOW2.json.zip` | https://ndownloader.figshare.com/files/25453265 | 420,135 |
| Matbench v0.1 `mp_e_form` | `matbench_mp_e_form.json.gz` | https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz | |
| Matbench v0.1 `mp_gap` | `matbench_mp_gap.json.gz` | https://ml.materialsproject.org/projects/matbench_mp_gap.json.gz | |

The MOF source tree (`arc_mof`, `core_mof_2024`, `core_mof_2025`, `csd_mof_collection`, `mofsimplify`, `mosaec_db`, `qmof`) is third-party data and is not redistributed; obtain it from the sources in the table above. The rerun checks the discovered MOF files against the historical file list of the original run.

**Remaining limitation:** the original run did not record a download manifest for every third-party input, so the versions above were identified from the frozen tables rather than from download records. The independent rerun with these inputs reproduced all 17 headline checks (see `REPRODUCIBILITY.md`); a bit-for-bit rebuild is not expected across operating systems.
