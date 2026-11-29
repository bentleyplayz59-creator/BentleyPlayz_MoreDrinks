#!/usr/bin/env python3
"""Redesign the More Drinks cafe exterior using vanilla Stardew town assets."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "BentleyPlayz_MoreDrinks" / "Content" / "assets"
BASE = OUT / "CafeExterior.png"
TOWN = ROOT / "reference-assets" / ".._.._.._.._.._.._.._.._Maps_spring_town.png"

assert BASE.is_file(), "CafeExterior.png must be generated before the redesign pass."
assert TOWN.is_file(), "The vanilla spring town tilesheet containing the Stardrop Saloon sign is required."

building = Image.open(BASE).convert("RGBA")
assert building.size == (112, 128), f"Unexpected cafe texture size: {building.size}"
town = Image.open(TOWN).convert("RGBA")
assert town.size == (512, 1152), f"Unexpected vanilla town tilesheet size: {town.size}"

# Recolor the Big Shed's red roof into deep teal slate. Preserve the original
# pixel transparency, outlines, shading, and shingle pattern.
pixels = building.load()
for y in range(0, 53):
    for x in range(building.width):
        r, g, b, a = pixels[x, y]
        if a == 0 or not (r > g * 1.18 and r > b * 1.16 and r > 55):
            continue
        lum = (r * 299 + g * 587 + b * 114) // 1000
        if lum < 65:
            color = (24, 42, 48)
        elif lum < 115:
            color = (35, 73, 79)
        elif lum < 165:
            color = (48, 103, 107)
        else:
            color = (83, 139, 135)
        pixels[x, y] = (*color, a)

# Shift the timber facade to a warmer, lighter storefront palette.
for y in range(52, building.height):
    for x in range(building.width):
        r, g, b, a = pixels[x, y]
        if a == 0 or not (r > g * 1.12 and r > b * 1.12 and r > 65):
            continue
        lum = (r * 299 + g * 587 + b * 114) // 1000
        if lum < 75:
            color = (69, 48, 37)
        elif lum < 125:
            color = (119, 79, 49)
        elif lum < 180:
            color = (178, 128, 75)
        else:
            color = (224, 180, 112)
        pixels[x, y] = (*color, a)

# Reuse the actual vanilla Stardrop Saloon sign frame and star emblem,
# replacing the Saloon lettering with CAFE.
saloon_sign = town.crop((278, 254, 320, 289))
assert saloon_sign.width >= 38 and saloon_sign.height >= 30
sign = saloon_sign.resize((52, 42), Image.Resampling.NEAREST)
sd = ImageDraw.Draw(sign)
sd.rectangle((6, 19, 46, 36), fill=(79, 39, 29, 255))
sd.line((7, 19, 45, 19), fill=(224, 168, 77, 255), width=1)

glyphs = {
    "C": ("111", "100", "100", "100", "111"),
    "A": ("010", "101", "111", "101", "101"),
    "F": ("111", "100", "110", "100", "100"),
    "E": ("111", "100", "110", "100", "111"),
}
def draw_word(word, scale, x, y):
    cursor = x
    for letter in word:
        for gy, row in enumerate(glyphs[letter]):
            for gx, bit in enumerate(row):
                if bit == "1":
                    sd.rectangle((cursor + gx * scale, y + gy * scale,
                                  cursor + gx * scale + scale - 1,
                                  y + gy * scale + scale - 1),
                                 fill=(255, 224, 151, 255))
        cursor += 4 * scale

draw_word("CAFE", 2, 12, 22)
building.alpha_composite(sign, (30, 42))

# Add a restrained storefront fascia using the vanilla building palette.
d = ImageDraw.Draw(building)
d.rectangle((25, 84, 86, 88), fill=(69, 39, 30, 255))
d.line((26, 84, 85, 84), fill=(224, 168, 77, 255))
d.line((26, 88, 85, 88), fill=(38, 27, 24, 255))

building.save(BASE, optimize=True)
check = Image.open(BASE).convert("RGBA")
assert check.size == (112, 128)
print("Redesigned CafeExterior.png: teal slate roof, warm storefront facade, enlarged Stardrop Saloon-style CAFE sign.")
