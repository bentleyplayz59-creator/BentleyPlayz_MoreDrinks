using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using StardewValley;
using StardewValley.Menus;

namespace BentleyPlayz.MoreDrinks;

internal sealed class MoreDrinksSettingsMenu : IClickableMenu
{
    private const int ButtonHeight = 52;

    private readonly ModEntry mod;
    private readonly ClickableComponent heartAttackToggle;
    private readonly ClickableComponent alcoholFirstToggle;
    private readonly ClickableComponent thresholdTrack;
    private readonly ClickableComponent thresholdMinus;
    private readonly ClickableComponent thresholdPlus;

    private int titleY;
    private int descriptionY;
    private int heartY;
    private int thresholdLabelY;
    private int alcoholY;
    private int footerY;
    private int left;
    private int contentWidth;

    public MoreDrinksSettingsMenu(ModEntry mod)
        : base(0, 0, 760, 480, showUpperRightCloseButton: true)
    {
        this.mod = mod;
        this.heartAttackToggle = new ClickableComponent(Rectangle.Empty, "heart-attack-toggle")
        {
            myID = 101,
            downNeighborID = 102,
            upNeighborID = IClickableMenu.upperRightCloseButton_ID
        };
        this.thresholdTrack = new ClickableComponent(Rectangle.Empty, "drink-threshold")
        {
            myID = 102,
            upNeighborID = 101,
            downNeighborID = 103,
            leftNeighborID = 104,
            rightNeighborID = 105
        };
        this.thresholdMinus = new ClickableComponent(Rectangle.Empty, "threshold-minus")
        {
            myID = 104,
            upNeighborID = 101,
            downNeighborID = 103,
            rightNeighborID = 102
        };
        this.thresholdPlus = new ClickableComponent(Rectangle.Empty, "threshold-plus")
        {
            myID = 105,
            upNeighborID = 101,
            downNeighborID = 103,
            leftNeighborID = 102
        };
        this.alcoholFirstToggle = new ClickableComponent(Rectangle.Empty, "alcohol-first-toggle")
        {
            myID = 103,
            upNeighborID = 102
        };

        this.LayoutMenu();
        this.populateClickableComponentList();
        if (Game1.options.SnappyMenus)
            this.snapToDefaultClickableComponent();
    }

    private void LayoutMenu()
    {
        this.width = Math.Min(860, Math.Max(340, Game1.uiViewport.Width - 48));
        this.height = Math.Min(500, Math.Max(430, Game1.uiViewport.Height - 40));
        Vector2 pos = Utility.getTopLeftPositionForCenteringOnScreen(this.width, this.height);
        this.xPositionOnScreen = (int)pos.X;
        this.yPositionOnScreen = (int)pos.Y;
        this.left = this.xPositionOnScreen + 36;
        this.contentWidth = Math.Max(200, this.width - 72);

        this.titleY = this.yPositionOnScreen + 24;
        this.descriptionY = this.titleY + 46;
        this.heartY = this.descriptionY + 44;
        this.thresholdLabelY = this.heartY + 72;
        int sliderRowY = this.thresholdLabelY + 34;
        this.alcoholY = sliderRowY + 68;
        this.footerY = this.alcoholY + 72;

        this.heartAttackToggle.bounds = new Rectangle(this.left, this.heartY, this.contentWidth, ButtonHeight);
        int controlSize = 48;
        int gap = 14;
        int trackWidth = Math.Max(100, this.contentWidth - (controlSize + gap) * 2);
        this.thresholdMinus.bounds = new Rectangle(this.left, sliderRowY, controlSize, controlSize);
        this.thresholdTrack.bounds = new Rectangle(this.left + controlSize + gap, sliderRowY + 12, trackWidth, 24);
        this.thresholdPlus.bounds = new Rectangle(this.left + this.contentWidth - controlSize, sliderRowY, controlSize, controlSize);
        this.alcoholFirstToggle.bounds = new Rectangle(this.left, this.alcoholY, this.contentWidth, ButtonHeight);

        if (this.upperRightCloseButton is not null)
            this.upperRightCloseButton.bounds = new Rectangle(this.xPositionOnScreen + this.width - 44, this.yPositionOnScreen - 8, 48, 48);

        this.populateClickableComponentList();
    }

    public override void gameWindowSizeChanged(Rectangle oldBounds, Rectangle newBounds)
    {
        base.gameWindowSizeChanged(oldBounds, newBounds);
        this.LayoutMenu();
        if (Game1.options.SnappyMenus)
            this.snapToDefaultClickableComponent();
    }

    public override void snapToDefaultClickableComponent()
    {
        this.currentlySnappedComponent = this.heartAttackToggle;
        this.snapCursorToCurrentSnappedComponent();
    }

    public override void receiveLeftClick(int x, int y, bool playSound = true)
    {
        base.receiveLeftClick(x, y, playSound);
        if (Game1.activeClickableMenu != this)
            return;

        if (this.heartAttackToggle.containsPoint(x, y))
        {
            this.mod.Config.HeartAttackMode = !this.mod.Config.HeartAttackMode;
            this.mod.SaveSettings();
            Game1.playSound("drumkit6");
        }
        else if (this.alcoholFirstToggle.containsPoint(x, y))
        {
            this.mod.Config.AlcoholFirstInShops = !this.mod.Config.AlcoholFirstInShops;
            this.mod.SaveSettings();
            Game1.playSound("drumkit6");
        }
        else if (this.thresholdMinus.containsPoint(x, y))
        {
            this.SetThreshold(this.mod.Config.DrinksThreshold - 1);
        }
        else if (this.thresholdPlus.containsPoint(x, y))
        {
            this.SetThreshold(this.mod.Config.DrinksThreshold + 1);
        }
        else if (this.thresholdTrack.containsPoint(x, y))
        {
            this.SetThresholdFromX(x);
        }
    }

    public override void leftClickHeld(int x, int y)
    {
        base.leftClickHeld(x, y);
        if (this.thresholdTrack.containsPoint(x, y))
            this.SetThresholdFromX(x);
    }

    private void SetThresholdFromX(int x)
    {
        int usable = Math.Max(1, this.thresholdTrack.bounds.Width - 1);
        double percent = Math.Clamp((x - this.thresholdTrack.bounds.X) / (double)usable, 0d, 1d);
        int value = ModConfig.MinDrinks + (int)Math.Round(percent * (ModConfig.MaxDrinks - ModConfig.MinDrinks));
        this.SetThreshold(value);
    }

    private void SetThreshold(int value)
    {
        int clamped = Math.Clamp(value, ModConfig.MinDrinks, ModConfig.MaxDrinks);
        if (this.mod.Config.DrinksThreshold == clamped)
            return;

        this.mod.Config.DrinksThreshold = clamped;
        this.mod.SaveSettings();
        Game1.playSound("shiny4");
    }

    public override void receiveKeyPress(Keys key)
    {
        if (Game1.options.SnappyMenus && (key == Keys.Left || key == Keys.Right))
        {
            int? id = this.currentlySnappedComponent?.myID;
            if (id == this.thresholdTrack.myID || id == this.thresholdMinus.myID || id == this.thresholdPlus.myID)
            {
                this.SetThreshold(this.mod.Config.DrinksThreshold + (key == Keys.Right ? 1 : -1));
                return;
            }
        }
        base.receiveKeyPress(key);
    }

    public override void receiveGamePadButton(Buttons button)
    {
        if (button == Buttons.B && this.readyToClose())
        {
            this.exitThisMenu();
            return;
        }
        if (button == Buttons.A)
        {
            int? id = this.currentlySnappedComponent?.myID;
            if (id == this.heartAttackToggle.myID)
            {
                this.mod.Config.HeartAttackMode = !this.mod.Config.HeartAttackMode;
                this.mod.SaveSettings();
                Game1.playSound("drumkit6");
                return;
            }
            if (id == this.alcoholFirstToggle.myID)
            {
                this.mod.Config.AlcoholFirstInShops = !this.mod.Config.AlcoholFirstInShops;
                this.mod.SaveSettings();
                Game1.playSound("drumkit6");
                return;
            }
            if (id == this.thresholdMinus.myID)
            {
                this.SetThreshold(this.mod.Config.DrinksThreshold - 1);
                return;
            }
            if (id == this.thresholdPlus.myID)
            {
                this.SetThreshold(this.mod.Config.DrinksThreshold + 1);
                return;
            }
        }
        base.receiveGamePadButton(button);
    }

    public override bool readyToClose() => true;

    public override void draw(SpriteBatch b)
    {
        b.Draw(Game1.fadeToBlackRect, Game1.graphics.GraphicsDevice.Viewport.Bounds, Color.Black * 0.6f);
        IClickableMenu.drawTextureBox(b, this.xPositionOnScreen, this.yPositionOnScreen, this.width, this.height, Color.White);

        string title = "More Drinks Settings";
        float titleWidth = Game1.dialogueFont.MeasureString(title).X;
        b.DrawString(Game1.dialogueFont, title, new Vector2(this.xPositionOnScreen + (this.width - titleWidth) / 2f, this.titleY), Game1.textColor);
        b.DrawString(Game1.smallFont, "Configure optional gameplay features. Changes save automatically.", new Vector2(this.left, this.descriptionY), Game1.textColor);

        DrawButton(b, this.heartAttackToggle.bounds, "Heart Attack Mode: " + (this.mod.Config.HeartAttackMode ? "ON" : "OFF"));

        string threshold = $"Daily drink limit: {this.mod.Config.DrinksThreshold} (1-20)";
        float thresholdWidth = Game1.smallFont.MeasureString(threshold).X;
        b.DrawString(Game1.smallFont, threshold, new Vector2(this.xPositionOnScreen + (this.width - thresholdWidth) / 2f, this.thresholdLabelY), Game1.textColor);

        DrawButton(b, this.thresholdMinus.bounds, "-");
        DrawButton(b, this.thresholdPlus.bounds, "+");

        // Flat, aligned slider bar with crisp border and centered knob
        Rectangle track = this.thresholdTrack.bounds;
        b.Draw(Game1.staminaRect, new Rectangle(track.X - 2, track.Y - 2, track.Width + 4, track.Height + 4), new Color(92, 58, 33));
        b.Draw(Game1.staminaRect, track, new Color(224, 198, 158));

        double pct = (this.mod.Config.DrinksThreshold - ModConfig.MinDrinks) / (double)(ModConfig.MaxDrinks - ModConfig.MinDrinks);
        int fillWidth = Math.Max(0, (int)Math.Round(pct * track.Width));
        if (fillWidth > 0)
            b.Draw(Game1.staminaRect, new Rectangle(track.X, track.Y, fillWidth, track.Height), new Color(214, 128, 44));

        int knobWidth = 22;
        int knobHeight = track.Height + 10;
        int knobX = track.X + (int)Math.Round(pct * Math.Max(0, track.Width - knobWidth));
        int knobY = track.Y - 5;
        b.Draw(Game1.staminaRect, new Rectangle(knobX - 2, knobY - 2, knobWidth + 4, knobHeight + 4), new Color(72, 42, 20));
        b.Draw(Game1.staminaRect, new Rectangle(knobX, knobY, knobWidth, knobHeight), new Color(240, 180, 68));

        DrawButton(b, this.alcoholFirstToggle.bounds, "Alcoholic Drinks First in Shops: " + (this.mod.Config.AlcoholFirstInShops ? "ON" : "OFF"));
        b.DrawString(Game1.smallFont, "Heart Attack Mode is disabled by default. Applies once per in-game day.", new Vector2(this.left, this.footerY), Game1.textColor);

        base.draw(b);
        this.drawMouse(b);
    }

    private static void DrawButton(SpriteBatch b, Rectangle bounds, string label)
    {
        IClickableMenu.drawTextureBox(b, bounds.X, bounds.Y, bounds.Width, bounds.Height, Color.White);
        Vector2 size = Game1.smallFont.MeasureString(label);
        b.DrawString(Game1.smallFont, label, new Vector2(bounds.Center.X - size.X / 2f, bounds.Center.Y - size.Y / 2f), Game1.textColor);
    }
}
