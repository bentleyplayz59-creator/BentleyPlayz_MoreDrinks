#!/usr/bin/env python3
"""Add 10 vodka and 10 beer drinks to the generated Content Patcher pack.

Run after tools/build_pack.py: python tools/add_brews.py <content pack dir>
The original 100 drinks and Drinks.png are not modified.
"""
import colorsys, json, sys
from pathlib import Path
from PIL import Image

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
# Vanilla springobjects sprites: Beer (346), Pale Ale (303), Wine (348).
SPRINGOBJECTS = Path(__file__).resolve().parents[1]/"reference-assets"/"Maps_springobjects.png"
PALE_ALE_STYLE = {2, 5, 6, 8}  # beers served in the Pale Ale glass

def vanilla(index):
    x,y=index%24*16,index//24*16
    return Image.open(SPRINGOBJECTS).convert("RGBA").crop((x,y,x+16,y+16))

def sprite(colour, vodka, n):
    index=348 if vodka else (303 if n in PALE_ALE_STYLE else 346)
    im=vanilla(index); px=im.load()
    th,ts,tv=colorsys.rgb_to_hsv(*(c/255 for c in colour))
    for y in range(16):
        for x in range(16):
            r,g,b,a=px[x,y]
            if not a:
                continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            if v<0.3:
                continue  # outline
            if vodka:
                liquid=0.6<=h<=0.85 and s>0.3 and not (5<=x<=10 and 5<=y<=10 and s<0.5)
            else:
                foam=index==346 and y<=5 or index==303 and y<=4
                liquid=not foam and s>0.3
            if liquid:
                rgb=colorsys.hsv_to_rgb(th,min(1,s*ts/0.8),min(1,v*min(1.1,tv/0.85)))
                px[x,y]=tuple(round(c*255) for c in rgb)+(a,)
    return im

# Old text -> new text. Jas, Leo and Vincent are children, so their lines stay as they are.
TEXT_UPDATES = {
 "all sorts of new coffees and teas": "all sorts of new coffees, teas, beers and vodkas",
 "Gus says some of the new coffees are great before a workout. I might try one.": "Gus says the new coffees are great before a workout. I will save the beer for after.",
 "I hope Gus keeps a few herbal blends in stock.": "I hope Gus keeps the herbal blends in stock next to all that beer.",
 "The coffee aroma almost made me forget about work.": "A cold beer there after work sounds pretty good.",
 "The variety of tea ingredients is impressive.": "The brewing and distilling process is impressive.",
 "A well-made tea can make an ordinary afternoon feel rather poetic.": "A tea by afternoon, an ale by evening. How poetic.",
 "I want to try the floral teas!": "I want to try the floral teas, and the Cranberry Vodka looks so pretty!",
 "Gus has a new coffee and tea menu.": "Gus has a new menu with coffee, tea, beer and vodka.",
 "As long as he still makes a proper cup of coffee.": "Beer or not, he had better still make a proper cup of coffee.",
 "I've expanded the menu with fifty coffees and fifty teas!": "I've expanded the menu with fifty coffees, fifty teas, ten beers and ten vodkas!",
 "I tried one of the iced coffees and it was pretty good.": "I tried an iced coffee, and the Melon Vodka looks cute too.",
 "a little caffeine goes a long way.": "a little caffeine goes a long way, and so does a little vodka.",
 "Gus's new coffee and tea menu gives everyone": "Gus's new coffee, tea and beer menu gives everyone",
 "a whole collection of coffees and teas": "a whole collection of coffees, teas, beers and vodkas",
 "I might stop in for a cup after closing up.": "I might stop in for a beer after closing up.",
 "Maybe one of these will get me through a long shift.": "Beer and vodka too, huh? Maybe I should stick to the coffee.",
 "Gus has new coffees? Now that's the kind of news I like to hear.": "Gus has new beers and vodkas? Now that's the kind of news I like to hear.",
 "Maybe I'll try one of the darker roasts.": "Maybe I'll try a dark roast, or that stout.",
 "Gus has fifty new coffees and fifty new teas?": "Gus has new coffees, teas, beers and vodkas?",
 "The tea selection sounds wonderful.": "The teas and vodkas sound wonderful.",
 "A good cup of tea is welcome after a day on the water. Gus has added some new ones.": "A good ale is welcome after a day on the water. Gus has added some new ones.",
 "a brand-new coffee and tea menu!": "a brand-new menu of coffee, tea, beer and vodka!",
 "There are 50 coffees and 50 teas, and every one has its own special boost.": "There are 50 coffees, 50 teas, 10 beers and 10 vodkas, each with its own boost.",
 "be looking after the coffees and teas,": "be looking after all the drinks,",
 "Fifty coffees and fifty teas. I've tried every recipe at least twice.": "Coffee, tea, beer and vodka. I keep every bottle and pot in order.",
}

def update_text(value):
    if isinstance(value,dict):
        return {k:update_text(v) for k,v in value.items()}
    if isinstance(value,list):
        return [update_text(v) for v in value]
    if isinstance(value,str):
        for old,new in TEXT_UPDATES.items():
            value=value.replace(old,new)
    return value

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
    content["Changes"]=update_text(content["Changes"])
    # Android SMAPI 4.3.2 can't run Content Patcher 2.9, so require 2.8.
    content["Format"]="2.8.0"
    manifest=json.loads((pack/"manifest.json").read_text(encoding="utf-8"))
    manifest["ContentPackFor"]["MinimumVersion"]="2.8.0"
    (pack/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    sheet.save(pack/"assets"/"Brews.png",optimize=True)
    content["Changes"].insert(0,{"LogName":"Load vodka and beer sprites","Action":"Load",
        "Target":"Mods/{{ModId}}/Brews","FromFile":"assets/Brews.png"})
    assert len(objects)==len(buffs)==len(stock)==len(recipes)==len(catalog)==120
    (pack/"content.json").write_text(json.dumps(content,indent=2,ensure_ascii=False),encoding="utf-8")
    (pack/"drink_catalog.json").write_text(json.dumps(catalog,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Added 20 vodka and beer drinks with recipes and glow effects.")

if __name__=="__main__":
    main(sys.argv[1])
