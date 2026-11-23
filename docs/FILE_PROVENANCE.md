# Source and integrity notes

The supplied scientific code was taken from the `database-imprint-analysis_v30_6_PRESENTATION_FREEZE` archive. The primary analysis is still the v30.5 pipeline; its model/data operations are unchanged. We shortened selected explanatory docstrings and removed obsolete comments without changing the executable Python abstract syntax tree (after excluding docstrings).

The PDF figure files, CSV/Parquet/pickle source data, and Excel workbooks under `results/` were copied **byte-for-byte** from the supplied `Database_Provenance_Analysis_Submission_Package_Final` archive. The final supplied Supplementary Figure S4 replaces a superseded panel, and the same editorial package is the source of all publication figures here.

Input archive SHA-256 identifiers:

- Scientific code archive: `50aceed84e314f628a3d00a8fb9681b4265a1e6009d08c5deb672963e4dccd90`
- Frozen results/archive: `fae04f66a9099cd3810c7e3e54d2dfcc3675656a48945ca535ead090eab74e80`
- Original private full-run manifest: `12d003503b006557684bf4bd9e3656ad8ae088c5d5d6fd445cd01ad377db3d0e`

The original run manifest listed 3,318 files in the full computation. The public copy preserves the list of relative files and scientific run configuration but replaces local absolute paths with placeholders, and replaces non-finite JSON numbers with `null`. The environment table similarly masks the original interpreter installation path. The original manifest SHA-256 is separately recorded.

Some source tables, particularly the AFLOW provenance and schema reports, contain historical local Windows paths as *data fields*. These fields are retained byte-for-byte to preserve scientific source files. They do not identify a portable input path or download resource. No third-party raw database files or intermediate checkpoints were included in the two ZIP inputs.

See `FILE_MANIFEST.csv` for the current files and their public-release SHA-256 digests. This manifest lists all files except itself and is checked by `scripts/check_release.py`.
