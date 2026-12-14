#!/usr/bin/env bash
set -u
set -o pipefail

DBP=~/Documents/Professional/Jobs/UniversityOfCambridge/Supervisors/Asgari/Projects/DatabaseProvenance
REPO="$DBP/Code/database-provenance-materials-ml"
REPO_URL=git@github-desktop:Asgari-research/database-provenance-materials-ml.git
REPO_ZIP=~/Downloads/database-provenance-materials-ml-main.zip
RUNS=~/dbprov_runs
OUT_BASE=/mnt/dbprov/dbprov_runs
DATA=~/dbprov_data/data_raw
FETCH="$OUT_BASE/dbprov_fetch"
CRMOF_RAW=~/crmof_data/data_raw
CRMOF_REPO=~/Documents/Professional/Jobs/UniversityOfCambridge/Supervisors/Asgari/Projects/MOFML/Code/claim-ready-mof
S1="$CRMOF_REPO/reproduce/figures/data/si/SI_Table_S1_complete_file_level_profile.csv"
RUN_NAME=rerun_v30_5
N_JOBS=2
PY=python3.11

VENV=~/dbprov_venv
TOOLS="$RUNS/tools"
STATE="$RUNS/state"
PROJ_ROOT="$OUT_BASE/Paper2_DT_AAA"
OUT="$PROJ_ROOT/Results/$RUN_NAME"
LOGS="$RUNS/logs/$RUN_NAME"
REPORT="$RUNS/report_$RUN_NAME"
STATUS="$RUNS/repro.status"
REQS="numpy==2.4.6 pandas==3.0.3 matplotlib==3.11.0 scikit-learn==1.9.0 scipy==1.17.1 pyarrow==24.0.0 ijson==3.5.1 requests==2.34.2 openpyxl joblib networkx lightgbm pymupdf"
PIPE_ARGS=(--data-root "$DATA" --output-root "$OUT" --save-mode thorough --ram-mode light --comprehensive-level publication --random-seed 42 --n-jobs "$N_JOBS" --export-pdf)

stamp() { echo "[$(date '+%F %T')] $*"; }
stage() { stamp "STAGE $*"; echo "$(date '+%F %T') running: $*" > "$STATUS"; }
ok() { stamp "  ok: $*"; }
warn() { stamp "  WARNING: $*"; echo "$(date '+%F %T') $*" >> "$LOGS/warnings.txt"; }
fail() { stamp "STOPPED: $*"; echo "$(date '+%F %T') STOPPED: $*" > "$STATUS"; exit 1; }
free_gb() { mkdir -p "$1"; df --output=avail -BG "$1" | tail -1 | tr -dc 0-9; }
done_mark() { touch "$STATE/$1.done"; }
is_done() { [ -f "$STATE/$1.done" ]; }

mkdir -p "$RUNS" "$TOOLS" "$STATE" "$LOGS" "$DBP/Code"
stamp "database-provenance reproduction; run folder $OUT"

stage "0/8 write helper tools"
cat > "$TOOLS/fetch_external.py" <<'FETCH_PY_EOF'
#!/usr/bin/env python3
"""Download, verify and lay out the external (non-MOF) inputs of the database-provenance study.

The original run found these under ``<data-root>/paper1_database_imprint/raw/``.
Exact versions are those named in the frozen results (external_schema_audit,
oqmd_diagnostic_trace_v28, Table_S80B, matbench loader audits).

Downloads go to ``--fetch`` (outside the data root); only extracted JSON files
are placed under the data root. Re-running is safe: finished datasets are
skipped and interrupted downloads resume.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

FIG = "https://ndownloader.figshare.com/files/"
DATASETS = [
    {"key": "matbench_mp_gap", "url": "https://ml.materialsproject.org/projects/matbench_mp_gap.json.gz",
     "file": "matbench_mp_gap.json.gz", "dir": "raw/matbench/matbench_mp_gap", "json": "matbench_mp_gap.json",
     "sha256": "58b65746bd88329986ed66031a2ac1369c7c522f7bc9f9081528e07097c2c057", "note": "Matbench v0.1, 106,113 entries"},
    {"key": "matbench_mp_e_form", "url": "https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz",
     "file": "matbench_mp_e_form.json.gz", "dir": "raw/matbench/matbench_mp_e_form", "json": "matbench_mp_e_form.json",
     "sha256": "dedcb1d4ba2e3e50dbdd45ba5bc647a00e9c2bcf8f8bf556dc8e92caa39eb21f", "note": "Matbench v0.1, 132,752 entries"},
    {"key": "cfid_3d", "url": FIG + "29205201", "file": "cfid_3d-8-18-2021.json.zip", "dir": "raw/jarvis/cfid_3d",
     "json": "cfid_3d-8-18-2021.json", "note": "JARVIS cfid_3d 2021-08-18, 55,723 records"},
    {"key": "mp_3d_2020", "url": FIG + "26791259", "file": "all_mp.json.zip", "dir": "raw/jarvis/mp_3d_2020",
     "json": "all_mp.json", "note": "JARVIS mp_3d_2020, 126,335 records"},
    {"key": "dft_3d", "url": FIG + "64391379", "file": "jdft_3d-9-24-2025.json.zip", "dir": "raw/jarvis/dft_3d",
     "json": "jdft_3d-9-24-2025.json", "note": "JARVIS-DFT 3D 2025-09-24"},
    {"key": "aflow2", "url": FIG + "25453265", "file": "CFID_AFLOW2.json.zip", "dir": "raw/jarvis/aflow2",
     "json": "CFID_AFLOW2.json", "note": "AFLOW-2 CFID, 420,135 records"},
    {"key": "oqmd_3d", "url": FIG + "24981170", "file": "CFID_OQMD_460k.json.zip", "dir": "raw/jarvis/oqmd_3d",
     "json": "CFID_OQMD_460k.json", "extracted_mib": 9178.439, "note": "OQMD CFID 460k (JARVIS), 460,046 records"},
]


def log(msg: str) -> None:
    print(msg, flush=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def free_bytes(path: Path) -> int:
    return shutil.disk_usage(path).free


def download(url: str, dest: Path) -> None:
    if dest.exists():
        log(f"    already downloaded: {dest.name}")
        return
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, 6):
        r = subprocess.run(["curl", "-L", "--fail", "--silent", "--show-error", "--retry", "8", "--retry-delay", "20",
                            "--connect-timeout", "60", "-C", "-", "-o", str(part), url])
        if r.returncode == 0:
            part.replace(dest)
            log(f"    downloaded {dest.name} ({dest.stat().st_size / 2**30:.2f} GiB)")
            return
        if r.returncode == 33:  # range not satisfiable: restart cleanly
            part.unlink(missing_ok=True)
        log(f"    curl exit {r.returncode}; attempt {attempt}/5")
    raise RuntimeError(f"download failed: {url}")


def extract_zip(archive: Path, want: str, out_dir: Path) -> Path:
    with zipfile.ZipFile(archive) as z:
        members = [m for m in z.infolist() if not m.is_dir() and m.filename.lower().endswith(".json")
                   and "__macosx" not in m.filename.lower()]
        if not members:
            raise RuntimeError(f"no JSON inside {archive.name}")
        m = max(members, key=lambda i: i.file_size)
        need = m.file_size + 2 * 2**30
        if free_bytes(out_dir) < need:
            raise RuntimeError(f"need {need / 2**30:.1f} GiB free to extract {m.filename}")
        target = out_dir / Path(m.filename).name
        tmp = target.with_name(target.name + ".tmp")
        log(f"    extracting {m.filename} ({m.file_size / 2**30:.2f} GiB)")
        with z.open(m) as src, tmp.open("wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 22)
        if tmp.stat().st_size != m.file_size:
            raise RuntimeError(f"extracted size mismatch for {m.filename}")
        tmp.replace(target)
        if target.name != want:
            log(f"    note: archive member is {target.name}, original run used {want}")
        return target


def gunzip(archive: Path, target: Path) -> Path:
    tmp = target.with_name(target.name + ".tmp")
    with gzip.open(archive, "rb") as src, tmp.open("wb") as dst:
        shutil.copyfileobj(src, dst, 1 << 22)
    tmp.replace(target)
    return target


def write_aflow_metadata(base: Path, repo: Path, url: str) -> None:
    meta = base / "metadata"
    meta.mkdir(parents=True, exist_ok=True)
    (meta / "download_manifest.json").write_text(json.dumps({"source_url": url}, indent=2), encoding="utf-8")
    s80b = repo / "results" / "source_tables" / "Table_S80B_AFLOW2_download_provenance.csv"
    schema = json.loads(pd.read_csv(s80b)["schema_summary_json"].iloc[0])
    (meta / "schema_summary.json").write_text(json.dumps(schema, indent=2, sort_keys=True), encoding="utf-8")
    log("    wrote aflow2/metadata (source URL; schema summary recovered from Table S80B)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", required=True, help="the pipeline's --data-root (the data_raw folder)")
    ap.add_argument("--fetch", required=True, help="download folder, outside the data root")
    ap.add_argument("--repo", required=True, help="repository root (for Table S80B)")
    ap.add_argument("--keep-archives", action="store_true")
    a = ap.parse_args()
    data, fetch, repo = (Path(p).expanduser().resolve() for p in (a.data_root, a.fetch, a.repo))
    if fetch == data or data in fetch.parents:
        sys.exit("--fetch must not be inside --data-root")
    ext = data / "paper1_database_imprint"
    dl = fetch / "downloads"
    dl.mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    for d in DATASETS:
        base = ext / d["dir"]
        out = base / "extracted"
        out.mkdir(parents=True, exist_ok=True)
        done = base / ".fetch_complete"
        log(f"\n[{d['key']}] {d['note']}")
        if done.exists():
            row = json.loads(done.read_text())
            log(f"    already complete: {row['extracted_file']} ({int(row['extracted_bytes']) / 2**30:.2f} GiB)")
            rows.append(row)
            continue
        arch = dl / d["file"]
        download(d["url"], arch)
        arch_sha = sha256(arch)
        if d.get("sha256") and arch_sha != d["sha256"]:
            arch.unlink()
            raise RuntimeError(f"{d['file']}: SHA-256 {arch_sha} does not match the published {d['sha256']}")
        target = gunzip(arch, out / d["json"]) if d["file"].endswith(".gz") else extract_zip(arch, d["json"], out)
        size = target.stat().st_size
        status = "OK"
        if "extracted_mib" in d:
            mib = size / 2**20
            if abs(mib - d["extracted_mib"]) > 0.001:
                status = f"SIZE_DIFFERS ({mib:.3f} MiB vs original {d['extracted_mib']} MiB)"
                problems.append(f"{d['key']}: {status}")
            else:
                log(f"    size matches the original run ({mib:.3f} MiB)")
        if d["key"] == "aflow2":
            write_aflow_metadata(base, repo, d["url"])
        row = {"dataset": d["key"], "url": d["url"], "download_file": d["file"], "download_bytes": arch.stat().st_size,
               "download_sha256": arch_sha, "published_sha256": d.get("sha256", ""),
               "extracted_file": str(target.relative_to(data)), "extracted_bytes": size, "status": status}
        done.write_text(json.dumps(row))
        rows.append(row)
        if not a.keep_archives and not d["file"].endswith(".gz"):
            arch.unlink()
            log("    archive deleted (checksum kept in the manifest)")
    man = fetch / "external_inputs_manifest.csv"
    with man.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    log(f"\nManifest: {man}")
    for p in problems:
        log(f"WARNING: {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
FETCH_PY_EOF
cat > "$TOOLS/preflight.py" <<'PREFLIGHT_PY_EOF'
#!/usr/bin/env python3
"""Dry preflight for the database-provenance rerun: no models are fitted.

1. Imports the pipeline and resolves every external input exactly as the
   pipeline will (JARVIS, OQMD, AFLOW-2, Matbench, the 30-case audit file).
2. Checks that the install folders cannot change the pipeline's path-text
   rules: every table-like file must get the same database and modality labels
   with its real path as with the original Windows data root.
3. Optionally checks the MOF files against the claim-ready SI Table S1 list.
Exit status 1 if anything is wrong.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from pathlib import Path

ORIGINAL_ROOT = "E:\\projects\\our_group\\ai\\project_data\\data_raw"
TABLE_EXT = {".csv", ".tsv", ".txt", ".xlsx", ".xls", ".json", ".jsonl", ".parquet", ".pq"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--output-root", required=True)
    ap.add_argument("--s1", default="", help="claim-ready SI_Table_S1_complete_file_level_profile.csv")
    a = ap.parse_args()
    repo, data, out = (Path(p).expanduser().resolve() for p in (a.repo, a.data_root, a.output_root))
    spec = importlib.util.spec_from_file_location("dbi", repo / "database_imprint_pipeline.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["dbi"] = mod
    spec.loader.exec_module(mod)
    cfg = mod.Config(data_root=data, output_root=out, save_mode="thorough", ram_mode="light",
                     comprehensive_level="publication", n_jobs=2)
    bad = []

    print("External inputs as the pipeline resolves them")
    files = mod._v23_external_files(cfg)
    print(f"  external root: {files.get('root')}")
    for k in ["dft_3d", "cfid_3d", "mp_3d_2020"]:
        p = files.get(k)
        print(f"  {k:<20} {p}")
        if p is None:
            bad.append(f"{k} not found")
    for task in ["matbench_mp_e_form", "matbench_mp_gap"]:
        p = mod._v24_matbench_data_file(cfg, task)
        print(f"  {task:<20} {p}")
        if p is None:
            bad.append(f"{task} not found")
    oq = mod._v26_optional_oqmd_file(cfg)
    print(f"  {'oqmd_3d':<20} {oq}")
    if oq is None:
        bad.append("oqmd_3d not found")
    af = mod._v29_aflow_paths(cfg)
    print(f"  {'aflow2':<20} {af.get('json')}  (manifest: {bool(af.get('manifest'))}, schema: {bool(af.get('schema'))})")
    if af.get("json") is None:
        bad.append("aflow2 not found")
    print(f"  project root:        {mod._v29_project_root(cfg)}")
    cw = [p for p in mod._v29_crosswalk_candidates(cfg) if p.is_file()]
    print(f"  30-case audit file:  {cw[0] if cw else 'NOT FOUND'}")
    if not cw:
        bad.append("30-case audit file not found")
    inv = [p for p in mod.inventory_candidates(cfg)]
    print(f"  inventory file:      {inv[0] if inv else 'none (as expected; see runbook)'}")
    try:
        import ijson
        print(f"  ijson backend:       {ijson.backend}")
        if "c" not in str(ijson.backend):
            print("  WARNING: pure-Python ijson backend; streaming the large JSON files will be slow")
    except Exception as exc:
        bad.append(f"ijson not importable: {exc}")
    for name in ["pymatgen", "jarvis"]:
        if importlib.util.find_spec(name) is not None:
            bad.append(f"{name} is installed; the original run did not have it and it changes formula/element handling")

    print("\nPath-text rules (database and modality labels must not depend on the install folder)")
    n, diff = 0, []
    for dirpath, dirnames, filenames in os.walk(data):
        rel_dir = Path(dirpath).relative_to(data)
        if rel_dir.parts[:1] == ("paper1_database_imprint",):
            dirnames[:] = []
            continue
        for f in filenames:
            p = Path(dirpath) / f
            if p.suffix.lower() not in TABLE_EXT:
                continue
            n += 1
            rel = str(p.relative_to(data)).replace("/", "\\")
            orig = ORIGINAL_ROOT + "\\" + rel
            for fn in ("infer_db", "infer_modality"):
                got, want = getattr(mod, fn)(p), getattr(mod, fn)(orig)
                if got != want:
                    diff.append(f"{fn}: {rel}: {got} here vs {want} originally")
    print(f"  {n} table-like files checked; {len(diff)} label differences")
    for d in diff[:20]:
        print("   ", d)
    if diff:
        bad.append("install folder changes path-based labels; move the data/run folders (see runbook)")

    if a.s1 and Path(a.s1).is_file():
        import pandas as pd
        print("\nMOF inputs against the claim-ready historical list (SI Table S1)")
        s1 = pd.read_csv(a.s1, low_memory=False)
        rel = s1["relative_path"].astype(str).str.replace("\\", "/", regex=False)
        keep = rel.str.startswith("data_raw/")
        ok, miss = 0, []
        for r, size in zip(rel[keep], s1.loc[keep, "size_bytes"]):
            p = data / r[len("data_raw/"):]
            if p.is_file() and p.stat().st_size == int(float(size)):
                ok += 1
            else:
                miss.append(r)
        print(f"  {ok} of {int(keep.sum())} files under data_raw present with the historical size")
        for m in miss[:20]:
            print("    missing or different:", m)
        listed = {r[len('data_raw/'):] for r in rel[keep]}
        extra = []
        for dirpath, dirnames, filenames in os.walk(data):
            if Path(dirpath).relative_to(data).parts[:1] == ("paper1_database_imprint",):
                dirnames[:] = []
                continue
            for f in filenames:
                r = str((Path(dirpath) / f).relative_to(data))
                if Path(f).suffix.lower() in TABLE_EXT and r not in listed:
                    extra.append(r)
        print(f"  {len(extra)} table-like files not in the list")
        for e in extra[:20]:
            print("    extra:", e)
        if miss or extra:
            bad.append("MOF input tree differs from the claim-ready historical list")
        if any(Path(e).name.startswith("._") for e in extra):
            bad.append("macOS '._' files present in the data root")

    print()
    if bad:
        print("PREFLIGHT: FAIL")
        for b in bad:
            print("  -", b)
        return 1
    print("PREFLIGHT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
PREFLIGHT_PY_EOF
cat > "$TOOLS/compare_rerun.py" <<'COMPARE_PY_EOF'
#!/usr/bin/env python3
"""Compare a fresh database-provenance rerun with the frozen results in the repository.

For every frozen CSV table and source-data workbook sheet, the matching rerun
file is compared cell by cell: numbers within tolerance, text after removing
machine-specific folder prefixes. Also re-applies the repository's headline
checks (scripts/check_release.py) to the rerun, and renders the main figures
side by side. Writes REPRODUCIBILITY_REPORT.md, summary.csv and diffs/.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RTOL_IDENTICAL = 1e-9
RTOL_CLOSE = 1e-4
EXPECTED = {
    "oqmd_diagnostic_trace_v28": "Run-history log: one row per event, timestamps and cache reuse differ between runs by design.",
    "Table_S80B_AFLOW2_download_provenance": "Provenance text (local paths).",
    "Figure_S4_QMOF_scope_summary": "Made for the later SI Figure S4 refinement, not by the pipeline.",
}
MAIN_FIGS = {1: "Figure_1_database_imprint_framework", 2: "Figure_2_mof_failure_rescue_boundary",
             3: "Figure_3_external_and_ood_generalization", 4: "Figure_4_predeployment_failure_prediction",
             5: "Figure_5_decision_stability_atlas"}
PATHLIKE = re.compile(r"^[A-Za-z]:\\|^/|\\\\|/home/|/Users/")


def norm_text(v):
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return ""
    s = str(v).strip()
    if PATHLIKE.search(s):
        s = s.replace("\\", "/")
        if "data_raw/" in s:
            s = "<DATA>/" + s.split("data_raw/", 1)[1]
        elif "/" in s:
            s = "<PATH>/" + s.rstrip("/").rsplit("/", 1)[-1]
    return s


def frame_compare(a: pd.DataFrame, b: pd.DataFrame, ignore_cols=()):
    """Return (status, detail, diff_rows) for frozen frame a vs rerun frame b."""
    detail = []
    ca, cb = list(a.columns), list(b.columns)
    if ca != cb:
        miss, extra = [c for c in ca if c not in cb], [c for c in cb if c not in ca]
        if miss:
            detail.append(f"columns only in frozen: {miss[:8]}")
        if extra:
            detail.append(f"columns only in rerun: {extra[:8]}")
        common = [c for c in ca if c in cb]
    else:
        common = ca
    if len(a) != len(b):
        return "DIFFERENT", "; ".join(detail + [f"rows {len(a)} frozen vs {len(b)} rerun"]), []
    cols = [c for c in common if c not in ignore_cols]
    diffs, worst = [], 0.0
    n_cells_bad = 0
    for c in cols:
        x, y = a[c], b[c]
        is_bool = x.dtype == bool or y.dtype == bool
        xn = pd.to_numeric(x, errors="coerce").astype(float) if not is_bool else x
        yn = pd.to_numeric(y, errors="coerce").astype(float) if not is_bool else y
        numeric = (not is_bool) and x.notna().sum() > 0 and xn.notna().sum() >= max(1, int(0.9 * x.notna().sum()))
        if numeric:
            nan_mismatch = xn.isna() != yn.isna()
            both = xn.notna() & yn.notna()
            scale = np.maximum(np.abs(xn[both]), np.abs(yn[both])).clip(lower=1e-12)
            rel = (np.abs(xn[both] - yn[both]) / scale).fillna(0)
            worst = max(worst, float(rel.max()) if len(rel) else 0.0)
            bad_idx = list(nan_mismatch[nan_mismatch].index) + list(rel[rel > RTOL_IDENTICAL].index)
        else:
            xs, ys = x.map(norm_text), y.map(norm_text)
            bad_idx = list(xs[xs != ys].index)
        n_cells_bad += len(bad_idx)
        for i in bad_idx[:5]:
            diffs.append({"row": i, "column": c, "frozen": a.at[i, c], "rerun": b.at[i, c]})
    if n_cells_bad == 0 and not detail:
        return "IDENTICAL", "", []
    text_bad = any(not isinstance(d["frozen"], (int, float, np.number)) for d in diffs)
    if worst <= RTOL_CLOSE and not text_bad and not detail and n_cells_bad:
        return "CLOSE", f"max relative difference {worst:.2e} in {n_cells_bad} cells", diffs
    detail.append(f"{n_cells_bad} cells differ; max relative numeric difference {worst:.2e}")
    return "DIFFERENT", "; ".join(detail), diffs


def compare_with_sort(a, b, ignore_cols=()):
    st, det, diffs = frame_compare(a.reset_index(drop=True), b.reset_index(drop=True), ignore_cols)
    if st == "DIFFERENT" and len(a) == len(b) and list(a.columns) == list(b.columns):
        keys = list(a.columns)
        try:
            sa = a.astype(str).sort_values(keys).index
            sb = b.astype(str).sort_values(keys).index
            st2, det2, d2 = frame_compare(a.loc[sa].reset_index(drop=True), b.loc[sb].reset_index(drop=True), ignore_cols)
            if st2 in ("IDENTICAL", "CLOSE"):
                return st2, (det2 + "; " if det2 else "") + "same rows in a different order", d2
        except Exception:
            pass
    return st, det, diffs


def find_rerun(run: Path, frozen_rel: Path):
    name = frozen_rel.name
    if frozen_rel.parts[0] == "source_tables":
        for sub in ("tables_main", "tables_si"):
            p = run / sub / name
            if p.is_file():
                return p
    p = run / frozen_rel
    if p.is_file():
        return p
    hits = [h for h in run.rglob(name) if "presentation_freeze_backup" not in h.parts and "repro_compare" not in h.parts]
    return hits[0] if hits else None


def headline_checks(get):
    """The frozen-claim checks from scripts/check_release.py, applied to any result tree."""
    out = []

    def chk(name, fn):
        try:
            ok = bool(fn())
            out.append((name, "PASS" if ok else "FAIL", ""))
        except Exception as exc:
            out.append((name, "ERROR", str(exc)[:120]))
    cw = lambda: get("Table_S79_crosswalk_final_human_audit")
    chk("identity audit: 30 cases", lambda: len(cw()) == 30)
    chk("identity audit: 2 matched / 26 unmatched / 2 insufficient", lambda: tuple(
        cw().manual_match_status_normalized.value_counts().get(k, 0) for k in ("matched", "unmatched", "insufficient_evidence")) == (2, 26, 2))
    sc = lambda: get("Figure_2d_qmof_scope_final").query("target_canonical == 'bandgap'").groupby("ablation").spearman.mean()
    chk("QMOF full-feature rank > 0.999", lambda: sc()["full_features"] > 0.999)
    chk("QMOF filtered rank in (0.19, 0.23)", lambda: 0.19 < sc()["remove_same_functional_outputs"] < 0.23)
    chk("QMOF geometry-only rank in (0.09, 0.14)", lambda: 0.09 < sc()["geometry_only"] < 0.14)
    cp = lambda: get("Table_S59_Cp_harmonization_rescue_v26")
    chk("Cp: 18 rows, 6 strict pairs", lambda: len(cp()) == 18 and int(cp().transfer_mode.eq("strict_shared_geometry").sum()) == 6)
    chk("Cp transfer rescue 85-88 %", lambda: 85 < 100 * (1 - cp()[cp().transfer_mode.eq("expanded_geometry_harmonized")].transfer_penalty.mean()
                                                         / cp()[cp().transfer_mode.eq("strict_shared_geometry")].transfer_penalty.mean()) < 88)
    oq = lambda: get("Table_S64_OQMD_frozen_external_validation").iloc[0]
    af = lambda: get("Table_S82_AFLOW2_frozen_external_validation").iloc[0]
    chk("OQMD frozen: 4 episodes", lambda: int(oq().n_external_episodes) == 4)
    chk("AFLOW frozen: 4 episodes", lambda: int(af().n_external_episodes) == 4)
    chk("OQMD frozen Spearman = 0.4", lambda: abs(float(oq().spearman) - 0.4) < 1e-9)
    chk("AFLOW frozen Spearman = -0.8", lambda: abs(float(af().spearman) + 0.8) < 1e-9)
    chk("OQMD RMSE > null RMSE", lambda: float(oq().rmse) > float(oq().null_rmse))
    chk("AFLOW RMSE > null RMSE", lambda: float(af().rmse) > float(af().null_rmse))

    def rs():
        r = get("Table_S63_grouped_risk_validation_model_averaged_and_conditional")
        r = r[r.model.eq("full_imprint") & r.outcome_axis.eq("prediction_loss") & r.analysis_type.eq("database_imprint_model_averaged")]
        return r.groupby("validation_scheme").spearman.max()
    chk("task-held-out Spearman in (0.39, 0.40)", lambda: 0.39 < rs()["leave_one_task_family_out"] < 0.40)
    chk("pair-held-out Spearman in (-0.24, -0.20)", lambda: -0.24 < rs()["leave_one_database_pair_out"] < -0.20)
    chk("domain-held-out Spearman in (-0.24, -0.20)", lambda: -0.24 < rs()["leave_one_domain_family_out"] < -0.20)
    chk("adaptation budgets 0-1000 present", lambda: {0, 25, 50, 100, 250, 500, 1000} <= set(
        get("Table_S88H_destination_label_budget_ExtraTrees_matched_summary").budget.astype(int)))
    return out


def render_figures(frozen: Path, run: Path, out: Path):
    try:
        import pymupdf as fitz
    except ImportError:
        return ["pymupdf not installed; figures not rendered"]
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    for i, stem in MAIN_FIGS.items():
        a = frozen / "figures" / "main" / f"Figure_{i}.pdf"
        b = run / "figures_main" / f"{stem}.pdf"
        imgs = []
        for p in (a, b):
            if p.is_file():
                with fitz.open(p) as d:
                    pix = d[0].get_pixmap(dpi=110)
                    imgs.append(pix)
        if len(imgs) == 2:
            for tag, pix in zip(("frozen", "rerun"), imgs):
                pix.save(str(out / f"Figure_{i}_{tag}.png"))
            notes.append(f"Figure {i}: rendered frozen and rerun")
        else:
            notes.append(f"Figure {i}: rerun PDF {'found' if b.is_file() else 'missing'} ({b.name})")
    return notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--run", required=True, help="rerun output root")
    ap.add_argument("--out", default="", help="report folder (default RUN/repro_compare)")
    a = ap.parse_args()
    repo, run = Path(a.repo).expanduser().resolve(), Path(a.run).expanduser().resolve()
    frozen = repo / "results"
    out = Path(a.out).expanduser().resolve() if a.out else run / "repro_compare"
    (out / "diffs").mkdir(parents=True, exist_ok=True)
    rows = []
    for f in sorted(list((frozen / "source_tables").glob("*.csv")) + list((frozen / "source_data" / "publication").glob("*.csv"))):
        rel = f.relative_to(frozen)
        r = find_rerun(run, rel)
        if r is None:
            rows.append({"item": str(rel), "status": "MISSING", "detail": "", "rerun_file": ""})
            continue
        a_df, b_df = pd.read_csv(f, low_memory=False), pd.read_csv(r, low_memory=False)
        ign = ("timestamp",) if f.stem == "oqmd_diagnostic_trace_v28" else ()
        st, det, diffs = compare_with_sort(a_df, b_df, ign)
        if diffs:
            pd.DataFrame(diffs).to_csv(out / "diffs" / f"{f.stem}.csv", index=False)
        rows.append({"item": str(rel), "status": st, "detail": det, "rerun_file": str(r.relative_to(run))})
    for wb in sorted((frozen / "source_data" / "publication").glob("Figure_*_SourceData.xlsx")):
        r = run / "source_data" / "publication" / wb.name
        xa = pd.ExcelFile(wb)
        xb = pd.ExcelFile(r) if r.is_file() else None
        for sh in xa.sheet_names:
            item = f"{wb.name} [{sh}]"
            if xb is None or sh not in xb.sheet_names:
                rows.append({"item": item, "status": "MISSING", "detail": "", "rerun_file": ""})
                continue
            st, det, diffs = compare_with_sort(pd.read_excel(wb, sheet_name=sh), pd.read_excel(r, sheet_name=sh))
            if diffs:
                pd.DataFrame(diffs).to_csv(out / "diffs" / f"{wb.stem}__{sh}.csv", index=False)
            rows.append({"item": item, "status": st, "detail": det, "rerun_file": str(r.relative_to(run))})
        if xb is not None:
            for sh in xb.sheet_names:
                if sh not in xa.sheet_names:
                    rows.append({"item": f"{wb.name} [{sh}]", "status": "EXTRA_IN_RERUN", "detail": "", "rerun_file": str(r.relative_to(run))})
    summ = pd.DataFrame(rows)
    summ["expected_difference"] = summ["item"].map(lambda s: next((v for k, v in EXPECTED.items() if k in s), ""))
    summ.to_csv(out / "summary.csv", index=False)

    def getter(base_is_run):
        def get(stem):
            if base_is_run:
                for sub in ("tables_main", "tables_si", "source_data/publication"):
                    p = run / sub / f"{stem}.csv"
                    if p.is_file():
                        return pd.read_csv(p, low_memory=False)
                raise FileNotFoundError(stem)
            for sub in ("source_tables", "source_data/publication"):
                p = frozen / sub / f"{stem}.csv"
                if p.is_file():
                    return pd.read_csv(p, low_memory=False)
            raise FileNotFoundError(stem)
        return get
    hf, hr = headline_checks(getter(False)), headline_checks(getter(True))
    fig_notes = render_figures(frozen, run, out / "figures")

    counts = summ["status"].value_counts().to_dict()
    md = ["# Database provenance: rerun vs frozen results", "",
          f"Rerun: `{run.name}`", "",
          "Status counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
          f"IDENTICAL: every cell equal (numbers within relative {RTOL_IDENTICAL:g}; folder prefixes ignored). "
          f"CLOSE: numbers within relative {RTOL_CLOSE:g}. DIFFERENT: anything else; first differing cells are in `diffs/`.", "",
          "## Headline checks (scripts/check_release.py)", "", "| Check | Frozen | Rerun |", "|---|---|---|"]
    for (n, s1, e1), (_, s2, e2) in zip(hf, hr):
        md.append(f"| {n} | {s1} | {s2}{(' ' + e2) if e2 else ''} |")
    md += ["", "## Tables and source data", "", "| Item | Status | Detail | Expected difference |", "|---|---|---|---|"]
    order = {"DIFFERENT": 0, "MISSING": 1, "CLOSE": 2, "EXTRA_IN_RERUN": 3, "IDENTICAL": 4}
    for _, r in summ.sort_values("status", key=lambda s: s.map(order)).iterrows():
        md.append(f"| `{r['item']}` | {r['status']} | {r['detail']} | {r['expected_difference']} |")
    md += ["", "## Main figures", ""] + [f"- {n}" for n in fig_notes]
    md += ["", "Side-by-side PNGs are in `figures/` (frozen = repository PDF after the v30.6 presentation pass)."]
    (out / "REPRODUCIBILITY_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:8]))
    print(f"\nHeadline checks on the rerun: {sum(s == 'PASS' for _, s, _ in hr)} of {len(hr)} PASS")
    print(f"Report: {out / 'REPRODUCIBILITY_REPORT.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
COMPARE_PY_EOF
cat > "$TOOLS/verify_repo.py" <<'VERIFY_PY_EOF'
#!/usr/bin/env python3
"""Check the repository against FILE_MANIFEST.csv, tolerating git's CRLF->LF normalisation.

FILE_MANIFEST.csv was written on Windows. .gitattributes marks *.csv/*.md/*.txt
as text, so git stores them with LF endings and their size and SHA-256 no
longer match the manifest, although the content is the same. A file passes if
its bytes, or its bytes with LF turned back into CRLF, match the recorded hash.
"""
import csv
import hashlib
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
exact = crlf = 0
bad = []
for r in csv.DictReader((root / "FILE_MANIFEST.csv").open(encoding="utf-8", newline="")):
    p = root / r["path"]
    if not p.is_file():
        bad.append(f"missing: {r['path']}")
        continue
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest() == r["sha256"]:
        exact += 1
    elif hashlib.sha256(b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest() == r["sha256"]:
        crlf += 1
    else:
        bad.append(f"content differs: {r['path']}")
print(f"{exact + crlf} of {exact + crlf + len(bad)} manifest files match ({exact} byte-identical, {crlf} identical apart from CRLF/LF line endings)")
for b in bad:
    print("  " + b)
print("REPOSITORY CHECK: " + ("PASS" if not bad else "FAIL"))
sys.exit(1 if bad else 0)
VERIFY_PY_EOF
ok "tools written to $TOOLS"

stage "1/8 pre-flight: repository, Python environment, memory and disk"
for c in git curl tar; do command -v "$c" >/dev/null || fail "$c is not installed"; done
if [ -d "$REPO/.git" ]; then
  cd "$REPO" || fail "cannot enter $REPO"
  [ -z "$(git status --porcelain)" ] || fail "uncommitted changes in $REPO; run git status there"
  GIT_SSH_COMMAND="ssh -o BatchMode=yes" git pull -q --ff-only || warn "git pull failed; using the copy already on this PC"
  echo "git $(git remote get-url origin) $(git rev-parse HEAD)" > "$RUNS/repo_version.txt"
elif [ -f "$REPO/database_imprint_pipeline.py" ]; then
  echo "folder without git history (from zip); see repo_version.txt of the first run" >> "$LOGS/warnings.txt"
  [ -f "$RUNS/repo_version.txt" ] || echo "copy at $REPO without git history" > "$RUNS/repo_version.txt"
elif GIT_SSH_COMMAND="ssh -o BatchMode=yes" git clone -q "$REPO_URL" "$REPO" 2>"$LOGS/clone.err"; then
  echo "git $REPO_URL $(git -C "$REPO" rev-parse HEAD)" > "$RUNS/repo_version.txt"
elif [ -f "$REPO_ZIP" ]; then
  warn "clone failed ($(head -1 "$LOGS/clone.err")); using $REPO_ZIP"
  TMPX=$(mktemp -d)
  unzip -q "$REPO_ZIP" -d "$TMPX" || fail "could not unzip $REPO_ZIP"
  SRC=$(dirname "$(find "$TMPX" -name database_imprint_pipeline.py -not -path '*__MACOSX*' | head -1)")
  [ -f "$SRC/database_imprint_pipeline.py" ] || fail "no database_imprint_pipeline.py inside $REPO_ZIP"
  mv "$SRC" "$REPO" && rm -rf "$TMPX"
  echo "zip $(basename "$REPO_ZIP") sha256 $(sha256sum "$REPO_ZIP" | cut -d' ' -f1)" > "$RUNS/repo_version.txt"
else
  fail "could not clone $REPO_URL and $REPO_ZIP does not exist; copy the repository zip to ~/Downloads"
fi
ok "repository: $(cat "$RUNS/repo_version.txt")"
if [ ! -x "$VENV/bin/python" ]; then
  if $PY -c "import venv, ensurepip" 2>/dev/null; then
    $PY -m venv "$VENV" || fail "could not create the virtual environment"
  elif command -v uv >/dev/null; then
    uv venv -q --python 3.11 --seed "$VENV" || fail "uv could not create a Python 3.11 environment"
  else
    fail "Python 3.11 with venv is not available (see the claim-ready Linux runbook, Step 0)"
  fi
fi
source "$VENV/bin/activate" || fail "cannot activate $VENV"
python -c "import sys; assert sys.version_info[:2] == (3, 11)" || fail "the environment is not Python 3.11"
if [ "$(cat "$STATE/reqs.txt" 2>/dev/null)" != "$REQS" ]; then
  python -m pip install -q --upgrade pip > "$LOGS/pip.log" 2>&1
  python -m pip install $REQS >> "$LOGS/pip.log" 2>&1 || fail "package install failed; see $LOGS/pip.log"
  echo "$REQS" > "$STATE/reqs.txt"
fi
python -m pip freeze > "$LOGS/pip_freeze.txt"
ok "Python $(python -c 'import platform; print(platform.python_version())'); numpy $(python -c 'import numpy; print(numpy.__version__)'), pandas $(python -c 'import pandas; print(pandas.__version__)'), scikit-learn $(python -c 'import sklearn; print(sklearn.__version__)')"
for m in pymatgen jarvis; do python -c "import $m" 2>/dev/null && fail "$m is installed in $VENV; the original run did not have it (python -m pip uninstall -y pymatgen jarvis-tools)"; done
ok "pymatgen and jarvis-tools absent, as in the original run"
python -I "$TOOLS/verify_repo.py" "$REPO" > "$LOGS/verify_repo.log" 2>&1 || { cat "$LOGS/verify_repo.log"; fail "repository content differs from FILE_MANIFEST.csv"; }
ok "$(head -1 "$LOGS/verify_repo.log")"
(cd "$REPO" && python tests/smoke_test.py) > "$LOGS/smoke_test.log" 2>&1 || fail "smoke test failed; see $LOGS/smoke_test.log"
ok "smoke test: $(tail -1 "$LOGS/smoke_test.log" | cut -c1-80)"
MEM=$(free -g | awk '/^Mem:/{print $2}'); SWP=$(free -g | awk '/^Swap:/{print $2}')
[ $((MEM + SWP)) -ge 28 ] || fail "only ${MEM} GB RAM + ${SWP} GB swap; turn the swap file on first (runbook Step 1)"
ok "memory ${MEM} GB RAM + ${SWP} GB swap"
mkdir -p "$DATA" "$OUT_BASE" || fail "cannot create $DATA or $OUT_BASE (is the drive mounted?)"
D_DEV=$(df --output=source "$DATA" | tail -1); O_DEV=$(df --output=source "$OUT_BASE" | tail -1)
NEED_D=0; NEED_O=0
is_done external || NEED_D=33
if ! is_done pipeline; then if [ -d "$OUT" ]; then NEED_O=15; else NEED_O=45; fi; fi
if [ "$D_DEV" = "$O_DEV" ]; then
  [ "$(free_gb "$DATA")" -ge $((NEED_D + NEED_O)) ] || fail "only $(free_gb "$DATA") GB free on $D_DEV; about $((NEED_D + NEED_O)) GB still needed (external data ~28 GB, run outputs ~39 GB)"
else
  [ "$(free_gb "$DATA")" -ge "$NEED_D" ] || fail "only $(free_gb "$DATA") GB free for $DATA; about $NEED_D GB needed for the external data"
  [ "$(free_gb "$OUT_BASE")" -ge "$NEED_O" ] || fail "only $(free_gb "$OUT_BASE") GB free for $OUT_BASE; about $NEED_O GB needed for the run outputs"
fi
ok "free space: data $(free_gb "$DATA") GB on $D_DEV (needs $NEED_D), outputs $(free_gb "$OUT_BASE") GB on $O_DEV (needs $NEED_O)"

stage "2/8 MOF inputs (hard links to the claim-ready data_raw; nothing copied)"
if is_done mof_inputs; then
  ok "already linked"
else
  [ -d "$CRMOF_RAW/arc_mof" ] || fail "$CRMOF_RAW not found; rebuild it with the claim-ready data runbook first"
  mkdir -p "$DATA"
  [ -z "$(find "$DATA" -mindepth 1 -maxdepth 1 -not -name paper1_database_imprint | head -1)" ] || fail "$DATA already has MOF folders from an earlier attempt; remove them (rm -rf $DATA/[!p]*) and restart"
  (cd "$CRMOF_RAW" && find . -mindepth 1 -maxdepth 1 -exec cp -al {} "$DATA"/ \;) 2>"$LOGS/link.err" || {
    warn "hard links failed ($(head -1 "$LOGS/link.err")); using symbolic links"
    find "$DATA" -mindepth 1 -maxdepth 1 -not -name paper1_database_imprint -exec rm -rf {} +
    (cd "$CRMOF_RAW" && find . -mindepth 1 -maxdepth 1 -exec cp -as "$CRMOF_RAW"/{} "$DATA"/ \;) || fail "could not link the MOF inputs"
  }
  find "$DATA" -name '._*' -o -name '__MACOSX' | grep -q . && fail "macOS '._' files in $DATA"
  done_mark mof_inputs
  ok "linked $(find "$DATA" -not -path '*/paper1_database_imprint/*' -type f | wc -l) files from $CRMOF_RAW"
fi

stage "3/8 external inputs: JARVIS-DFT, JARVIS CFID, MP, OQMD, AFLOW-2, Matbench"
if is_done external; then
  ok "already downloaded and verified"
else
  python -I "$TOOLS/fetch_external.py" --data-root "$DATA" --fetch "$FETCH" --repo "$REPO" > "$LOGS/fetch_external.log" 2>&1 || { tail -20 "$LOGS/fetch_external.log"; fail "external download failed; see $LOGS/fetch_external.log (rerun to resume)"; }
  grep WARNING "$LOGS/fetch_external.log" | while read -r l; do warn "$l"; done
  cp "$FETCH/external_inputs_manifest.csv" "$LOGS/"
  done_mark external
  ok "7 datasets in place; manifest $LOGS/external_inputs_manifest.csv"
fi

stage "4/8 30-case identity audit input and dry preflight"
AUD="$PROJ_ROOT/Audit/Final_Audit_Files/Table_S60_crosswalk_human_audit_FINAL.csv"
mkdir -p "$(dirname "$AUD")" "$PROJ_ROOT/Results"
python - "$REPO/results/source_tables/Table_S79_crosswalk_final_human_audit.csv" "$AUD" <<'AUD_EOF' || fail "could not write the identity-audit input"
import sys
import pandas as pd
src, dst = sys.argv[1:3]
d = pd.read_csv(src, low_memory=False)
d = d.drop(columns=[c for c in ["manual_match_status_normalized", "manual_status_is_final", "identity_gate_status"] if c in d.columns])
assert len(d) == 30 and "manual_match_status" in d.columns
d.to_csv(dst, index=False)
print(f"wrote {dst}: {len(d)} reviewed cases")
AUD_EOF
[ -f "$S1" ] || warn "claim-ready SI Table S1 not found at $S1; MOF file list not checked"
python -I "$TOOLS/preflight.py" --repo "$REPO" --data-root "$DATA" --output-root "$OUT" --s1 "$S1" > "$LOGS/preflight.log" 2>&1
PRE=$?
sed 's/^/    /' "$LOGS/preflight.log"
[ $PRE -eq 0 ] || fail "dry preflight failed; see the lines above"
ok "dry preflight passed"

stage "5/8 full pipeline run (v30.5 scientific calculation; resumes from checkpoints)"
if is_done pipeline; then
  ok "already finished"
else
  if [ -d "$OUT" ]; then
    ok "resuming in $OUT"
    [ "$(free_gb "$OUT_BASE")" -ge 15 ] || fail "only $(free_gb "$OUT_BASE") GB free"
  else
    [ "$(free_gb "$OUT_BASE")" -ge 45 ] || fail "only $(free_gb "$OUT_BASE") GB free on the output drive; the run writes about 39 GB"
  fi
  echo "$(date '+%F %T') start; python ${PIPE_ARGS[*]}" >> "$LOGS/run_history.txt"
  ok "started; follow with: tail -f $LOGS/run.log"
  (cd "$REPO" && python database_imprint_pipeline.py "${PIPE_ARGS[@]}") >> "$LOGS/run.log" 2>&1
  RC=$?
  echo "$(date '+%F %T') exit $RC" >> "$LOGS/run_history.txt"
  [ $RC -eq 0 ] || fail "the pipeline exited with code $RC; see tail -60 $LOGS/run.log (rerunning the script resumes)"
  grep -q "Completed Database Imprint analysis successfully" "$LOGS/run.log" || fail "the pipeline ended without its completion message; see $LOGS/run.log"
  done_mark pipeline
  ok "pipeline finished"
fi

stage "6/8 v30.6 presentation pass on the rerun (figures and wording only)"
if [ -f "$OUT/PRESENTATION_FREEZE_REPORT.md" ]; then
  ok "already applied"
elif (cd "$REPO" && python finalize_publication_outputs.py --results-root "$OUT") > "$LOGS/finalize.log" 2>&1; then
  ok "applied; numerical-freeze audit: $(grep -o 'audit: \*\*[A-Z]*' "$OUT/PRESENTATION_FREEZE_REPORT.md" | tr -d '*')"
else
  warn "presentation pass refused or failed (its QA gates are in $LOGS/finalize.log); comparing the v30.5 outputs as they are"
fi

stage "7/8 compare with the frozen results in the repository"
python -I "$TOOLS/compare_rerun.py" --repo "$REPO" --run "$OUT" --out "$REPORT" > "$LOGS/compare.log" 2>&1 || { tail -20 "$LOGS/compare.log"; fail "comparison failed; see $LOGS/compare.log"; }
ok "$(grep '^Status counts' "$REPORT/REPRODUCIBILITY_REPORT.md")"
ok "$(grep '^Headline checks' "$LOGS/compare.log")"

stage "8/8 package the report"
mkdir -p "$REPORT/logs"
cp "$LOGS"/*.txt "$LOGS"/*.log "$LOGS"/*.csv "$RUNS/repo_version.txt" "$REPORT/logs/" 2>/dev/null
tail -200 "$LOGS/run.log" > "$REPORT/logs/run_tail.log"
rm -f "$REPORT/logs/run.log"
cp "$OUT/README_RESULTS.txt" "$OUT/PRESENTATION_FREEZE_REPORT.md" "$OUT/NUMERICAL_FREEZE_AUDIT.csv" "$REPORT/logs/" 2>/dev/null
grep -rlI "$HOME" "$REPORT" | xargs -r sed -i "s#$HOME#~#g"
TAR="$RUNS/report_${RUN_NAME}_$(date +%Y%m%d).tar.gz"
tar -czf "$TAR" -C "$RUNS" "$(basename "$REPORT")" || fail "could not write $TAR"
ok "report $TAR ($(du -h "$TAR" | cut -f1))"

stamp "ALL DONE"
echo "$(date '+%F %T') ALL DONE" > "$STATUS"
sed -n '1,40p' "$REPORT/REPRODUCIBILITY_REPORT.md"
