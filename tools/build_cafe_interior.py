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
# right end 894 (cap) + 951 (front). All tiles come from townInterior (first tileset).
# Do NOT repoint the second tileset: Shed2's border cells use its ids and must stay blank.
# Counter spans the full checkered bay (x4..14); Gideon's configured tile is (9, 6).
# GIDEON_TILE must match CafeGideonTileX/Y in src/CafeAccessMenu.cs.
LEFT, RIGHT = 4, 14
GIDEON_TILE = (9, 6)

# Vanilla Saloon furniture tiles from the retained townInterior tilesheet.
# The table is the three-tile sprite directly beneath the music machinery in townInterior.png.
TABLE_TILE_X, TABLE_TILE_Y = 12, 18
TABLE_ORIGINS = (4, 12)  # mirrored left/right; preserve the central x=9 aisle
TABLE_Y = 10
# These are the exact stool tiles already used as clickable seats in Maps/Saloon.
STOOL_LEFT = (26, 4)   # vanilla townInterior tile index 154
STOOL_RIGHT = (27, 4)  # vanilla townInterior tile index 155
SEAT_Y = 12
# Shop the counter opens: the same unlimited-stock More Drinks shop as the Saloon kiosk (same action
# string, same Data/Shops id). Gus's vanilla "Saloon" shop is never touched. Customers stand at y8
# facing up, so the action lives on the counter front panel row (Buildings layer, y7).
SHOP_ID = "BentleyPlayz_MoreDrinks"
SHOP_ACTION = "OpenShop " + SHOP_ID + " none"
ACTION_ROW = 7
CAP_L, FRONT_L, TOP, PANEL, CAP_R, FRONT_R = 918, 950, 919, 951, 894, 951

def counter_tiles():
    """{(layer, x, y): gid} for every tile the counter adds."""
    tiles = {}
    for x, cap, front in ((LEFT, CAP_L, FRONT_L), (RIGHT, CAP_R, FRONT_R)):
        tiles.update({("Front", x, 6): cap, ("Buildings", x, 6): cap, ("Buildings", x, 7): front})
    for x in range(LEFT + 1, RIGHT):
        tiles.update({("Front", x, 6): TOP, ("Buildings", x, 7): PANEL})
    return tiles

def cafe_furniture_tiles():
    """Map-layer tiles for two vanilla Saloon tables and four vanilla clickable stools."""
    tiles = {}
    for index, origin in enumerate(TABLE_ORIGINS):
        for offset in range(3):
            tile_id = (TABLE_TILE_Y * 32) + TABLE_TILE_X + offset
            tiles[("Buildings", origin + offset, TABLE_Y)] = tile_id + 1  # first tilesheet starts at GID 1
        # Mirror the left/right stool art on the second table for a symmetric room.
        left_stool, right_stool = (STOOL_LEFT, STOOL_RIGHT) if index == 0 else (STOOL_RIGHT, STOOL_LEFT)
        tiles[("Buildings", origin, SEAT_Y)] = left_stool[1] * 32 + left_stool[0] + 1
        tiles[("Buildings", origin + 2, SEAT_Y)] = right_stool[1] * 32 + right_stool[0] + 1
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
    for (name, x, y), gid in cafe_furniture_tiles().items():
        cell = all_layers[name][y * W + x]
        assert int(cell.get("gid", 0)) == 0, f"café furniture would overwrite {name} {x},{y}"
        cell.set("gid", str(gid))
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
        "townInterior.png", "townInterior.png", SHEET]
    with Image.open(Path(path).parent / SHEET) as art:
        assert art.size == (272, 256) and art.convert("RGBA").getextrema()[3] == (255, 255)
    counter = counter_tiles()
    furniture = cafe_furniture_tiles()
    for a, b in zip(old.findall("layer"), new.findall("layer")):
        ga = [int(t.get("gid", 0)) for t in a.find("data")]
        gb = [int(t.get("gid", 0)) for t in b.find("data")]
        assert len(ga) == len(gb) == W * 17
        for i, (p, q) in enumerate(zip(ga, gb)):
            x, y, name = i % W, i // W, a.get("name")
            if (name, x, y) in counter:
                assert p == 0 and q == counter[(name, x, y)], f"wrong counter tile: {name} {x},{y}"
                continue
            if (name, x, y) in furniture:
                assert p == 0 and q == furniture[(name, x, y)], f"wrong vanilla furniture tile: {name} {x},{y}"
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
    assert seen == open_tiles and GIDEON_TILE in seen, "counter or furniture blocks part of the cafe"
    assert all((9, y) in open_tiles for y in range(8, 16)), "center entrance aisle not clear"
    assert all((x, 8) in open_tiles for x in range(1, 18)), "customer counter-approach row not clear"
    for x in (4, 6, 12, 14):
        assert any(point in seen for point in ((x - 1, SEAT_Y), (x + 1, SEAT_Y), (x, SEAT_Y - 1), (x, SEAT_Y + 1))), f"stool at {(x, SEAT_Y)} has no reachable approach tile"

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
    # build_pack.py registers the drinks shop (Data/Shops id BentleyPlayz_MoreDrinks) only while
    # Saloon Compatibility is OFF (the Saloon kiosk). The Cafe counter needs it in ON mode too, so
    # register it unconditionally here. It keeps its own id: Gus's vanilla "Saloon" shop is untouched.
    gated = lambda c: (c.get("Target", "").startswith(("Maps/Town", "Characters/Dialogue/"))
                       or c.get("Target") in ("Maps/Saloon", "Data/Events/Saloon"))
    gated_before = [c for c in content["Changes"] if gated(c)]
    assert gated_before and all("When" in c for c in gated_before), "Saloon patches lost their gating"
    shops = [c for c in content["Changes"] if c.get("Target") == "Data/Shops"]
    assert len(shops) == 1 and set(shops[0]["Entries"]) == {SHOP_ID}, "unexpected shop patches"
    shops[0].pop("When", None)
    shops[0].pop("Update", None)
    shops[0]["LogName"] = "Add all drinks to the More Drinks shop with unlimited stock (Cafe counter and Saloon kiosk)"
    content["Changes"].append({
        "LogName": "Load the cafe interior (walls and flooring)", "Action": "Load",
        "Target": "Maps/" + MAP_NAME, "FromFile": "assets/cafe-interior.tmx"})
    # The counter opens the existing shop: same action string as the Saloon kiosk. Tile properties
    # can't be stored per tile in a TMX, so they are applied with EditMap after the Load above.
    counter = counter_tiles()
    assert all(("Buildings", x, ACTION_ROW) in counter for x in range(LEFT, RIGHT + 1)), "counter row mismatch"
    content["Changes"].append({
        "LogName": "Make the cafe service counter open the More Drinks shop",
        "Action": "EditMap", "Target": "Maps/" + MAP_NAME,
        "MapTiles": [{"Position": {"X": x, "Y": ACTION_ROW}, "Layer": "Buildings",
                      "SetProperties": {"Action": SHOP_ACTION}} for x in range(LEFT, RIGHT + 1)]})
    # Post-conditions: shop is unconditional, Saloon patches stay gated, nothing else was removed.
    shops = [c for c in content["Changes"] if c.get("Target") == "Data/Shops"]
    assert len(shops) == 1 and "When" not in shops[0] and "Update" not in shops[0]
    assert [c for c in content["Changes"] if gated(c)] == gated_before, "Saloon patches changed"
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    apply(sys.argv[1])
    print("Cafe interior built, validated and wired into", sys.argv[1])
