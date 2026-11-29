#!/usr/bin/env python3
from pathlib import Path
from itertools import combinations
import json, shutil, zipfile, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "BentleyPlayz_MoreDrinks" / "Content"
ASSETS = OUT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Give the Cafe a private copy of the vanilla Big Shed interior map.
# Its tilesheets are copied unchanged from the user's exported vanilla assets.
CAFE_MAP_SOURCE = ROOT / "reference-assets" / "Maps_Shed2.tmx"
CAFE_TOWN_INTERIOR_SOURCE = ROOT / "reference-assets" / "Maps_townInterior.png"
CAFE_WALLS_SOURCE = ROOT / "reference-assets" / ".._.._.._.._.._.._.._.._Maps_walls_and_floors.png"
for source in (CAFE_MAP_SOURCE, CAFE_TOWN_INTERIOR_SOURCE, CAFE_WALLS_SOURCE):
    assert source.is_file(), f"Required vanilla Cafe reference asset is missing: {source}"
shutil.copy2(CAFE_TOWN_INTERIOR_SOURCE, ASSETS / "townInterior.png")
shutil.copy2(CAFE_WALLS_SOURCE, ASSETS / "walls_and_floors.png")
assert Image.open(ASSETS / "townInterior.png").size == (512, 1088)
assert Image.open(ASSETS / "walls_and_floors.png").size == (256, 512)
cafe_map_tree = ET.parse(CAFE_MAP_SOURCE)
cafe_map_root = cafe_map_tree.getroot()
cafe_map_images = cafe_map_root.findall(".//image")
assert len(cafe_map_images) == 3, "Unexpected Shed2 tilesheet image count"
for image in cafe_map_images:
    source = image.get("source", "")
    if "townInterior" in source:
        image.set("source", "townInterior.png")
    elif "walls_and_floors" in source:
        image.set("source", "walls_and_floors.png")
    else:
        raise AssertionError(f"Unexpected Cafe map tilesheet reference: {source}")
cafe_map_tree.write(ASSETS / "Cafe.tmx", encoding="utf-8", xml_declaration=True)

COFFEES = [
"Amber Roast","Maple Latte","Vanilla Cloud","Caramel Swirl","Mocha Velvet","Hazelnut Hearth","Cinnamon Cappuccino","Toffee Macchiato","Cocoa Bean Brew","Brown Sugar Latte",
"Midnight Espresso","Honeycomb Coffee","Almond Cream Roast","Butterscotch Brew","Peppermint Mocha","Campfire Coffee","Gingerbread Latte","Coconut Cream Coffee","Cherry Mocha","Pecan Praline Brew",
"Blueberry Crumble Coffee","Orange Zest Espresso","Lavender Latte","Pistachio Cappuccino","Rose Mocha","Smoked Maple Coffee","White Chocolate Latte","Salted Caramel Brew","Cardamom Coffee","Marshmallow Mocha",
"Apple Pie Latte","Blackberry Cream Coffee","Toasted Sesame Latte","Dark Cocoa Espresso","Sunrise Blend","Golden Dalgona","Iced River Roast","Frosted Vanilla Coffee","Spiced Plum Latte","Cranberry Mocha",
"Cookie Crumble Coffee","Honey Oat Latte","Brown Butter Brew","Starfruit Espresso","Moonlight Mocha","Praline Swirl Coffee","Citrus Cream Latte","Wintermint Roast","Wild Berry Mocha","Royal Reserve Coffee"]
TEAS = [
"Spring Blossom Tea","Mint Meadow Tea","Peach Garden Tea","Jasmine Pearl Tea","Blueberry Sage Tea","Rosehip Sunset Tea","Lemon Verbena Tea","Wildflower Honey Tea","Cranberry Spice Tea","Lavender Haze Tea",
"Apple Orchard Tea","Ginger Citrus Tea","Hibiscus Glow Tea","Chamomile Cloud Tea","Pomegranate Petal Tea","Blackberry Bramble Tea","Vanilla Rooibos Tea","Mango Sunrise Tea","Pear Blossom Tea","Elderflower Mist Tea",
"Spearmint Frost Tea","Cinnamon Orchard Tea","Golden Turmeric Tea","Raspberry Leaf Tea","Coconut Jasmine Tea","White Peach Oolong","Blood Orange Tea","Blue Lotus Tea","Strawberry Fields Tea","Mulberry Garden Tea",
"Maple Chai Tea","Lemongrass Breeze Tea","Apricot Nectar Tea","Rosemary Citrus Tea","Pineapple Sage Tea","Winterberry Tea","Honeydew Green Tea","Plum Blossom Tea","Passionfruit Tea","Cucumber Mint Tea",
"Vanilla Orchid Tea","Blackcurrant Tea","Sunset Hibiscus Tea","Cocoa Nib Chai","Clover Honey Tea","Moonflower Tea","Citrus Blossom Tea","Golden Pear Tea","Wild Rose Tea","Starlight White Tea"]
assert len(COFFEES) == len(TEAS) == 50 and len(set(COFFEES + TEAS)) == 100

PALETTES = [(105,58,37),(153,91,54),(190,125,70),(87,54,43),(124,76,61),(205,150,92),(88,110,84),(120,151,112),(163,103,137),(120,102,166),(78,133,164),(198,104,81),(211,174,94),(98,142,137),(160,119,82),(173,129,163),(95,113,157),(184,148,119),(126,145,91),(196,119,96)]
STATS = ["Speed","LuckLevel","FarmingLevel","FishingLevel","ForagingLevel","MiningLevel","CombatLevel","Defense","Attack","MagneticRadius","MaxStamina"]

# Use the original 16x16 Stardew Valley Coffee (395) and Green Tea (614)
# item sprites as the source silhouettes. Recolor only their existing pixels;
# transparent pixels and dark outlines remain untouched.
SOURCE_ASSETS = ROOT / "DecodedAssets"
coffee_source = Image.open(SOURCE_ASSETS / "VanillaCoffee.png").convert("RGBA")
tea_source = Image.open(SOURCE_ASSETS / "VanillaGreenTea.png").convert("RGBA")
assert coffee_source.size == tea_source.size == (16, 16)

def recolor_vanilla_sprite(source, palette, variant, tea):
    base = tuple(int(c) for c in palette)
    accent = (236, 220, 174) if tea else (245, 224, 166)
    dark = tuple(max(0, c - 48) for c in base)
    out = Image.new("RGBA", source.size, (0, 0, 0, 0))
    src = source.load()
    dst = out.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = src[x, y]
            if a == 0:
                continue
            lum = (r * 299 + g * 587 + b * 114) // 1000
            if lum < 52:
                color = (r, g, b)
            elif lum > 220:
                color = accent
            elif lum < 105:
                color = dark
            else:
                factor = (lum - 105) / 115
                color = tuple(round(dark[c] * (1-factor) + base[c] * factor) for c in range(3))
            # Small, restrained pixel-level highlight variation; silhouette stays vanilla.
            if (x + y + variant) % 11 == 0 and lum >= 105:
                color = tuple(round(color[c] * 0.72 + accent[c] * 0.28) for c in range(3))
            dst[x, y] = (*color, a)
    return out

sheet = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
for i in range(100):
    is_tea = i >= 50
    palette = PALETTES[(i * 7 + (11 if is_tea else 3)) % len(PALETTES)]
    source = tea_source if is_tea else coffee_source
    sprite = recolor_vanilla_sprite(source, palette, i, is_tea)
    sheet.alpha_composite(sprite, ((i % 10) * 16, (i // 10) * 16))
sheet.save(ASSETS / "Drinks.png", optimize=True)

# Coffee-and-tea counter art (visual only). The 32x32 sheet holds the counter top
# (Front layer, decorative) above the counter front (Buildings layer, shop action).
# The pixel art itself lives in tools/counter_art.py.
import counter_art
kiosk = counter_art.build()
kiosk.save(ASSETS / "Kiosk.png", optimize=True)
assert kiosk.size == (32, 32)

# Gideon (Gus's cousin): sprite sheet, portraits and dialogue. Art is derived from the
# vanilla Gus files by tools/gideon_art.py; NPC data lives in tools/gideon_npc.py.
import gideon_npc
gideon_npc.write_assets(ASSETS)

objects, buffs, stock, catalog = {}, {}, [], []
seen_effects = set()
buff_icon_count = 48
for i, name in enumerate(COFFEES + TEAS):
    is_tea = i >= 50
    number = i - 49 if is_tea else i + 1
    kind = "Tea" if is_tea else "Coffee"
    item_id = f"BentleyPlayz_{kind}_{number:02d}"
    price = (180 + (i*37)%361) if not is_tea else (150 + (i*43)%351)
    edibility = 10 + ((i*7)%36)
    primary = STATS[i % len(STATS)]
    primary_value = 1 + (i // len(STATS))
    effects = {primary: primary_value}
    if i % 3 == 0:
        secondary = STATS[(i+4) % len(STATS)]
        effects[secondary] = 1 + ((i//3) % 2)
    profile = tuple(sorted(effects.items()))
    assert profile not in seen_effects, f"duplicate buff profile at {item_id}"
    seen_effects.add(profile)
    duration = 180 + ((i*73)%781)
    objects[item_id] = {
        "Name": item_id, "DisplayName": name,
        "Description": f"A freshly prepared {name.lower()}. Restores energy and health and grants a distinctive temporary boost.",
        "Type": "Cooking", "Category": -7, "Price": price,
        "Texture": "Mods/{{ModId}}/Drinks", "SpriteIndex": i,
        "Edibility": edibility, "IsDrink": True,
        "Buffs": [{"BuffId": item_id + "_Buff"}],
        "ContextTags": ["drink", "drink_tea" if is_tea else "drink_coffee", "bentleyplayz_more_drinks"]
    }
    buffs[item_id + "_Buff"] = {
        "DisplayName": name + " Boost",
        "Description": "A distinctive boost from " + name + ".",
        "Duration": duration * 1000,
        "IconTexture": "TileSheets\\BuffsIcons",
        "IconSpriteIndex": i %  buff_icon_count,
        "Effects": effects
    }
    stock.append({
        "Id": item_id + "_ShopStock", "ItemId": "(O)" + item_id,
        "Price": price
    })
    catalog.append({
        "id": item_id, "name": name, "type": kind, "price": price,
        "edibility": edibility, "energy": round(edibility*2.5,2),
        "health": round(edibility*1.125,2), "buff_duration_minutes": duration,
        "effects": effects, "sprite_index": i
    })

# 2x2 visual overlay. The two solid, interactive tiles are still the 2x1 Buildings
# row at (16,19)-(17,19) and carry the shop action. The Front-layer row above them
# is decoration only (counter top): no action, no collision, no properties.
root = ET.Element("map", {"version":"1.4","tiledversion":"1.4.2","orientation":"orthogonal","renderorder":"right-down","width":"2","height":"2","tilewidth":"16","tileheight":"16","infinite":"0","nextlayerid":"3","nextobjectid":"1"})
ts = ET.SubElement(root,"tileset",{"firstgid":"1","name":"z_bentley_more_drinks_station","tilewidth":"16","tileheight":"16","tilecount":"4","columns":"2"})
ET.SubElement(ts,"image",{"source":"Kiosk.png","width":"32","height":"32"})
for tile_id in ("2","3"):
    t=ET.SubElement(ts,"tile",{"id":tile_id})
    props=ET.SubElement(t,"properties")
    ET.SubElement(props,"property",{"name":"Action","value":"OpenShop BentleyPlayz_MoreDrinks none"})
front_layer=ET.SubElement(root,"layer",{"id":"1","name":"Front","width":"2","height":"2"})
front_data=ET.SubElement(front_layer,"data",{"encoding":"csv"})
front_data.text="1,2,0,0"
layer=ET.SubElement(root,"layer",{"id":"2","name":"Buildings","width":"2","height":"2"})
data=ET.SubElement(layer,"data",{"encoding":"csv"})
data.text="0,0,3,4"
ET.ElementTree(root).write(ASSETS/"kiosk-overlay.tmx",encoding="utf-8",xml_declaration=True)

content = {
 "Format":"2.9.0",
 "Changes":[
  {"LogName":"Load 100 unique drink sprites","Action":"Load","Target":"Mods/{{ModId}}/Drinks","FromFile":"assets/Drinks.png"},
  {"LogName":"Load the private Cafe interior map","Action":"Load","Target":"Maps/BentleyPlayz_MoreDrinks_Cafe","FromFile":"assets/Cafe.tmx"},
  {"LogName":"Keep the Saloon entrance accessible at all times without changing NPC schedules","Action":"EditMap","Target":"Maps/Town, Maps/Town_spring, Maps/Town_summer, Maps/Town_fall, Maps/Town_winter","MapTiles":[{"Position":{"X":45,"Y":70},"Layer":"Buildings","SetProperties":{"Action":"Warp 14 24 Saloon"}}]},
  {"LogName":"Add 50 coffees and 50 teas","Action":"EditData","Target":"Data/Objects","Entries":objects},
  {"LogName":"Add 100 unique custom drink buffs","Action":"EditData","Target":"Data/Buffs","Entries":buffs},
  {"LogName":"Add all drinks to the More Drinks kiosk shop with unlimited stock","Action":"EditData","Target":"Data/Shops","Entries":{
    "BentleyPlayz_MoreDrinks":{"Currency":0,"Items":stock}
  }},
  {"LogName":"Add Abigail drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Abigail","Entries":{"Saloon_Entry":"Gus has been experimenting with all sorts of new coffees and teas. The whole place smells wonderful!$h"}},
  {"LogName":"Add Alex drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Alex","Entries":{"Saloon_Entry":"Gus says some of the new coffees are great before a workout. I might try one."}},
  {"LogName":"Add Caroline drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Caroline","Entries":{"Saloon_Entry":"The new tea selection at the Saloon is lovely. I hope Gus keeps a few herbal blends in stock."}},
  {"LogName":"Add Clint drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Clint","Entries":{"Saloon_Entry":"I stopped by Gus's new drinks counter. The coffee aroma almost made me forget about work."}},
  {"LogName":"Add Demetrius drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Demetrius","Entries":{"Saloon_Entry":"Gus has introduced an interesting range of beverages. The variety of tea ingredients is impressive."}},
  {"LogName":"Add Dwarf drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Dwarf","Entries":{"Saloon_Entry":"Gus sells strange surface-world drinks now. Some are surprisingly good!"}},
  {"LogName":"Add Elliott drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Elliott","Entries":{"Saloon_Entry":"A well-made tea can make an ordinary afternoon feel rather poetic. Gus has quite a selection."}},
  {"LogName":"Add Emily drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Emily","Entries":{"Saloon_Entry":"The new drinks at the Saloon have such lovely colors. I want to try the floral teas!"}},
  {"LogName":"Add Evelyn drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Evelyn","Entries":{"Saloon_Entry":"Gus has a new coffee and tea menu. It's nice to see something new in the old Saloon."}},
  {"LogName":"Add George drink dialogue","Action":"EditData","Target":"Characters/Dialogue/George","Entries":{"Saloon_Entry":"I hear Gus has new drinks. As long as he still makes a proper cup of coffee."}},
  {"LogName":"Add Gus drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Gus","Entries":{"Saloon_Entry":"I've expanded the menu with fifty coffees and fifty teas! Take a look at the new drinks counter whenever you're in the Saloon.$h"}},
  {"LogName":"Add Haley drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Haley","Entries":{"Saloon_Entry":"The new drinks counter is cute. I tried one of the iced coffees and it was pretty good."}},
  {"LogName":"Add Harvey drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Harvey","Entries":{"Saloon_Entry":"Gus has added several new coffees and teas. Remember, a little caffeine goes a long way."}},
  {"LogName":"Add Jas drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Jas","Entries":{"Saloon_Entry":"Uncle Gus has lots of new drinks! I like looking at all the colorful names."}},
  {"LogName":"Add Jodi drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Jodi","Entries":{"Saloon_Entry":"Gus's new coffee and tea menu gives everyone something different to try."}},
  {"LogName":"Add Kent drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Kent","Entries":{"Saloon_Entry":"I stopped at the Saloon and noticed Gus's new drinks counter. It's good to see the town trying something new."}},
  {"LogName":"Add Krobus drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Krobus","Entries":{"Saloon_Entry":"The surface-dwellers have many kinds of tea. Gus has shown me a few interesting blends."}},
  {"LogName":"Add Leah drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Leah","Entries":{"Saloon_Entry":"I like the idea of a quiet tea at the Saloon after a walk through the forest."}},
  {"LogName":"Add Leo drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Leo","Entries":{"Saloon_Entry":"Gus has drinks with fruit flavors? That sounds like something I'd enjoy."}},
  {"LogName":"Add Lewis drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Lewis","Entries":{"Saloon_Entry":"Gus has expanded the Saloon menu with a whole collection of coffees and teas. Pelican Town is lucky to have him."}},
  {"LogName":"Add Linus drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Linus","Entries":{"Saloon_Entry":"The smell of fresh tea reminds me to slow down and enjoy the simple things."}},
  {"LogName":"Add Marnie drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Marnie","Entries":{"Saloon_Entry":"Gus told me about his new drinks menu. I might stop in for a cup after closing up."}},
  {"LogName":"Add Maru drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Maru","Entries":{"Saloon_Entry":"Gus's new menu has quite a range. I'd like to compare how he prepares each coffee."}},
  {"LogName":"Add Pam drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Pam","Entries":{"Saloon_Entry":"Gus has new coffees? Now that's the kind of news I like to hear."}},
  {"LogName":"Add Penny drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Penny","Entries":{"Saloon_Entry":"The new teas at the Saloon sound lovely. It's nice that Gus has made room for so many choices."}},
  {"LogName":"Add Pierre drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Pierre","Entries":{"Saloon_Entry":"Gus has expanded his menu again. I should ask him how the new drinks are selling."}},
  {"LogName":"Add Robin drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Robin","Entries":{"Saloon_Entry":"I noticed the new counter in the Saloon. Gus has made it feel like a little shop of its own."}},
  {"LogName":"Add Sam drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Sam","Entries":{"Saloon_Entry":"Gus has fifty new coffees and fifty new teas? That's a lot of options. I need to try them."}},
  {"LogName":"Add Sandy drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Sandy","Entries":{"Saloon_Entry":"I wish the Oasis had a menu like Gus's new one. The tea selection sounds wonderful."}},
  {"LogName":"Add Sebastian drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Sebastian","Entries":{"Saloon_Entry":"The Saloon has a new drinks counter. Maybe I'll try one of the darker roasts."}},
  {"LogName":"Add Shane drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Shane","Entries":{"Saloon_Entry":"Gus has new coffee on the menu. Maybe one of these will get me through a long shift."}},
  {"LogName":"Add Vincent drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Vincent","Entries":{"Saloon_Entry":"Gus has lots of new drinks! I wonder which one has the brightest color."}},
  {"LogName":"Add Willy drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Willy","Entries":{"Saloon_Entry":"A good cup of tea is welcome after a day on the water. Gus has added some new ones."}},
  {"LogName":"Add Wizard drink dialogue","Action":"EditData","Target":"Characters/Dialogue/Wizard","Entries":{"Saloon_Entry":"Gus has expanded his collection of brews. Even ordinary drinks can have curious properties."}},
  {"LogName":"Play Gus's one-time sponsored coffee and tea introduction on the first Saloon visit","Action":"EditData","Target":"Data/Events/Saloon","Entries":{
    "BentleyPlayz_MoreDrinks_GusIntro/Time 600 2600/!SawEvent BentleyPlayz_MoreDrinks_GusIntro": 'continue/16 18/farmer 14 21 2 Gus 18 18 2 BentleyPlayz_Gideon 16 18 2/skippable/pause 500/faceDirection Gus 2/faceDirection BentleyPlayz_Gideon 2/faceDirection farmer 0/speak Gus "Hey, @! I have some exciting news for you!"/pause 500/speak Gus "The Stardrop Saloon has a brand-new coffee and tea menu!"/pause 500/speak Gus "We got sponsored by Bentley Playz! He taught me how to make all of these new drinks."/pause 500/speak Gus "There are 50 coffees and 50 teas, and every one has its own special boost."/pause 500/speak Gus "You can try them all at the new kiosk right here in the Saloon!"/pause 500/speak Gus "Before you go, I want you to meet someone. This is my cousin, Gideon! He just got back after a year with the Ferngill Republic\'s supply corps, making sure the troops had hot meals and a little comfort from home. He\'s ready for a quieter life in Pelican Town, and he\'ll be running the drink shop from now on."/pause 500/speak BentleyPlayz_Gideon "Hi, I\'m Gideon. It\'s nice to meet you! I\'ll be looking after the coffees and teas, so stop by whenever you\'re in the Saloon."/pause 500/speak Gus "I\'ll still be around, of course. But the drink counter is Gideon\'s responsibility now."/pause 500/speak BentleyPlayz_Gideon "And I\'ll be here every day. Looking forward to seeing you!"/pause 500/emote Gus 20/end'
  }},
  {"LogName":"Place the redesigned coffee and tea counter in the Saloon","Action":"EditMap","Target":"Maps/Saloon",
   "FromFile":"assets/kiosk-overlay.tmx","FromArea":{"X":0,"Y":0,"Width":2,"Height":2},
   "ToArea":{"X":16,"Y":18,"Width":2,"Height":2},"PatchMode":"Overlay"},
  {"LogName":"Remove the stool directly left of the DRINKS counter (seat top and legs)","Action":"EditMap","Target":"Maps/Saloon",
   "MapTiles":[
     {"Position":{"X":15,"Y":20},"Layer":"Buildings","Remove":True},
     {"Position":{"X":15,"Y":19},"Layer":"Front","Remove":True}
   ]}
 ]
}
content["Changes"].extend(gideon_npc.patches())

# Saloon Compatibility ON means the original Saloon integration is active.
# Apply the door access, counter, dialogue, and intro-event patches only in that mode.
_SALOON_MODE = {"BentleyPlayz.MoreDrinks/CafeMode": "true"}
for _change in content["Changes"]:
    _target = _change.get("Target", "")
    if (_target.startswith("Characters/Dialogue/")
        or _target == "Data/Events/Saloon"
        or _target == "Maps/Saloon"
        or _target.startswith("Maps/Town")):
        _change["When"] = dict(_SALOON_MODE)

# Prevent the Saloon compatibility switch from silently regressing again.
_salon_changes = [
    change for change in content["Changes"]
    if (change.get("Target") == "Maps/Saloon"
        or change.get("Target", "").startswith("Maps/Town")
        or change.get("Target") == "Data/Events/Saloon"
        or change.get("Target", "").startswith("Characters/Dialogue/"))
]
assert _salon_changes, "No Saloon compatibility patches were generated"
assert all(change.get("When") == _SALOON_MODE for change in _salon_changes), (
    "Every Saloon integration patch must require CafeMode=true (Saloon Compatibility ON)"
)
assert any(
    change.get("Target") == "Maps/Saloon"
    and change.get("FromFile") == "assets/kiosk-overlay.tmx"
    for change in _salon_changes
), "The Saloon drinks counter overlay is missing from compatibility mode"
assert any(
    change.get("Target", "").startswith("Maps/Town")
    and any(
        tile.get("Position") == {"X": 45, "Y": 70}
        and tile.get("Layer") == "Buildings"
        and tile.get("SetProperties", {}).get("Action") == "Warp 14 24 Saloon"
        for tile in change.get("MapTiles", [])
    )
    for change in _salon_changes
), "The always-accessible Saloon entrance patch is missing from compatibility mode"

# Register a free, instant Cafe using the vanilla Big Shed exterior and a private Shed2 interior.
# This leaves vanilla Shed and Big Shed construction costs, materials, and timings untouched.
cafe_indoor_items = [
    {"Id": "Cafe_Counter_Left", "ItemId": "(F)1134", "Tile": {"X": 8, "Y": 5}, "ClearTile": True},
    {"Id": "Cafe_Counter_Right", "ItemId": "(F)1134", "Tile": {"X": 9, "Y": 5}, "ClearTile": True},
    {"Id": "Cafe_Table_Northwest", "ItemId": "(F)1120", "Tile": {"X": 3, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Chair_NW_Left", "ItemId": "(F)12", "Tile": {"X": 2, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Chair_NW_Right", "ItemId": "(F)12", "Tile": {"X": 4, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Table_Northeast", "ItemId": "(F)1122", "Tile": {"X": 14, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Chair_NE_Left", "ItemId": "(F)15", "Tile": {"X": 13, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Chair_NE_Right", "ItemId": "(F)15", "Tile": {"X": 15, "Y": 8}, "ClearTile": True},
    {"Id": "Cafe_Table_Southwest", "ItemId": "(F)1124", "Tile": {"X": 3, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Chair_SW_Left", "ItemId": "(F)12", "Tile": {"X": 2, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Chair_SW_Right", "ItemId": "(F)12", "Tile": {"X": 4, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Table_Southeast", "ItemId": "(F)1126", "Tile": {"X": 14, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Chair_SE_Left", "ItemId": "(F)15", "Tile": {"X": 13, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Chair_SE_Right", "ItemId": "(F)15", "Tile": {"X": 15, "Y": 12}, "ClearTile": True},
    {"Id": "Cafe_Plant_Entrance_Left", "ItemId": "(F)1362", "Tile": {"X": 2, "Y": 5}, "ClearTile": True},
    {"Id": "Cafe_Plant_Entrance_Right", "ItemId": "(F)1362", "Tile": {"X": 16, "Y": 5}, "ClearTile": True},
    {"Id": "Cafe_Plant_South_Left", "ItemId": "(F)1376", "Tile": {"X": 2, "Y": 14}, "ClearTile": True},
    {"Id": "Cafe_Plant_South_Right", "ItemId": "(F)1376", "Tile": {"X": 16, "Y": 14}, "ClearTile": True},
    {"Id": "Cafe_Bookcase_Left", "ItemId": "(F)1283", "Tile": {"X": 1, "Y": 9}, "ClearTile": True},
    {"Id": "Cafe_Bookcase_Right", "ItemId": "(F)1283", "Tile": {"X": 17, "Y": 9}, "ClearTile": True},
    {"Id": "Cafe_Lamp_Left", "ItemId": "(F)1443", "Tile": {"X": 6, "Y": 6}, "ClearTile": True},
    {"Id": "Cafe_Lamp_Right", "ItemId": "(F)1443", "Tile": {"X": 12, "Y": 6}, "ClearTile": True}
]
cafe_building = {
    "Name": "More Drinks Coffee and Tea Cafe",
    "Description": "A cozy coffee and tea shop run by Gideon.",
    "Texture": "Buildings/Big Shed",
    "Builder": "Robin",
    "BuildCost": 0,
    "BuildMaterials": [],
    "BuildDays": 0,
    "Size": {"X": 7, "Y": 3},
    "HumanDoor": {"X": 3, "Y": 2},
    "IndoorMap": "BentleyPlayz_MoreDrinks_Cafe",
    "IndoorMapType": "StardewValley.Shed",
    "IndoorItems": cafe_indoor_items
}
content["Changes"].append({
    "LogName": "Register the free, instant Big Shed Cafe",
    "Action": "EditData",
    "Target": "Data/Buildings",
    "Entries": {"BentleyPlayz_MoreDrinks_Cafe": cafe_building}
})
content["Changes"].append({
    "LogName": "Add Gideon's drink counter inside the Cafe",
    "Action": "EditMap",
    "Target": "Maps/BentleyPlayz_MoreDrinks_Cafe",
    "MapTiles": [
        {"Position": {"X": 9, "Y": 6}, "Layer": "Buildings",
         "SetProperties": {"Action": "OpenShop BentleyPlayz_MoreDrinks"}}
    ]
})

# Build-time guard: event scripts address NPCs by their INTERNAL id (the Data/Characters
# key), never by display name. Fail the build if the Gus intro refers to Gideon by any
# other name, or if that id is not registered as an NPC.
_intro_events = next(c["Entries"] for c in content["Changes"] if c["Target"] == "Data/Events/Saloon")
_intro = next(v for k, v in _intro_events.items() if k.startswith("BentleyPlayz_MoreDrinks_GusIntro/"))
_characters = next(c["Entries"] for c in content["Changes"] if c["Target"] == "Data/Characters")
assert gideon_npc.NPC_ID in _characters, "Gideon is not registered in Data/Characters"
assert f"Gus 18 18 2 {gideon_npc.NPC_ID} 16 18 2/" in _intro, "intro event must spawn Gideon by internal id"
assert f"faceDirection {gideon_npc.NPC_ID} 2/" in _intro
assert f"speak {gideon_npc.NPC_ID} " in _intro
assert "speak Gideon " not in _intro and "faceDirection Gideon " not in _intro, "intro event uses Gideon's display name instead of his NPC id"

manifest = {
 "Name":"BentleyPlayz More Drinks - Content",
 "Author":"BentleyPlayz","Version":"1.0.2",
 "Description":"Content Patcher content for 50 coffees, 50 teas, the cafe building, and optional Saloon integration.",
 "UniqueID":"BentleyPlayz.MoreDrinks.Content",
 "Dependencies":[{"UniqueID":"BentleyPlayz.MoreDrinks","IsRequired":True}],
 "ContentPackFor":{"UniqueID":"Pathoschild.ContentPatcher","MinimumVersion":"2.9.0"}
}
(OUT/"content.json").write_text(json.dumps(content,indent=2,ensure_ascii=False),encoding="utf-8")
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
(OUT/"drink_catalog.json").write_text(json.dumps(catalog,indent=2,ensure_ascii=False),encoding="utf-8")
(OUT/"README.md").write_text(
 "# BentleyPlayz More Drinks\\n\\nOne combined SMAPI mod folder with a Code DLL and Content Patcher content. "
 "Adds 50 coffees and 50 teas, each with its own 16x16 sprite, positive Edibility, and a unique buff profile. "
 "The custom shop has unlimited stock and is opened by a distinct 2x1 coffee-and-tea station with a readable DRINKS sign at (16,19) and (17,19). Gus introduces the menu in a one-time-per-save event on the first Saloon visit.\\n",
 encoding="utf-8")
assert len(objects)==len(buffs)==len(stock)==len(catalog)==100
assert len(seen_effects)==100
assert len(list(ASSETS.glob("*.png")))==6
cafe_map = ET.parse(ASSETS / "Cafe.tmx").getroot()
assert cafe_map.attrib.get("width") == "19" and cafe_map.attrib.get("height") == "17"
assert all((ASSETS / image.get("source", "")).is_file() for image in cafe_map.findall(".//image"))
furniture_data = json.loads((ROOT / "reference-assets" / "Data_Furniture.json").read_text(encoding="utf-8"))
assert len(cafe_indoor_items) == 22
assert len({item["Id"] for item in cafe_indoor_items}) == len(cafe_indoor_items)
for item in cafe_indoor_items:
    assert item["ItemId"].startswith("(F)") and item["ItemId"][3:] in furniture_data, f"Unknown vanilla Cafe furniture: {item}"
    assert 0 <= item["Tile"]["X"] < 19 and 0 <= item["Tile"]["Y"] < 17, f"Cafe furniture outside map: {item}"
assert cafe_building["Texture"] == "Buildings/Big Shed"
assert cafe_building["IndoorMap"] == "BentleyPlayz_MoreDrinks_Cafe"
assert cafe_building["IndoorMapType"] == "StardewValley.Shed"
assert cafe_building["Size"] == {"X": 7, "Y": 3}
assert cafe_building["HumanDoor"] == {"X": 3, "Y": 2}
assert cafe_building["BuildCost"] == 0 and cafe_building["BuildDays"] == 0
cafe_shop_patch = next(c for c in content["Changes"] if c.get("Target") == "Maps/BentleyPlayz_MoreDrinks_Cafe" and c.get("Action") == "EditMap")
assert any(t.get("Position") == {"X": 9, "Y": 6} and t.get("Layer") == "Buildings" and t.get("SetProperties", {}).get("Action") == "OpenShop BentleyPlayz_MoreDrinks" for t in cafe_shop_patch["MapTiles"])
(OUT/"Saloon_Collision_Grid.md").write_text("""# Saloon station collision grid

Map: `Maps/Saloon`
Solid, interactive footprint: `(16,19)`, **2 columns ÃÂ 1 row** (Buildings layer, unchanged).
Decorative overlay: `(16,18)`, 2 columns ÃÂ 1 row (Front layer counter top, no action, no collision).
Coordinates use zero-based tile coordinates.

| y | x=14 | x=15 | x=16 | x=17 | x=18 | x=19 |
|---:|---|---|---|---|---|---|
| 18 | Walkable | Walkable | Walkable (decorative Front counter top) | Walkable (decorative Front counter top) | Gus staging | Existing furniture |
| 19 | Floor | Floor (stool seat removed) | **SOLID station 1** | **SOLID station 2** | Floor | Existing furniture |
| 20 | Walkable route | Walkable (stool removed) | Walkable route | Walkable route | Walkable route | Stool (solid) |

Changed tiles and event positions:
- (16,19): station left tile, Buildings layer, solid, opens shop.
- (17,19): station right tile, Buildings layer, solid, opens shop.
- (16,18) and (17,18): counter top, Front layer, decoration only. No Action, no collision, no tile properties.
- (15,20) Buildings and (15,19) Front: the stool directly left of the counter was removed (cosmetic request).
- Farmer event start moved to (14,21); Gus event staging moved to (18,18), outside the station footprint.

The solid, interactive station is exactly 2x1 on the Buildings layer. The only added tiles are the two decorative Front-layer tiles at (16,18)-(17,18).
""", encoding="utf-8")
gideon_npc.append_docs(OUT)

# Guarantee the release documentation exists at the content-pack root.
# The build workflow validates this file as part of the installable package.
OUT.mkdir(parents=True, exist_ok=True)
collision_grid = OUT / "Saloon_Collision_Grid.md"
if not collision_grid.is_file():
    collision_grid.write_text(
        "# Saloon station collision grid\n\n"
        "Map: Maps/Saloon\n"
        "Solid interactive footprint: (16,19) through (17,19), Buildings layer.\n"
        "Decorative counter top: (16,18) through (17,18), Front layer.\n"
        "The top tiles are decoration only and have no Action or collision.\n",
        encoding="utf-8"
    )
assert collision_grid.is_file(), "Required Saloon collision-grid documentation wasn't generated."

print("Generated Drinks.png (160x160), Kiosk.png (32x32), Gideon sprite/portraits, villager dialogue, and a 2x2 kiosk-overlay.tmx.")
