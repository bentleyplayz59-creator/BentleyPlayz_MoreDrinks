#!/usr/bin/env python3
"""Add 10 vodka and 10 beer drinks to the generated Content Patcher pack.

Run after tools/build_pack.py: python tools/add_brews.py <content pack dir>
The original 100 drinks and Drinks.png are not modified.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw

# (name, description, price, edibility, minutes, colour, effects)
VODKAS = [
 ("Frost Vodka","Crisp and icy. Steadies your guard.",320,14,300,(150,210,240),{"Defense":4,"Speed":-1}),
 ("Ember Pepper Vodka","A fiery pepper kick for a fight.",360,12,240,(214,72,48),{"Attack":5,"Defense":-1}),
 ("Starfruit Vodka","Bright, rare and lucky.",650,18,360,(240,214,72),{"LuckLevel":3,"MaxStamina":20}),
 ("Cranberry Vodka","Tart enough to keep you on the trail.",340,20,420,(176,36,70),{"ForagingLevel":3,"Speed":1}),
 ("Deep Cave Vodka","Filtered through stone.",390,14,420,(116,108,128),{"MiningLevel":4,"MagneticRadius":32}),
 ("Sea Salt Vodka","A briny sip favoured by anglers.",350,14,480,(70,150,176),{"FishingLevel":4,"LuckLevel":1}),
 ("Melon Vodka","Sweet summer refreshment.",370,24,360,(236,120,130),{"FarmingLevel":3,"MaxStamina":40}),
 ("Ancient Root Vodka","Earthy, old and strong.",520,16,300,(132,88,56),{"CombatLevel":3,"Defense":3}),
 ("Lightning Lemon Vodka","Sharp, sour and very quick.",430,10,150,(250,240,130),{"Speed":3,"Defense":-2}),
 ("Void Berry Vodka","Dark power with a price.",600,8,240,(88,48,128),{"Attack":7,"LuckLevel":-1}),
]
BEERS = [
 ("Golden Harvest Lager","A field hand's favourite.",220,18,600,(232,176,52),{"FarmingLevel":4,"Speed":-1}),
 ("Oatmeal Stout","Thick, hearty and filling.",260,30,480,(72,44,32),{"MaxStamina":80,"Speed":-1}),
 ("Dockside Ale","Poured for patient fishers.",240,16,540,(186,112,40),{"FishingLevel":3,"MaxStamina":30}),
 ("Miner's Porter","Dark as the lower levels.",280,20,540,(96,56,44),{"MiningLevel":3,"Defense":2}),
 ("Wildwood Wheat","Hazy and fresh from the forest.",230,18,600,(236,196,96),{"ForagingLevel":4,"MagneticRadius":32}),
 ("Red Barrel Ale","Bold courage in a mug.",290,16,360,(168,56,36),{"Attack":3,"CombatLevel":2}),
 ("Clover Pilsner","Light, with a hint of fortune.",300,14,480,(214,206,90),{"LuckLevel":2,"ForagingLevel":2}),
 ("Honey Bock","Smooth, rich and warming.",330,26,420,(206,140,36),{"MaxStamina":50,"Defense":2}),
 ("Hop Rush IPA","Bitter and lively.",270,12,240,(214,128,44),{"Speed":2,"Attack":1}),
 ("Winter Ale","Spiced for long cold nights.",310,22,720,(140,60,48),{"Defense":5,"Attack":-1}),
]
# Cooking ingredients: vodkas use Potato (192), beers use Wheat (262), plus one flavour.
VODKA_FLAVORS = [283, 260, 268, 282, 80, 152, 254, 412, 635, 410]
BEER_FLAVORS = [304, 270, 372, 382, 404, 284, 418, 340, 399, 414]
OUTLINE=(48,32,32,255)

def shade(c, k):
    return tuple(max(0,min(255,v+k)) for v in c)+(255,)

def sprite(colour, vodka, n):
    im=Image.new("RGBA",(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
    if vodka:
        d.rectangle((6,1,9,2),fill=(196,200,208,255),outline=OUTLINE)
        d.rectangle((6,2,9,6),fill=shade(colour,60),outline=OUTLINE)
        d.rectangle((4,5,11,14),fill=shade(colour,0),outline=OUTLINE)
        d.line((5,7,5,13),fill=shade(colour,70))
        d.rectangle((6,8,10,12),fill=(244,238,220,255))
    else:
        d.rectangle((10,7,13,12),outline=OUTLINE)
        d.rectangle((2,4,10,14),fill=shade(colour,0),outline=OUTLINE)
        d.line((3,6,3,13),fill=shade(colour,70))
        d.rectangle((2,2,10,5),fill=(250,242,218,255),outline=OUTLINE)
        d.rectangle((5,8,9,12),fill=shade(colour,-50))
    # Four-bit mark so every label is different.
    for bit,(x,y) in enumerate(((7,9),(9,9),(7,11),(9,11))):
        if (n+1)>>bit & 1:
            d.point((x-(0 if vodka else 1),y),fill=shade(colour,-20 if vodka else 110))
    return im

def main(pack):
    pack=Path(pack)
    content=json.loads((pack/"content.json").read_text(encoding="utf-8"))
    catalog=json.loads((pack/"drink_catalog.json").read_text(encoding="utf-8"))
    def change(target):
        return next(c for c in content["Changes"] if c.get("Target")==target and c.get("Action")=="EditData")
    objects=change("Data/Objects")["Entries"]
    buffs=change("Data/Buffs")["Entries"]
    stock=change("Data/Shops")["Entries"]["BentleyPlayz_MoreDrinks"]["Items"]
    recipes=change("Data/CookingRecipes")["Entries"]
    mail=change("Data/Mail")["Entries"]
    assert len(objects)==len(buffs)==len(stock)==len(recipes)==100, "expected the original 100 drinks"
    seen={tuple(sorted(b["Effects"].items())) for b in buffs.values()}
    sheet=Image.new("RGBA",(160,32),(0,0,0,0))
    drinks=[("Vodka",n,d) for n,d in enumerate(VODKAS)]+[("Beer",n,d) for n,d in enumerate(BEERS)]
    for index,(kind,n,(name,text,price,edibility,minutes,colour,effects)) in enumerate(drinks):
        item_id=f"BentleyPlayz_{kind}_{n+1:02d}"
        profile=tuple(sorted(effects.items()))
        assert profile not in seen, f"duplicate buff profile at {item_id}"
        assert item_id not in objects
        seen.add(profile)
        sheet.alpha_composite(sprite(colour,kind=="Vodka",n),((index%10)*16,(index//10)*16))
        objects[item_id]={
            "Name":item_id,"DisplayName":name,"Description":text,"Type":"Cooking","Category":-7,
            "Price":price,"Texture":"Mods/{{ModId}}/Brews","SpriteIndex":index,
            "Edibility":edibility,"IsDrink":True,"Buffs":[{"BuffId":item_id+"_Buff"}],
            "ContextTags":["drink","drink_"+kind.lower(),"bentleyplayz_more_drinks"]}
        buffs[item_id+"_Buff"]={
            "DisplayName":name+" Boost","Description":text,"Duration":minutes*1000,
            "IconTexture":"TileSheets\\BuffsIcons","IconSpriteIndex":index,"Effects":effects,
            "GlowColor":"#%02X%02X%02X" % colour}
        stock.append({"Id":item_id+"_ShopStock","ItemId":"(O)"+item_id,"Price":price})
        base,flavor=(192,VODKA_FLAVORS[n]) if kind=="Vodka" else (262,BEER_FLAVORS[n])
        recipes[item_id]=f"{base} 1 {flavor} 1/1 1/{item_id}/none/"
        catalog.append({"id":item_id,"name":name,"type":kind,"price":price,"edibility":edibility,
            "energy":round(edibility*2.5,2),"health":round(edibility*1.125,2),
            "buff_duration_minutes":minutes,"effects":effects,"sprite_index":index})
    # One letter per Gideon heart: one vodka and one beer recipe each.
    triggers={}
    for level in range(1,11):
        mail_id=f"BentleyPlayz_Gideon_Brews_{level:02d}"
        tokens="^".join(f"%item cookingRecipe BentleyPlayz_{kind}_{level:02d} %%" for kind in ("Vodka","Beer"))
        mail[mail_id]=(f"Hey, @! I've been working on the grown-up side of the menu. Here's a vodka recipe and a beer recipe.^"
            f"{tokens}[#]Gideon's Brew Notes - {level} Heart")
        triggers[mail_id]={"Id":mail_id,"Trigger":"DayStarted",
            "Condition":f"PLAYER_HEARTS Current BentleyPlayz_Gideon {level}",
            "Actions":[f"AddMail Current {mail_id} tomorrow"]}
    content["Changes"].append({"LogName":"Send Gideon's vodka and beer recipe letters",
        "Action":"EditData","Target":"Data/TriggerActions","Entries":triggers})
    sheet.save(pack/"assets"/"Brews.png",optimize=True)
    content["Changes"].insert(0,{"LogName":"Load vodka and beer sprites","Action":"Load",
        "Target":"Mods/{{ModId}}/Brews","FromFile":"assets/Brews.png"})
    assert len(objects)==len(buffs)==len(stock)==len(recipes)==len(catalog)==120
    (pack/"content.json").write_text(json.dumps(content,indent=2,ensure_ascii=False),encoding="utf-8")
    (pack/"drink_catalog.json").write_text(json.dumps(catalog,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Added 20 vodka and beer drinks with recipes and glow effects.")

if __name__=="__main__":
    main(sys.argv[1])
