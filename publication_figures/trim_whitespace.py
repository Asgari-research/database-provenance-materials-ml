"""Trim blank space above and below each figure (and at the sides when --sides) so LaTeX floats
sit tight against the text. Only the PDF page box changes; the artwork, its 183 mm scale and the
type sizes are untouched. Usage: python3 trim_whitespace.py [--sides] [--pad-mm 1.0] file.pdf ..."""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import pikepdf
from PIL import Image

DPI = 300

def ink_box(pdf: Path):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-singlefile", str(pdf), f"{td}/p"], check=True)
        a = np.asarray(Image.open(f"{td}/p.pgm"))
    rows, cols = np.where((a < 250).any(1))[0], np.where((a < 250).any(0))[0]
    return a.shape, rows[0], rows[-1], cols[0], cols[-1]

def trim(pdf: Path, sides: bool, pad_mm: float):
    (h, w), r0, r1, c0, c1 = ink_box(pdf)
    with pikepdf.open(pdf, allow_overwriting_input=True) as doc:
        page = doc.pages[0]
        x0, y0, x1, y1 = [float(v) for v in page.mediabox]
        sx, sy = (x1 - x0) / w, (y1 - y0) / h
        pad = pad_mm / 25.4 * 72
        top = y1 - r0 * sy + pad
        bot = y1 - (r1 + 1) * sy - pad
        left, right = (x0 + c0 * sx - pad, x0 + (c1 + 1) * sx + pad) if sides else (x0, x1)
        box = [max(left, x0), max(bot, y0), min(right, x1), min(top, y1)]
        page.mediabox = page.cropbox = pikepdf.Array([float(round(v, 3)) for v in box])
        doc.save(pdf)
    return (box[2] - box[0]) / 72 * 25.4, (box[3] - box[1]) / 72 * 25.4

if __name__ == "__main__":
    args = sys.argv[1:]
    sides = "--sides" in args
    pad = float(args[args.index("--pad-mm") + 1]) if "--pad-mm" in args else 1.0
    for f in [a for a in args if a.endswith(".pdf")]:
        print(f, "-> %.1f x %.1f mm" % trim(Path(f), sides, pad))
