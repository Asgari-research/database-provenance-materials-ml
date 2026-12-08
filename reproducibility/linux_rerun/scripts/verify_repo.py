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
