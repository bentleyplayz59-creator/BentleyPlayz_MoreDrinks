using System;
using System.Collections.Generic;
using System.Linq;
using StardewModdingAPI;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using StardewValley;
using StardewValley.Buildings;
using StardewValley.Menus;

namespace BentleyPlayz.MoreDrinks;

public interface IContentPatcherApi
{
    void RegisterToken(IManifest mod, string name, Func<IEnumerable<string>?> getValue);
}

internal sealed partial class ModEntry
{
    internal const string CafeBuildingId = "BentleyPlayz_MoreDrinks_Cafe";
    private const string CafeModeKey = "CafeCompatibilityMode";
    private bool cafeCompatibilityMode;
    private NPC? cachedGideon;
    private readonly HashSet<OptionsPage> cafeButtonPages = new();

    private void RegisterCafeModeToken()
    {
        var api = this.Helper.ModRegistry.GetApi<IContentPatcherApi>("Pathoschild.ContentPatcher");
        if (api is null)
        {
            this.Monitor.Log("Content Patcher API unavailable; Cafe compatibility token was not registered.", LogLevel.Error);
            return;
        }
        api.RegisterToken(this.ModManifest, "CafeMode", () => new[] { this.cafeCompatibilityMode ? "true" : "false" });
        this.Monitor.Log("Registered Content Patcher token CafeMode.", LogLevel.Info);
    }

    private void LoadCafeMode()
    {
        this.cafeCompatibilityMode = string.Equals(this.Helper.Data.ReadSaveData<string>(CafeModeKey), "true", StringComparison.OrdinalIgnoreCase);
        this.Monitor.Log($"Cafe compatibility mode: {(this.cafeCompatibilityMode ? "ON" : "OFF")}.", LogLevel.Info);
    }

    internal void SetCafeMode(bool enabled)
    {
        this.cafeCompatibilityMode = enabled;
        this.Helper.Data.WriteSaveData(CafeModeKey, enabled ? "true" : "false");
        this.Helper.GameContent.InvalidateCache("Data/Buildings");
        this.Helper.GameContent.InvalidateCache("Maps/Saloon");
        this.Helper.GameContent.InvalidateCache("Maps/Town");
        this.Helper.GameContent.InvalidateCache("Data/Events/Saloon");
        this.Monitor.Log($"Cafe compatibility mode changed to {(enabled ? "ON" : "OFF")}. Leave and re-enter affected locations for map changes to reload.", LogLevel.Info);
        this.ApplyGideonLocation();
    }

    private void InjectCafeOptionsButton()
    {
        if (Game1.activeClickableMenu is not GameMenu gameMenu || gameMenu.GetCurrentPage() is not OptionsPage page)
            return;
        if (!this.cafeButtonPages.Add(page))
            return;

        page.options.Add(new OptionsButton("Cafe Settings", () =>
        {
            Game1.activeClickableMenu = new CafeAccessMenu(this);
        }));
    }

    private void ApplyGideonLocation()
    {
        if (!Context.IsWorldReady)
            return;
        this.cachedGideon ??= Utility.fuzzyCharacterSearch("Gideon");
        NPC? gideon = this.cachedGideon;
        if (gideon is null)
            return;

        GameLocation? saloon = Game1.getLocationFromName("Saloon");
        if (!this.cafeCompatibilityMode)
        {
            gideon.DefaultMap = "Saloon";
            gideon.DefaultPosition = new Vector2(16 * 64, 18 * 64);
            if (saloon is not null && !saloon.characters.Contains(gideon))
                Game1.warpCharacter(gideon, "Saloon", new Vector2(16, 18));
            return;
        }

        Building? cafe = Game1.getFarm().buildings.FirstOrDefault(p => p.buildingType.Value == CafeBuildingId);
        if (cafe?.GetIndoors() is not GameLocation indoors)
        {
            saloon?.characters.Remove(gideon);
            return;
        }

        gideon.DefaultMap = indoors.NameOrUniqueName;
        gideon.DefaultPosition = new Vector2(3 * 64, 2 * 64);
        if (!indoors.characters.Contains(gideon))
            Game1.warpCharacter(gideon, indoors.NameOrUniqueName, new Vector2(3, 2));
    }

    internal void OpenCafeBuilding(CafeAccessMenu parent)
    {
        // CarpenterMenu's placement flow assumes the player will return to the location
        // from which this menu was opened. Save that exact location and tile so placement
        // launched from the Options page can't strand the player in Robin's map/void.
        string returnLocation = Game1.currentLocation.NameOrUniqueName;
        int returnTileX = (int)(Game1.player.Position.X / 64f);
        int returnTileY = (int)(Game1.player.Position.Y / 64f);

        var menu = new CarpenterMenu(Game1.builder_robin, Game1.getFarm());
        var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic;
        var blueprintsField = menu.GetType().GetField("blueprints", flags);
        var blueprintIndexField = menu.GetType().GetField("currentBlueprintIndex", flags);
        var blueprints = blueprintsField?.GetValue(menu) as System.Collections.IList;
        if (blueprints is null || blueprintIndexField is null)
        {
            this.Monitor.Log("The game's CarpenterMenu blueprint fields weren't found; cannot preselect the Café safely.", LogLevel.Error);
            return;
        }

        int cafeIndex = -1;
        for (int i = 0; i < blueprints.Count; i++)
        {
            object? blueprint = blueprints[i];
            if (blueprint is null)
                continue;
            object? id = blueprint.GetType().GetProperty("Id", flags)?.GetValue(blueprint)
                ?? blueprint.GetType().GetField("id", flags)?.GetValue(blueprint);
            if (string.Equals(Convert.ToString(id), CafeBuildingId, StringComparison.OrdinalIgnoreCase))
            {
                cafeIndex = i;
                break;
            }
        }

        if (cafeIndex < 0)
        {
            this.Monitor.Log("The Café blueprint wasn't registered in Robin's CarpenterMenu. Check Content Patcher's Data/Buildings load.", LogLevel.Error);
            return;
        }

        blueprintIndexField.SetValue(menu, cafeIndex);
        menu.GetType().GetMethod("setNewActiveBlueprint", flags)?.Invoke(menu, null);
        // Register this exact menu instance. The Harmony prefix intercepts both vanilla
        // Carpenter return callbacks, including the delayed callback after successful placement.
        CarpenterMenuReturnPatch.Register(menu, () =>
        {
            Game1.warpFarmer(returnLocation, returnTileX, returnTileY, false);
            Game1.activeClickableMenu = parent;
        });

        // Keep the normal CarpenterMenu visible with the Café blueprint selected.
        // The player starts placement using Robin's standard Build button, preserving
        // the game's normal fade/warp/placement lifecycle.
        Game1.activeClickableMenu = menu;
    }
}

internal sealed class CafeAccessMenu : IClickableMenu
{
    private readonly ModEntry mod;
    private readonly Rectangle toggleBounds;
    private readonly Rectangle buildBounds;
    private readonly Rectangle closeBounds;

    public CafeAccessMenu(ModEntry mod)
        : base(Game1.uiViewport.Width / 2 - 320, Game1.uiViewport.Height / 2 - 190, 640, 380)
    {
        this.mod = mod;
        this.toggleBounds = new Rectangle(this.xPositionOnScreen + 50, this.yPositionOnScreen + 125, 540, 58);
        this.buildBounds = new Rectangle(this.xPositionOnScreen + 50, this.yPositionOnScreen + 215, 540, 58);
        this.closeBounds = new Rectangle(this.xPositionOnScreen + this.width - 48, this.yPositionOnScreen + 16, 32, 32);
    }

    public override void receiveLeftClick(int x, int y, bool playSound = true)
    {
        base.receiveLeftClick(x, y, playSound);
        if (this.closeBounds.Contains(x, y))
        {
            Game1.activeClickableMenu = null;
            return;
        }
        if (this.toggleBounds.Contains(x, y))
        {
            this.mod.SetCafeMode(!this.mod.CafeModeEnabled);
            Game1.playSound("drumkit6");
            return;
        }
        if (this.buildBounds.Contains(x, y))
        {
            this.mod.OpenCafeBuilding(this);
            return;
        }
    }

    public override void draw(SpriteBatch b)
    {
        Game1.drawDialogueBox(this.xPositionOnScreen, this.yPositionOnScreen, this.width, this.height, false, true);
        b.DrawString(Game1.dialogueFont, "Cafe Access", new Vector2(this.xPositionOnScreen + 48, this.yPositionOnScreen + 38), Game1.textColor);
        b.DrawString(Game1.smallFont, "OFF keeps the existing Saloon integration. ON restores the vanilla Saloon", new Vector2(this.xPositionOnScreen + 52, this.yPositionOnScreen + 88), Game1.textColor);
        b.DrawString(Game1.smallFont, "and moves Gideon to your built Cafe.", new Vector2(this.xPositionOnScreen + 52, this.yPositionOnScreen + 108), Game1.textColor);
        IClickableMenu.drawTextureBox(b, this.toggleBounds.X, this.toggleBounds.Y, this.toggleBounds.Width, this.toggleBounds.Height, Color.White);
        b.DrawString(Game1.dialogueFont, "Saloon Compatibility: " + (this.mod.CafeModeEnabled ? "ON" : "OFF"), new Vector2(this.toggleBounds.X + 18, this.toggleBounds.Y + 12), Game1.textColor);
        IClickableMenu.drawTextureBox(b, this.buildBounds.X, this.buildBounds.Y, this.buildBounds.Width, this.buildBounds.Height, Color.White);
        b.DrawString(Game1.dialogueFont, "Build Cafe", new Vector2(this.buildBounds.X + 18, this.buildBounds.Y + 12), Game1.textColor);
        b.DrawString(Game1.smallFont, "The placeholder Cafe uses the vanilla Shed exterior and interior.", new Vector2(this.xPositionOnScreen + 52, this.yPositionOnScreen + 300), Game1.textColor);
        b.DrawString(Game1.smallFont, "Building cost: free. Robin's vanilla building prices are unchanged.", new Vector2(this.xPositionOnScreen + 52, this.yPositionOnScreen + 322), Game1.textColor);
        this.drawMouse(b);
    }
}

internal sealed partial class ModEntry
{
    internal bool CafeModeEnabled => this.cafeCompatibilityMode;
}
