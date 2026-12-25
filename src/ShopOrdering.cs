using System;
using System.Collections.Generic;
using StardewValley;
using StardewValley.Menus;

namespace BentleyPlayz.MoreDrinks;

internal sealed partial class ModEntry
{
    private readonly HashSet<ShopMenu> reorderedShops = new();

    private void ApplyAlcoholFirstShopOrdering()
    {
        if (!this.Config.AlcoholFirstInShops)
            return;

        if (Game1.activeClickableMenu is not ShopMenu shopMenu)
            return;

        if (!this.reorderedShops.Add(shopMenu))
            return;

        IList<ISalable>? forSale = shopMenu.forSale;
        if (forSale is null || forSale.Count <= 1)
            return;

        var alcoholItems = new List<ISalable>(forSale.Count);
        var otherItems = new List<ISalable>(forSale.Count);

        for (int i = 0; i < forSale.Count; i++)
        {
            ISalable entry = forSale[i];
            if (IsAlcoholicDrink(entry as Item))
                alcoholItems.Add(entry);
            else
                otherItems.Add(entry);
        }

        if (alcoholItems.Count == 0 || otherItems.Count == 0)
            return;

        forSale.Clear();
        foreach (ISalable item in alcoholItems)
            forSale.Add(item);
        foreach (ISalable item in otherItems)
            forSale.Add(item);

        // Preserve itemSalePrices / stock dictionary entries untouched; only reorder forSale stably.
        this.Monitor.Log($"Reordered {alcoholItems.Count} alcoholic drinks to the top of shop inventory.", StardewModdingAPI.LogLevel.Trace);
    }
}
