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

**Important limitation:** the exact original download manifest, raw archives and preparation scripts for every third-party input were not in the uploaded ZIPs. These source links are acquisition starting points, not a guarantee that a freshly downloaded snapshot reproduces the original 2026 run. A bit-for-bit rebuild will require the original dataset versions, processing provenance and intermediate data as a separate research archive.
