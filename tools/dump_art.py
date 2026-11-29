#!/usr/bin/env python3
"""Print ASCII pixel maps of reference art as GitHub ::notice annotations (inspection only).

Each annotation message is kept under ~3.5 KB (GitHub truncates long ones), so big images
are emitted as one legend annotation plus several row-chunk annotations that share the
same palette. Transparent pixels (alpha < 128) are '.'.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference-assets"
# No '%' (workflow-command escape char), no '.' (transparent), no ',' ';' ':' at risk
CHARS = "#@&*+=-~^oxsOXSabcdefghijklmnpqrtuvwyzABCDEFGHIJKLMNPQRTUVWYZ0123456789"
ROWS_PER_CHUNK = 28


def emit(title, body):
    body = body.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::notice title={title}::{body}")


def build_palette(img):
    img = img.convert("RGBA")
    colors = {}
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a >= 128:
                colors[(r, g, b)] = colors.get((r, g, b), 0) + 1
    ordered = [c for c, _ in sorted(colors.items(), key=lambda kv: -kv[1])]
    exact = len(ordered) <= len(CHARS)
    return ordered, exact


def dump(title, img):
    img = img.convert("RGBA")
    w, h = img.size
    ordered, exact = build_palette(img)
    if exact:
        mapping = {c: CHARS[i] for i, c in enumerate(ordered)}
        lookup = lambda rgb: mapping[rgb]
        legend = " ".join(f"{mapping[c]}=#{c[0]:02x}{c[1]:02x}{c[2]:02x}" for c in ordered)
    else:
        opaque = Image.new("RGB", img.size, (255, 0, 255))
        opaque.paste(img.convert("RGB"), mask=img.split()[3])
        q = opaque.quantize(colors=len(CHARS) - 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal = q.getpalette()
        used = sorted({q.getpixel((x, y)) for y in range(h) for x in range(w)})
        mapping = {i: CHARS[n] for n, i in enumerate(used)}
        legend = " ".join(f"{mapping[i]}=#{pal[i*3]:02x}{pal[i*3+1]:02x}{pal[i*3+2]:02x}" for i in used)
        lookup = None
    emit(f"{title}_LEGEND", f"{title} size={w}x{h} exact={exact} ncolors={len(ordered)}\nLEGEND {legend}")
    px = img.load()
    qpx = None if exact else q.load()
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                row.append(".")
            elif exact:
                row.append(lookup((r, g, b)))
            else:
                row.append(mapping[qpx[x, y]])
        rows.append("".join(row))
    for start in range(0, h, ROWS_PER_CHUNK):
        end = min(h, start + ROWS_PER_CHUNK) - 1
        emit(f"{title}_ROWS_{start:03d}_{end:03d}", "\n".join(rows[start:end + 1]))


shed = Image.open(REF / "Buildings_Big Shed.png")
dump("BIGSHED", shed)
emit("REFLIST", "\n".join(sorted(p.name for p in REF.iterdir())))
town = Image.open(REF / ".._.._.._.._.._.._.._.._Maps_spring_town.png")
emit("TOWNSIZE", str(town.size))
dump("SALOONSIGN", town.crop((270, 245, 330, 295)))
