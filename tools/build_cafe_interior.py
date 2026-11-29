#!/usr/bin/env python3
"""Build the cafe interior: vanilla Shed2 shell with custom walls and flooring.

Wall and floor art is drawn by cafe_interior_art.py. The only furnishing is a
service counter built from the vanilla Saloon bar tiles.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

import cafe_interior_art

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference-assets" / "Maps_Shed2.tmx"
ART_FIRST, W = 4353, 19
SHEET = "cafe_interior_tiles.png"
CAFE = "BentleyPlayz_MoreDrinks_Cafe"
MAP_NAME = "BentleyPlayz_MoreDrinks_CafeInterior"

# Service counter: Gus's bar, using the exact vanilla tiles and layering in Maps/Saloon.
# Left end 918 (cap) + 950 (front); top 919 (Front); front panel 951 (Buildings);
# right end 894 (cap) + 3224 (front, from townInterior_2). Gideon stands at (9, 4).
LEFT, RIGHT = 7, 11
CAP_L, FRONT_L, TOP, PANEL, CAP_R, FRONT_R = 918, 950, 919, 951, 894, 3224

def counter_tiles():
    """{(layer, x, y): gid} for every tile the counter adds."""
    tiles = {}
    for x, cap, front in ((LEFT, CAP_L, FRONT_L), (RIGHT, CAP_R, FRONT_R)):
        tiles.update({("Front", x, 5): cap, ("Buildings", x, 5): cap, ("Buildings", x, 6): front})
    for x in range(LEFT + 1, RIGHT):
        tiles.update({("Front", x, 5): TOP, ("Buildings", x, 6): PANEL})
    return tiles

def art_gid(x, y):
    """Tile of the hand-drawn canvas that belongs at map position (x, y)."""
    return ART_FIRST + (y - 1) * 17 + (x - 1)

def build(out):
    tree = ET.parse(SOURCE)
    root = tree.getroot()
    layers = {l.get("name"): list(l.find("data")) for l in root.findall("layer")}
    back, buildings = layers["Back"], layers["Buildings"]
    for x in range(1, 18):
        for y in range(1, 17):
            back[y * W + x].set("gid", str(art_gid(x, y)))
        buildings[3 * W + x].set("gid", str(art_gid(x, 3)))
    # Swap the vanilla wallpaper sheet for the cafe sheet.
    sheet = [t for t in root.findall("tileset") if t.get("name") == "walls_and_floors"][0]
    sheet.set("name", "z_bentley_cafe")
    sheet.set("tilecount", "272")
    sheet.set("columns", "17")
    sheet.find("image").attrib.update(source=SHEET, width="272", height="256")
    all_layers = {l.get("name"): list(l.find("data")) for l in root.findall("layer")}
    for (name, x, y), gid in counter_tiles().items():
        cell = all_layers[name][y * W + x]
        assert int(cell.get("gid", 0)) == 0, f"counter would overwrite {name} {x},{y}"
        cell.set("gid", str(gid))
    # Gus's right-end front tile (3224) lives in townInterior_2, as in the vanilla Saloon.
    town2 = [t for t in root.findall("tileset") if t.get("firstgid") == "2177"][0]
    town2.set("tilecount", "1312")
    town2.find("image").attrib.update(width="512", height="656")
    town2.find("image").set("source", "Maps_townInterior_2")
    # Drop wallpaper/flooring IDs so the game can't repaint over the cafe design.
    props = root.find("properties")
    for p in list(props):
        if p.get("name") in ("WallIDs", "FloorIDs"):
            props.remove(p)
    for group in root.findall("objectgroup"):
        for obj in list(group):
            if any(p.get("name") in ("WallID", "FloorID") for p in obj.iter("property")):
                group.remove(obj)
    # Point tilesheets at the game's own Content/Maps textures.
    for image in root.iter("image"):
        if image.get("source") != SHEET:
            image.set("source", image.get("source").split("Maps_")[-1] + ".png")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cafe_interior_art.build().save(out.parent / SHEET, optimize=True)
    tree.write(out, encoding="utf-8", xml_declaration=True)
    validate(out)

def validate(path):
    new, old = ET.parse(path).getroot(), ET.parse(SOURCE).getroot()
    assert [i.get("source") for i in new.iter("image")] == [
        "townInterior.png", "townInterior_2.png", SHEET]
    with Image.open(Path(path).parent / SHEET) as art:
        assert art.size == (272, 256) and art.convert("RGBA").getextrema()[3] == (255, 255)
    counter = counter_tiles()
    for a, b in zip(old.findall("layer"), new.findall("layer")):
        ga = [int(t.get("gid", 0)) for t in a.find("data")]
        gb = [int(t.get("gid", 0)) for t in b.find("data")]
        assert len(ga) == len(gb) == W * 17
        for i, (p, q) in enumerate(zip(ga, gb)):
            x, y, name = i % W, i // W, a.get("name")
            if (name, x, y) in counter:
                assert p == 0 and q == counter[(name, x, y)], f"wrong counter tile: {name} {x},{y}"
                continue
            assert bool(p) == bool(q), f"tile added/removed: {name} {x},{y}"
            if p != q:
                allowed = 1 <= x <= 17 and (
                    (name == "Back" and 1 <= y <= 16) or (name == "Buildings" and y == 3))
                assert allowed and ART_FIRST <= q < ART_FIRST + 272, f"unexpected edit {name} {x},{y}"
    check_walkable(new)
    names = {p.get("name") for p in new.iter("property")}
    assert "Warp" in names and not names & {"WallIDs", "FloorIDs", "WallID", "FloorID"}

def check_walkable(root):
    """Flood-fill from the doorway: all open floor, including behind the counter, is reachable."""
    solid = [int(t.get("gid", 0)) for l in root.findall("layer")
             if l.get("name") == "Buildings" for t in l.find("data")]
    open_tiles = {(x, y) for y in range(4, 16) for x in range(1, 18) if not solid[y * W + x]}
    seen, todo = set(), [(9, 15)]
    while todo:
        x, y = todo.pop()
        if (x, y) in open_tiles and (x, y) not in seen:
            seen.add((x, y))
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    assert seen == open_tiles and (9, 4) in seen, "counter blocks part of the cafe"
    assert all((x, y) in open_tiles for x in range(1, 18) for y in range(7, 16)), "customer floor not clear"

def apply(content_dir):
    """Add the map to a pack generated by build_pack.py and point the cafe at it."""
    content_dir = Path(content_dir)
    build(content_dir / "assets" / "cafe-interior.tmx")
    path = content_dir / "content.json"
    content = json.loads(path.read_text(encoding="utf-8"))
    cafes = [c["Entries"][CAFE] for c in content["Changes"]
             if c.get("Target") == "Data/Buildings" and CAFE in c.get("Entries", {})]
    assert len(cafes) == 1 and cafes[0]["IndoorMap"] == "Shed2", "unexpected cafe data"
    cafes[0]["IndoorMap"] = MAP_NAME
    content["Changes"].append({
        "LogName": "Load the cafe interior (walls and flooring)", "Action": "Load",
        "Target": "Maps/" + MAP_NAME, "FromFile": "assets/cafe-interior.tmx"})
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    apply(sys.argv[1])
    print("Cafe interior built, validated and wired into", sys.argv[1])
