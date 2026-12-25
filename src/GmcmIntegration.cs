using System;
using StardewModdingAPI;

namespace BentleyPlayz.MoreDrinks;

public interface IGenericModConfigMenuApi
{
    void Register(IManifest mod, Action reset, Action save, bool titleScreenOnly = false);
    void AddBoolOption(IManifest mod, Func<bool> getValue, Action<bool> setValue, Func<string> name, Func<string>? tooltip = null, string? fieldId = null);
    void AddNumberOption(IManifest mod, Func<int> getValue, Action<int> setValue, Func<string> name, Func<string>? tooltip = null, int? min = null, int? max = null, int? interval = null, Func<int, string>? formatValue = null, string? fieldId = null);
}

internal sealed partial class ModEntry
{
    private void RegisterGmcmConfig()
    {
        try
        {
            var gmcm = this.Helper.ModRegistry.GetApi<IGenericModConfigMenuApi>("spacechase0.GenericModConfigMenu");
            if (gmcm is null)
            {
                this.Monitor.Log("Generic Mod Config Menu not installed or API unavailable; built-in More Drinks Settings menu remains available.", LogLevel.Trace);
                return;
            }

            gmcm.Register(
                mod: this.ModManifest,
                reset: () =>
                {
                    this.Config.HeartAttackMode = false;
                    this.Config.DrinksThreshold = ModConfig.DefaultDrinks;
                    this.Config.AlcoholFirstInShops = false;
                    this.SaveSettings();
                },
                save: () => this.SaveSettings(),
                titleScreenOnly: false
            );

            gmcm.AddBoolOption(
                mod: this.ModManifest,
                getValue: () => this.Config.HeartAttackMode,
                setValue: value => this.Config.HeartAttackMode = value,
                name: () => "Heart Attack Mode",
                tooltip: () => "Disabled by default. Passing out from consuming too many alcoholic drinks in one day triggers the Hospital cutscene.",
                fieldId: "HeartAttackMode"
            );

            gmcm.AddNumberOption(
                mod: this.ModManifest,
                getValue: () => this.Config.DrinksThreshold,
                setValue: value => this.Config.DrinksThreshold = Math.Clamp(value, ModConfig.MinDrinks, ModConfig.MaxDrinks),
                name: () => "Daily Drink Threshold",
                tooltip: () => "Qualifying alcoholic drinks per day before Heart Attack Mode triggers (1-20).",
                min: ModConfig.MinDrinks,
                max: ModConfig.MaxDrinks,
                interval: 1,
                fieldId: "DrinksThreshold"
            );

            gmcm.AddBoolOption(
                mod: this.ModManifest,
                getValue: () => this.Config.AlcoholFirstInShops,
                setValue: value => this.Config.AlcoholFirstInShops = value,
                name: () => "Alcoholic Drinks First in Shops",
                tooltip: () => "Move qualifying alcoholic drinks to the top of shop inventories while keeping stock and prices intact.",
                fieldId: "AlcoholFirstInShops"
            );

            this.WriteDiagnostic("INFO", "Registered optional Generic Mod Config Menu settings.");
        }
        catch (Exception ex)
        {
            this.Monitor.Log($"Failed to register Generic Mod Config Menu integration: {ex}", LogLevel.Warn);
            this.WriteDiagnostic("WARN", $"GMCM registration failed: {ex.Message}");
        }
    }
}
