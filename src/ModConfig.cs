using System;

namespace BentleyPlayz.MoreDrinks;

/// <summary>Global settings saved to config.json. Shared by the in-game menu and Generic Mod Config Menu.</summary>
internal sealed class ModConfig
{
    public const int MinDrinks = 1;
    public const int MaxDrinks = 20;
    public const int DefaultDrinks = 5;

    public bool HeartAttackMode { get; set; } = false;
    public int DrinksThreshold { get; set; } = DefaultDrinks;
    public bool AlcoholFirstInShops { get; set; } = false;

    public void Clamp()
    {
        this.DrinksThreshold = Math.Clamp(this.DrinksThreshold, MinDrinks, MaxDrinks);
    }
}
