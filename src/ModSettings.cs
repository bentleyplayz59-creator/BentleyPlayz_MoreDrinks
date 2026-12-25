using StardewModdingAPI;

namespace BentleyPlayz.MoreDrinks;

internal sealed partial class ModEntry
{
    internal ModConfig Config { get; private set; } = new();

    private void LoadSettings()
    {
        this.Config = this.Helper.ReadConfig<ModConfig>();
        this.Config.Clamp();
    }

    internal void SaveSettings()
    {
        this.Config.Clamp();
        this.Helper.WriteConfig(this.Config);
    }
}
