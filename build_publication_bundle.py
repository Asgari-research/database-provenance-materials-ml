#!/usr/bin/env python3
"""Build a gated, curated reproducibility bundle from the presentation-frozen result tree."""
from __future__ import annotations
import argparse, csv, hashlib, io, zipfile
from pathlib import Path

INCLUDE_DIRS=("figures_main","figures_si","tables_main","tables_si","source_data","logs","methods","metrics/publication","reusable_data/publication")
INCLUDE_FILES=("README_RESULTS.txt","run_manifest.json","PRESENTATION_FREEZE_REPORT.md","NUMERICAL_FREEZE_AUDIT.csv")
REQUIRED_SOURCE=tuple(f"source_data/publication/Figure_{i}_SourceData.xlsx" for i in range(1,6))
REQUIRED_RESULTS=(
    "tables_main/Table_1_study_architecture_and_headline_results.csv",
    "tables_si/Table_S88F_target_only_local_stability_QA.csv",
    "tables_si/Table_S88G_target_only_comparator_design_QA.csv",
    "tables_si/Table_S88H_destination_label_budget_ExtraTrees_matched_summary.csv",
    "tables_si/Table_S90_final_completion_audit.csv",
    "tables_si/Table_S91_main_figure_content_QA.csv",
    "tables_si/Table_S78_main_figure_source_data_workbook_QA.csv",
    "NUMERICAL_FREEZE_AUDIT.csv",
)
CODE_FILES=("database_imprint_pipeline.py","finalize_publication_outputs.py","README.md","requirements.txt","environment.yml","VERSION")
DOC_FILES=("docs/MANUSCRIPT_FRAMING.md","docs/FIGURE_STYLE.md","docs/STATISTICAL_UNITS.md","docs/HUMAN_IDENTITY_AUDIT.md","docs/DATA_CODE_AVAILABILITY.md","docs/ANALYSIS_GUARDRAILS.md")

def sha256(p:Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def truth(v)->bool:return str(v).strip().lower() in {"true","1","yes"}

def validate(root:Path)->None:
    missing=[r for r in (*REQUIRED_SOURCE,*REQUIRED_RESULTS) if not (root/r).is_file()]
    if missing: raise SystemExit("Final bundle aborted; required files are missing:\n  "+"\n  ".join(missing))
    checks=[("tables_si/Table_S88F_target_only_local_stability_QA.csv","stability_pass"),("tables_si/Table_S90_final_completion_audit.csv","complete"),("tables_si/Table_S91_main_figure_content_QA.csv","content_pass"),("tables_si/Table_S78_main_figure_source_data_workbook_QA.csv","exists"),("NUMERICAL_FREEZE_AUDIT.csv","numeric_columns_unchanged")]
    failures=[]
    for rel,col in checks:
        with (root/rel).open(newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
        bad=[i+2 for i,r in enumerate(rows) if not truth(r.get(col,""))]
        if not rows: failures.append(f"{rel}: no rows")
        elif bad: failures.append(f"{rel}: {col}=False on row(s) {bad}")
    if failures: raise SystemExit("Final bundle aborted; QA is not fully green:\n  "+"\n  ".join(failures))

def collect(root:Path)->list[Path]:
    out=set()
    for rel in INCLUDE_DIRS:
        d=root/rel
        if d.is_dir(): out.update(p for p in d.rglob("*") if p.is_file())
    for rel in INCLUDE_FILES:
        p=root/rel
        if p.is_file(): out.add(p)
    return sorted(out)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--results-root",required=True);ap.add_argument("--code-root",default=".");ap.add_argument("--output-zip",default="");a=ap.parse_args()
    root=Path(a.results_root).expanduser().resolve();code=Path(a.code_root).expanduser().resolve()
    if not root.is_dir():raise SystemExit(f"Results root not found: {root}")
    validate(root)
    output=Path(a.output_zip).expanduser().resolve() if a.output_zip else root.parent/f"{root.name}_FINAL_REPRODUCIBILITY_BUNDLE.zip"
    result_files=collect(root); rows=[]
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in result_files:
            rel=p.relative_to(root); arc=Path(root.name)/rel; z.write(p,arc); rows.append((str(arc),p.stat().st_size,sha256(p)))
        for rel in (*CODE_FILES,*DOC_FILES):
            p=code/rel
            if p.is_file(): arc=Path(root.name)/"code"/rel; z.write(p,arc); rows.append((str(arc),p.stat().st_size,sha256(p)))
        buf=io.StringIO();w=csv.writer(buf);w.writerow(("archive_path","size_bytes","sha256"));w.writerows(rows);z.writestr(str(Path(root.name)/"FINAL_BUNDLE_MANIFEST.csv"),buf.getvalue())
        z.writestr(str(Path(root.name)/"FINAL_BUNDLE_README.txt"),"Curated final reproducibility bundle. Scientific computations are frozen; the last pass changes presentation and public-facing wording only. Raw datasets, caches, checkpoints and fitted-model binaries are intentionally excluded.\n")
    print(output);print(f"files: {len(rows)}")
if __name__=="__main__":main()
