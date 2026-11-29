#!/usr/bin/env python3
"""Print ASCII pixel maps of reference art as GitHub ::notice annotations (inspection only)."""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference-assets"
CHARS = "#@%&*+=-:~^oxsOXSabcdefghijklmnpqrtuvwyz0123456789"

def dump(title, img):
    img = img.convert("RGBA")
    w, h = img.size
    opaque = Image.new("RGB", img.size, (255, 0, 255))
    opaque.paste(img.convert("RGB"), mask=img.split()[3])
    q = opaque.quantize(colors=24, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()
    px = q.load()
    ap = img.load()
    legend = {}
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            if ap[x, y][3] < 128:
                row.append(".")
                continue
            i = px[x, y]
            legend.setdefault(i, CHARS[len(legend) % len(CHARS)])
            row.append(legend[i])
        rows.append("".join(row))
    leg = " ".join(f"{c}=#{pal[i*3]:02x}{pal[i*3+1]:02x}{pal[i*3+2]:02x}" for i, c in legend.items())
    body = f"{title} size={w}x{h}%0ALEGEND {leg}%0A" + "%0A".join(rows)
    print(f"::notice title={title}::{body}")

shed = Image.open(REF / "Buildings_Big Shed.png")
dump("BIGSHED", shed)
town = Image.open(REF / ".._.._.._.._.._.._.._.._Maps_spring_town.png")
print(f"::notice title=TOWNSIZE::{town.size}")
dump("SALOONSIGN_270_245_330_295", town.crop((270, 245, 330, 295)))
