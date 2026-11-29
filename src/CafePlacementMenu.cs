using StardewValley;
using StardewValley.Menus;

namespace BentleyPlayz.MoreDrinks;

/// <summary>
/// Uses the vanilla CarpenterMenu blueprint UI and placement preview, but owns the
/// placement click so vanilla never queues its Robin return callback.
/// </summary>
internal sealed class CafePlacementMenu : CarpenterMenu
{
    private bool placementRequestPending;

    public CafePlacementMenu(string builder, GameLocation targetLocation)
        : base(builder, targetLocation)
    {
    }

    public override void receiveLeftClick(int x, int y, bool playSound = true)
    {
        // Preserve vanilla blueprint browsing and its initial Build-button transition.
        if (!this.onFarm)
        {
            base.receiveLeftClick(x, y, playSound);
            return;
        }

        if (this.freeze || Game1.IsFading())
            return;

        if (this.cancelButton.containsPoint(x, y))
        {
            Game1.playSound("smallSelect");
            this.returnToCarpentryMenu();
            return;
        }

        if (this.placementRequestPending)
            return;

        this.placementRequestPending = true;
        Game1.player.team.buildLock.RequestLock(delegate
        {
            try
            {
                if (!this.onFarm || Game1.locationRequest != null)
                    return;

                // Uses the selected blueprint and tile under the game cursor, matching
                // the vanilla CarpenterMenu placement validation and build API.
                if (this.tryToBuild())
                {
                    this.freeze = true;
                    Game1.playSound("axe");
                    // Our exit function restores the original map and parent menu.
                    DelayedAction.functionAfterDelay(() => this.exitThisMenu(), 2000);
                }
                else
                {
                    Game1.addHUDMessage(new HUDMessage(
                        Game1.content.LoadString("Strings\\UI:Carpenter_CantBuild"),
                        3
                    ));
                    Game1.playSound("cancel");
                }
            }
            finally
            {
                Game1.player.team.buildLock.ReleaseLock();
                this.placementRequestPending = false;
            }
        });
    }

    public override void returnToCarpentryMenu()
    {
        // Do not use the vanilla method: it warps to BuilderLocationName (Robin's shop).
        this.exitThisMenu();
    }
}
