#!/usr/bin/env python3
"""Build a cafe facade from vanilla Stardew's Stardrop Saloon exterior assets."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "BentleyPlayz_MoreDrinks" / "Content" / "assets"
BASE = OUT / "CafeExterior.png"
TOWN = ROOT / "reference-assets" / ".._.._.._.._.._.._.._.._Maps_spring_town.png"

assert TOWN.is_file(), "The vanilla spring town tilesheet containing the Stardrop Saloon exterior is required."
town = Image.open(TOWN).convert("RGBA")
assert town.size == (512, 1152), f"Unexpected vanilla town tilesheet size: {town.size}"

# Use the actual vanilla Stardrop Saloon facade as the architectural reference,
# not the Big Shed. Crop the complete building section and fit the existing
# 7x8-tile building texture dimensions.
building = town.crop((220, 176, 348, 320)).resize((112, 128), Image.Resampling.NEAREST)
assert building.size == (112, 128)

# Recolor the roof into a deep teal slate palette while preserving vanilla
# roof tile shapes, pixel shading, and outlines.
pixels = building.load()
for y in range(0, 56):
    for x in range(building.width):
        r, g, b, a = pixels[x, y]
        if a == 0:
            continue
        lum = (r * 299 + g * 587 + b * 114) // 1000
        if lum < 48:
            color = (22, 34, 39)
        elif lum < 88:
            color = (28, 52, 59)
        elif lum < 135:
            color = (39, 77, 84)
        elif lum < 185:
            color = (55, 103, 108)
        else:
            color = (91, 137, 135)
        pixels[x, y] = (*color, a)

# Give the original Saloon storefront warmer cafe colors without changing its
# vanilla windows, doorway, trim, or architectural pixel silhouettes.
for y in range(56, building.height):
    for x in range(building.width):
        r, g, b, a = pixels[x, y]
        if a == 0 or not (r > g * 1.10 and r > b * 1.10 and r > 55):
            continue
        lum = (r * 299 + g * 587 + b * 114) // 1000
        if lum < 65:
            color = (65, 43, 35)
        elif lum < 110:
            color = (112, 69, 47)
        elif lum < 160:
            color = (169, 111, 65)
        else:
            color = (221, 171, 105)
        pixels[x, y] = (*color, a)

# Reuse the actual Stardrop Saloon sign from the same vanilla tilesheet.
# Keep its distinctive frame and star emblem, replace the original Saloon
# lettering with CAFE, and enlarge it slightly on the new storefront.
saloon_sign = town.crop((278, 254, 320, 289))
sign = saloon_sign.resize((46, 38), Image.Resampling.NEAREST)
sd = ImageDraw.Draw(sign)
sd.rectangle((5, 17, 41, 33), fill=(79, 39, 29, 255))
sd.line((6, 17, 40, 17), fill=(224, 168, 77, 255), width=1)
glyphs = {
    "C": ("111", "100", "100", "100", "111"),
    "A": ("010", "101", "111", "101", "101"),
    "F": ("111", "100", "110", "100", "100"),
    "E": ("111", "100", "110", "100", "111"),
}
cursor = 10
for letter in "CAFE":
    for gy, row in enumerate(glyphs[letter]):
        for gx, bit in enumerate(row):
            if bit == "1":
                sd.rectangle((cursor + gx * 2, 20 + gy * 2,
                              cursor + gx * 2 + 1, 21 + gy * 2),
                             fill=(255, 224, 151, 255))
    cursor += 8
building.alpha_composite(sign, (44, 64))

building.save(BASE, optimize=True)
check = Image.open(BASE).convert("RGBA")
assert check.size == (112, 128)
print("CafeExterior.png rebuilt from the vanilla Stardrop Saloon facade, with teal roof colors and an enlarged CAFE sign using the original Saloon sign frame and star emblem.")
