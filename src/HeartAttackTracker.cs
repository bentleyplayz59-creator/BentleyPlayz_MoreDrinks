using System;
using System.Collections.Generic;
using StardewModdingAPI;
using StardewValley;
using StardewValley.Menus;
using StardewValley.Objects;

namespace BentleyPlayz.MoreDrinks;

internal sealed partial class ModEntry
{
    private enum HeartAttackSceneStage
    {
        None,
        FadingOut,
        WarpingToHospital,
        ShowingDialogue
    }

    private static readonly HashSet<string> KnownAlcoholicQualifiedIds = new(StringComparer.OrdinalIgnoreCase)
    {
        "(O)346", // Beer
        "(O)348", // Wine
        "(O)459", // Mead
        "(O)303"  // Pale Ale
    };

    private static readonly string[] AlcoholicIdTokens =
    {
        "alcohol",
        "ale",
        "beer",
        "wine",
        "mead",
        "porter",
        "pilsner",
        "bock",
        "ipa",
        "wheat",
        "stout",
        "lager"
    };

    private int dailyAlcoholConsumed;
    private bool heartAttackTriggeredToday;
    private Item? lastTrackedItem;
    private string lastTrackedItemId = "";
    private int lastTrackedStack;
    private bool wasEatingLastTick;

    private HeartAttackSceneStage heartAttackStage = HeartAttackSceneStage.None;
    private int heartAttackStageTicks;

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

        if (obj.HasContextTag("alcohol_item") || obj.HasContextTag("alcoholic_drink") || obj.HasContextTag("booze_item"))
            return true;

        if (!string.IsNullOrEmpty(itemId) && itemId.Contains("BentleyPlayz", StringComparison.OrdinalIgnoreCase))
        {
            foreach (string token in AlcoholicIdTokens)
            {
                if (itemId.Contains(token, StringComparison.OrdinalIgnoreCase))
                    return true;
            }
        }

        if (obj is ColoredObject colored && colored.Category == StardewValley.Object.artisanGoodsCategory
            && !string.IsNullOrEmpty(qualifiedId) && qualifiedId.Contains("Alcohol", StringComparison.OrdinalIgnoreCase))
            return true;

        return false;
    }

    private void ResetDailyAlcoholTracking()
    {
        this.dailyAlcoholConsumed = 0;
        this.heartAttackTriggeredToday = false;
        this.heartAttackStage = HeartAttackSceneStage.None;
        this.heartAttackStageTicks = 0;
        this.lastTrackedItem = Game1.player?.CurrentItem;
        this.lastTrackedItemId = this.lastTrackedItem?.QualifiedItemId ?? "";
        this.lastTrackedStack = this.lastTrackedItem?.Stack ?? 0;
        this.wasEatingLastTick = Game1.player?.isEating ?? false;
    }

    private void TrackAlcoholConsumptionTick()
    {
        if (!Context.IsWorldReady || Game1.player is null)
            return;

        Item? current = Game1.player.CurrentItem;
        string currentId = current?.QualifiedItemId ?? "";
        int currentStack = current?.Stack ?? 0;
        bool isEatingNow = Game1.player.isEating;

        if (!string.IsNullOrEmpty(this.lastTrackedItemId) && IsAlcoholicDrink(this.lastTrackedItem))
        {
            bool stackDecreased = this.lastTrackedItemId == currentId && currentStack < this.lastTrackedStack;
            bool slotEmptiedWhileEating = string.IsNullOrEmpty(currentId) && this.lastTrackedStack == 1 && (isEatingNow || this.wasEatingLastTick);

            if (stackDecreased || slotEmptiedWhileEating)
            {
                this.RecordAlcoholConsumed(this.lastTrackedItem);
            }
        }

        this.lastTrackedItem = current;
        this.lastTrackedItemId = currentId;
        this.lastTrackedStack = currentStack;
        this.wasEatingLastTick = isEatingNow;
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

        this.WriteDiagnostic("WARN", $"Heart Attack Mode triggered at {this.dailyAlcoholConsumed} drinks (threshold {this.Config.DrinksThreshold}). Starting staged Hospital cutscene.");

        Game1.player.health = Math.Max(1, Game1.player.maxHealth / 4);
        Game1.player.Stamina = Math.Max(1f, Game1.player.MaxStamina * 0.25f);
        Game1.player.buffs.Remove("food");
        Game1.player.Halt();

        Game1.globalFadeToBlack(null, 0.04f);
        this.heartAttackStage = HeartAttackSceneStage.FadingOut;
        this.heartAttackStageTicks = 45;
    }

    private void AdvanceHeartAttackCutscene()
    {
        if (this.heartAttackStage == HeartAttackSceneStage.None)
            return;

        if (!Context.IsWorldReady || Game1.player is null)
        {
            this.heartAttackStage = HeartAttackSceneStage.None;
            this.heartAttackStageTicks = 0;
            return;
        }

        if (this.heartAttackStageTicks > 0)
        {
            this.heartAttackStageTicks--;
            return;
        }

        switch (this.heartAttackStage)
        {
            case HeartAttackSceneStage.FadingOut:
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

                this.heartAttackStage = HeartAttackSceneStage.WarpingToHospital;
                this.heartAttackStageTicks = 25;
                break;

            case HeartAttackSceneStage.WarpingToHospital:
                Game1.globalFadeToClear(null, 0.04f);
                NPC? harvey = Game1.getCharacterFromName("Harvey");
                string line = $"Chest pain! You collapsed after {this.dailyAlcoholConsumed} drinks today. Take it easy and let your heart recover.";
                if (harvey is not null)
                {
                    Game1.activeClickableMenu = new DialogueBox(new Dialogue(harvey, "MoreDrinks.HeartAttack", line));
                }
                else
                {
                    Game1.drawObjectDialogue(line);
                }

                this.heartAttackStage = HeartAttackSceneStage.ShowingDialogue;
                this.heartAttackStageTicks = 0;
                break;

            case HeartAttackSceneStage.ShowingDialogue:
                if (Game1.activeClickableMenu is null)
                {
                    Game1.player.forceCanMove();
                    this.heartAttackStage = HeartAttackSceneStage.None;
                }
                break;
        }
    }
}
