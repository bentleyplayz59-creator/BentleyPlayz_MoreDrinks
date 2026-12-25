using System;
using System.Collections.Generic;
using StardewModdingAPI;
using StardewValley;
using StardewValley.Objects;

namespace BentleyPlayz.MoreDrinks;

internal sealed partial class ModEntry
{
    private static readonly HashSet<string> KnownAlcoholicQualifiedIds = new(StringComparer.OrdinalIgnoreCase)
    {
        "(O)346", // Beer
        "(O)348", // Wine
        "(O)459", // Mead
        "(O)303"  // Pale Ale
    };

    private int dailyAlcoholConsumed;
    private bool heartAttackTriggeredToday;
    private string lastTrackedItemId = "";
    private int lastTrackedStack;

    internal static bool IsAlcoholicDrink(Item? item)
    {
        if (item is not StardewValley.Object obj)
            return false;

        string? qualifiedId = obj.QualifiedItemId;
        if (!string.IsNullOrEmpty(qualifiedId) && KnownAlcoholicQualifiedIds.Contains(qualifiedId))
            return true;

        string? itemId = obj.ItemId;
        if (!string.IsNullOrEmpty(itemId) && KnownAlcoholicQualifiedIds.Contains("(O)" + itemId))
            return true;

        // Check context tags / categories reliably (no display-name matching).
        if (obj.HasContextTag("alcohol_item") || obj.HasContextTag("alcoholic_drink") || obj.HasContextTag("booze_item"))
            return true;

        if (obj is ColoredObject colored && colored.Category == StardewValley.Object.artisanGoodsCategory
            && !string.IsNullOrEmpty(qualifiedId) && qualifiedId.Contains("Alcohol", StringComparison.OrdinalIgnoreCase))
            return true;

        return false;
    }

    private void ResetDailyAlcoholTracking()
    {
        this.dailyAlcoholConsumed = 0;
        this.heartAttackTriggeredToday = false;
        this.lastTrackedItemId = Game1.player?.CurrentItem?.QualifiedItemId ?? "";
        this.lastTrackedStack = Game1.player?.CurrentItem?.Stack ?? 0;
    }

    private void TrackAlcoholConsumptionTick()
    {
        if (!Context.IsWorldReady || Game1.player is null)
            return;

        Item? current = Game1.player.CurrentItem;
        string currentId = current?.QualifiedItemId ?? "";
        int currentStack = current?.Stack ?? 0;

        // Detect single-item consumption of an active alcoholic drink (e.g., eating/drinking from hotbar).
        if (!string.IsNullOrEmpty(this.lastTrackedItemId)
            && this.lastTrackedItemId == currentId
            && currentStack < this.lastTrackedStack
            && Game1.player.isEating)
        {
            if (IsAlcoholicDrink(current))
                this.RecordAlcoholConsumed(current);
        }

        this.lastTrackedItemId = currentId;
        this.lastTrackedStack = currentStack;
    }

    internal void RecordAlcoholConsumed(Item? item)
    {
        if (!Context.IsWorldReady || item is null)
            return;

        this.dailyAlcoholConsumed++;
        this.WriteDiagnostic("INFO", $"Alcoholic drink consumed ({item.QualifiedItemId}). Daily count: {this.dailyAlcoholConsumed}/{this.Config.DrinksThreshold}.");

        if (!this.Config.HeartAttackMode)
            return;

        if (this.heartAttackTriggeredToday)
            return;

        if (this.dailyAlcoholConsumed >= this.Config.DrinksThreshold)
        {
            this.heartAttackTriggeredToday = true;
            this.TriggerHeartAttackPassOut();
        }
    }

    private void TriggerHeartAttackPassOut()
    {
        if (Game1.player is null)
            return;

        this.WriteDiagnostic("WARN", $"Heart Attack Mode triggered at {this.dailyAlcoholConsumed} drinks (threshold {this.Config.DrinksThreshold}). Reusing native pass-out/hospital flow.");

        Game1.drawObjectDialogue("Chest pain! You overdid it on the drinks and collapsed—Harvey rushes you to the clinic.");

        // Reuse Stardew Valley's native hospital warp & recovery without custom hospital systems.
        Game1.player.health = Math.Max(1, Game1.player.maxHealth / 4);
        Game1.player.Stamina = Math.Max(1f, Game1.player.MaxStamina * 0.25f);
        Game1.player.buffs.Remove("food");

        GameLocation? hospital = Game1.getLocationFromName("Hospital");
        if (hospital is not null)
        {
            Game1.warpFarmer("Hospital", 12, 14, false);
        }
        else
        {
            Game1.player.health = 1;
            Game1.player.forceCanMove();
        }
    }
}
