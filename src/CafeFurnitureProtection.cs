using System.Linq;
using Microsoft.Xna.Framework;
using StardewModdingAPI;
using StardewModdingAPI.Utilities;
using StardewValley;
using StardewValley.Objects;

namespace BentleyPlayz.MoreDrinks;

internal static class CafeFurnitureProtection
{
    private const string CafeFurnitureMarker = "BentleyPlayz.MoreDrinks/CafeFurniture";

    public static void Apply(IModHelper helper, IMonitor monitor)
    {
        helper.Events.Input.ButtonPressed += (sender, e) =>
        {
            if (!Context.IsWorldReady || Game1.activeClickableMenu is not null)
                return;

            // Cover both configured interaction and tool buttons, including mouse,
            // keyboard, controller, and Android touch input recognized by SMAPI.
            if (!e.Button.IsActionButton() && !e.Button.IsUseToolButton())
                return;

            GameLocation? location = Game1.currentLocation;
            if (location is null)
                return;

            // GrabTile accounts for the game's click target, including controller mode.
            Vector2 grabTile = e.Cursor.GrabTile;
            Rectangle clickedTile = new(
                (int)grabTile.X * Game1.tileSize,
                (int)grabTile.Y * Game1.tileSize,
                Game1.tileSize,
                Game1.tileSize
            );

            Furniture? protectedFurniture = location.furniture.FirstOrDefault(furniture =>
                furniture.modData.ContainsKey(CafeFurnitureMarker)
                && furniture.GetBoundingBox().Intersects(clickedTile));

            if (protectedFurniture is null)
                return;

            // SMAPI suppresses this physical input before the game processes the click.
            // Only the tagged café furniture is affected; all other furniture is untouched.
            helper.Input.Suppress(e.Button);
            monitor.Log(
                $"Blocked a pickup interaction with tagged café furniture '{protectedFurniture.Name}'.",
                LogLevel.Trace
            );
        };

        monitor.Log(
            "Café furniture pickup protection registered through SMAPI's input API (no Harmony patches).",
            LogLevel.Info
        );
    }
}
