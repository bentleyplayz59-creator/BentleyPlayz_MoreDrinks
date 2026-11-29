using HarmonyLib;
using StardewModdingAPI;
using StardewValley.Objects;

namespace BentleyPlayz.MoreDrinks;

internal static class CafeFurnitureProtection
{
    private const string CafeFurnitureMarker = "BentleyPlayz.MoreDrinks/CafeFurniture";
    private static Harmony? harmony;

    public static void Apply(string uniqueId, IMonitor monitor)
    {
        try
        {
            harmony = new Harmony(uniqueId + ".CafeFurnitureProtection");

            var canBeRemoved = AccessTools.Method(typeof(Furniture), "canBeRemoved");
            if (canBeRemoved is not null)
            {
                harmony.Patch(
                    canBeRemoved,
                    prefix: new HarmonyMethod(typeof(CafeFurnitureProtection), nameof(CanBeRemovedPrefix)));
                monitor.Log("Installed café-only protection for Furniture.canBeRemoved.", LogLevel.Info);
            }
            else
            {
                monitor.Log("Could not find Furniture.canBeRemoved; café pickup protection may be incomplete.", LogLevel.Error);
            }

            var attemptRemoval = AccessTools.Method(typeof(Furniture), "AttemptRemoval");
            if (attemptRemoval is not null)
            {
                harmony.Patch(
                    attemptRemoval,
                    prefix: new HarmonyMethod(typeof(CafeFurnitureProtection), nameof(AttemptRemovalPrefix)));
                monitor.Log("Installed café-only protection for Furniture.AttemptRemoval.", LogLevel.Info);
            }
            else
            {
                monitor.Log("Could not find Furniture.AttemptRemoval; café pickup protection may be incomplete.", LogLevel.Error);
            }
        }
        catch (System.Exception ex)
        {
            monitor.Log($"Failed to install café furniture pickup protection: {ex}", LogLevel.Error);
        }
    }

    private static bool CanBeRemovedPrefix(Furniture __instance, ref bool __result)
    {
        if (!__instance.modData.ContainsKey(CafeFurnitureMarker))
            return true;

        __result = false;
        return false;
    }

    private static bool AttemptRemovalPrefix(Furniture __instance)
    {
        return !__instance.modData.ContainsKey(CafeFurnitureMarker);
    }
}
