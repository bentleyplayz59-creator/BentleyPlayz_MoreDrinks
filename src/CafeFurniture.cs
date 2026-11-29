using System;
using System.Linq;
using Microsoft.Xna.Framework;
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley;
using StardewValley.Buildings;
using StardewValley.Objects;

namespace BentleyPlayz.MoreDrinks;

internal sealed partial class ModEntry
{
    private const string CafeFurnitureMarker = "BentleyPlayz.MoreDrinks/CafeFurniture";

    // All IDs are vanilla Data/Furniture IDs verified in reference-assets/Data_Furniture.json.
    // Positions are tile coordinates; the game calculates each object's actual collision bounds.
    private static readonly CafeFurniturePlacement[] CafeFurnitureLayout =
    {
        new("left-table", "(F)1134", 4, 10, 0),       // Pub Table
        new("left-chair-a", "(F)70", 4, 11, 2),       // Red Diner Chair — south side
        new("left-chair-b", "(F)67", 5, 11, 2),
        new("left-chair-c", "(F)70", 4, 9, 0),        // north side, matching the Saloon chair set
        new("left-chair-d", "(F)67", 5, 9, 0),
        new("left-stool", "(F)94", 3, 10, 0),         // Green Stool

        new("right-table", "(F)1134", 12, 10, 0),
        new("right-chair-a", "(F)67", 12, 11, 2),
        new("right-chair-b", "(F)70", 13, 11, 2),
        new("right-chair-c", "(F)67", 12, 9, 0),
        new("right-chair-d", "(F)70", 13, 9, 0),
        new("right-stool", "(F)94", 14, 10, 0),

        new("left-palm", "(F)1294", 1, 12, 0),        // Indoor Palm
        new("right-palm", "(F)1294", 17, 12, 0),      // mirrored across room center
        new("left-plant", "(F)1376", 2, 14, 0),       // House Plant
        new("right-plant", "(F)1376", 16, 14, 0)
    };

    private sealed record CafeFurniturePlacement(string Key, string QualifiedItemId, int X, int Y, int Rotation);

    private void OnPlayerWarped(object? sender, WarpedEventArgs e)
    {
        this.RunSafely("Cafe furniture placement", () => this.EnsureCafeFurniture(e.NewLocation));
    }

    private void EnsureCafeFurnitureInExistingCafe()
    {
        if (!Context.IsWorldReady)
            return;

        foreach (Building building in Game1.getFarm().buildings)
        {
            if (building.buildingType.Value == CafeBuildingId
                && building.GetIndoors() is GameLocation indoors)
            {
                this.EnsureCafeFurniture(indoors);
                return;
            }
        }
    }

    private void EnsureCafeFurniture(GameLocation location)
    {
        if (!Context.IsWorldReady || !this.IsCafeInterior(location))
            return;

        foreach (CafeFurniturePlacement placement in CafeFurnitureLayout)
        {
            Furniture? existing = location.furniture.FirstOrDefault(furniture =>
                furniture.modData.TryGetValue(CafeFurnitureMarker, out string existingKey)
                && existingKey == placement.Key);

            try
            {
                Furniture furniture = ItemRegistry
                    .Create<Furniture>(placement.QualifiedItemId)
                    .SetPlacement(placement.X, placement.Y, placement.Rotation);

                Rectangle bounds = furniture.GetBoundingBox();
                if (!this.IsSafeCafeFurnitureBounds(location, bounds, placement.Key, existing))
                {
                    this.Monitor.Log(
                        $"Skipped café furniture '{placement.Key}' ({placement.QualifiedItemId}) at ({placement.X},{placement.Y}); its actual collision bounds overlap a protected or occupied area.",
                        LogLevel.Warn);
                    continue;
                }

                furniture.modData[CafeFurnitureMarker] = placement.Key;
                if (existing is not null)
                    location.furniture.Remove(existing);
                location.furniture.Add(furniture);
                this.Monitor.Log(
                    $"Placed vanilla café furniture '{placement.QualifiedItemId}' ({placement.Key}) at ({placement.X},{placement.Y}).",
                    LogLevel.Info);
            }
            catch (Exception ex)
            {
                this.Monitor.Log(
                    $"Couldn't place café furniture '{placement.Key}' ({placement.QualifiedItemId}): {ex}",
                    LogLevel.Error);
            }
        }
    }

    private bool IsCafeInterior(GameLocation location)
    {
        return Game1.getFarm().buildings.Any(building =>
            building.buildingType.Value == CafeBuildingId
            && ReferenceEquals(building.GetIndoors(), location));
    }

    private bool IsSafeCafeFurnitureBounds(GameLocation location, Rectangle bounds, string key, Furniture? ignoredFurniture = null)
    {
        if (bounds.Width <= 0 || bounds.Height <= 0)
            return false;

        int left = bounds.Left / Game1.tileSize;
        int top = bounds.Top / Game1.tileSize;
        int right = (bounds.Right - 1) / Game1.tileSize;
        int bottom = (bounds.Bottom - 1) / Game1.tileSize;

        // The customer floor is x1..17, y8..15. Keep the full entrance aisle at x9
        // and the entire counter approach row y8 clear, regardless of sprite footprint.
        if (left < 1 || right > 17 || top < 8 || bottom > 15)
            return false;
        if (left <= 9 && right >= 9)
            return false;
        if (top <= 8 && bottom >= 8)
            return false;

        if (location.furniture.Any(existing => !ReferenceEquals(existing, ignoredFurniture) && existing.GetBoundingBox().Intersects(bounds)))
            return false;
        if (location.objects.Values.Any(existing => existing.GetBoundingBox().Intersects(bounds)))
            return false;
        if (location.characters.Any(existing => existing.GetBoundingBox().Intersects(bounds)))
            return false;

        return true;
    }
}
