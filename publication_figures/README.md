# Publication figures (Figures 1–5 and S1–S8)

Plotting code for the figures exactly as submitted with the article *Database provenance is an experimental variable in materials machine learning*. Figures 2–5 are drawn directly from the frozen source-data workbooks in `results/source_data/publication/`, and no number is typed by hand. Figure 1 is a conceptual schematic. The scripts only redraw frozen values; they do not rerun any model.

`figures/main/` and `figures/si/` hold the submitted PDFs (page margins trimmed for the LaTeX documents). The pipeline's original v30.6 renderings stay unchanged in `results/figures/`.

## Regenerate

Run from the repository root:

```bash
python publication_figures/make_main_figures.py results publication_figures/output        # Figures 1-5
python publication_figures/make_main_figures.py results publication_figures/output 2 4    # selected figures
python publication_figures/si/figs_si.py publication_figures/si/si_source publication_figures/si/output results   # Figures S1-S8
```

The first argument (`results`) is the folder that contains `source_data/publication/` and `source_tables/`. For each figure the scripts write `Figure_N.pdf` (vector, fonts embedded), `Figure_N.svg` (editable) and `Figure_N.png` (600 dpi).

To trim the page margins as in the submitted PDFs:

```bash
python publication_figures/trim_whitespace.py publication_figures/output/Figure_*.pdf
python publication_figures/trim_whitespace.py --sides publication_figures/si/output/Figure_S4.pdf
```

Only the PDF page box changes; the artwork and its 183 mm scale are untouched.

Regenerating from this repository reproduces the text and values of all 13 submitted figures.

## Requirements

- Python ≥ 3.10 with matplotlib ≥ 3.8, numpy, pandas and openpyxl (all in `environment.yml` / `requirements.txt`). `trim_whitespace.py` also needs `pikepdf`, Pillow and pdftoppm (Poppler).
- Optional: a LaTeX installation with `latex` and `dvipng` (packages `helvet`, `sansmath`, `amsmath`). Text is then typeset in Helvetica, following the Nature figure specification.
- Without LaTeX the scripts fall back automatically to matplotlib's own text rendering with a Helvetica-compatible font (force it with `FIG_NO_TEX=1`). The content is identical; the typography differs slightly.
- `FIG_FONT=cm` switches to Computer Modern.

## Design rules (`figstyle.py`)

- Canvas fixed at 183 mm (Nature double column), so every figure prints at the same type size.
- Nature artwork specification, checked automatically by `save()` on every render: sans-serif text between 5 and 7 pt, panel letters 8 pt bold; no coloured text; line weights between 0.25 and 1 pt; nothing outside the canvas, at least 3 mm between panels, no legend covering data.
- Colour-blind-safe palette used across all figures: blue `#3B6FB6` (prediction/reference), teal `#2A9D8F` (validated/adapted), magenta `#A95C8D` (information scope), amber `#D39A2C` (caution/failure), grey `#AAB4C0` (neutral).
- Adaptation strategies keep one identity in every panel through both colour and line style, so they stay readable in greyscale: source only (grey dotted), output calibration (magenta dashed), target-augmented retraining (blue solid), target-only local model (teal dash-dot).
- Uncertainty is shown as 95% confidence intervals wherever the source data provide them.

## Files

| File | Contents |
|---|---|
| `figstyle.py` | rcParams, palette, text helpers, specification checks, save |
| `fig1.py` | Figure 1 schematic (drawn in mm coordinates) |
| `figs2_5.py` | Figures 2–5 from the source-data workbooks |
| `make_main_figures.py` | Command-line runner for Figures 1–5 |
| `si/figs_si.py` | Figures S1–S8 |
| `si/si_source/` | One CSV per supplementary panel with exactly the plotted values |
| `si/prep_si.py` | Rebuilds `si/si_source/` from the frozen tables and the full v30.6 output bundle (optional) |
| `si/extract.py` | Reads plotted values back from vector PDFs (used for S1 and S2) |
| `trim_whitespace.py` | Trims blank PDF margins |
| `figures/` | The submitted figure PDFs |

## Sources of the supplementary panels

| Figure | Source |
|---|---|
| S1 | Values read back from the vector graphics of the frozen v30.6 Figure S1 (the per-file profile table is not in the frozen package) |
| S2 | Values read back from the frozen v30.6 Figure S2 (the pairwise MOF table is not in the frozen package) |
| S3 | `results/source_tables/Table_S59_Cp_harmonization_rescue_v26.csv` |
| S4 | `results/source_data/publication/Figure_S4_QMOF_scope_summary.csv` |
| S5 | `Figure_3_SourceData.xlsx`, sheet `external_transfer` |
| S6 | `results/source_tables/Table_S53_matbench_representation_robustness.csv` |
| S7 | `results/source_tables/Table_S63_*.csv` and the v30.6 bundle `metrics/publication/risk_calibration_v27.csv` |
| S8 | The v30.6 bundle `metrics/publication/all_deployment_rows_v27.csv` (non-MOF rows) and `policy_audit_v27.csv` |

The S1/S2 read-back was checked against frozen tables wherever both exist (S3, S5, S7 and S8 agree to the third decimal).
