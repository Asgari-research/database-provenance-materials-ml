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
