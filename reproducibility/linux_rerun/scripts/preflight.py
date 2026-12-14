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
