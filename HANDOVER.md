# Handover: vodka and beer drinks

## Done
- `75bdd15` 20 drinks: items, sprites, buffs, shop stock (`tools/add_brews.py`, workflow step). Build passed.
- `2313d33` recipes, Gideon letters (Data/TriggerActions), buff GlowColor. Build passed.
- Local generator run on `2313d33`: 120 objects, shop entries and recipes; 20 letters; 10 triggers.

## Not done
- In-game testing (desktop and Android).
- Gus/Gideon dialogue still says fifty coffees and fifty teas.
- Manifest versions (1.2.3) and descriptions still describe 100 drinks.
- No release tag for the new drinks.

## Things to check in game
- Buff icons for the new drinks reuse vanilla icon indexes 0-19.
- A save with high Gideon friendship receives all eligible brew letters at once.
- Effects are stat combinations and a glow; there are no custom C# screen effects.

## Next step
Install the latest build artifact, buy and drink one vodka and one beer, and check the SMAPI log.
