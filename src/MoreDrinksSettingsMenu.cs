using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using StardewValley;
using StardewValley.Menus;

namespace BentleyPlayz.MoreDrinks;

internal sealed class MoreDrinksSettingsMenu : IClickableMenu
{
    private const int ButtonHeight = 48;
    private const int SliderKnobSourceX = 294;
    private const int SliderKnobSourceY = 502;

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
        : base(0, 0, 760, 420, showUpperRightCloseButton: true)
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
        this.width = Math.Min(900, Math.Max(300, Game1.uiViewport.Width - 32));
        this.height = Math.Min(520, Math.Max(360, Game1.uiViewport.Height - 24));
        Vector2 pos = Utility.getTopLeftPositionForCenteringOnScreen(this.width, this.height);
        this.xPositionOnScreen = (int)pos.X;
        this.yPositionOnScreen = (int)pos.Y;
        this.left = this.xPositionOnScreen + 28;
        this.contentWidth = Math.Max(140, this.width - 56);

        this.titleY = this.yPositionOnScreen + 24;
        this.descriptionY = this.titleY + 48;
        this.heartY = this.descriptionY + 52;
        this.thresholdLabelY = this.heartY + 72;
        this.alcoholY = this.thresholdLabelY + 92;
        this.footerY = this.alcoholY + 68;

        this.heartAttackToggle.bounds = new Rectangle(this.left, this.heartY, this.contentWidth, ButtonHeight);
        int controlWidth = Math.Max(40, Math.Min(48, this.contentWidth / 6));
        int trackWidth = Math.Max(40, this.contentWidth - (controlWidth + 10) * 2);
        this.thresholdMinus.bounds = new Rectangle(this.left, this.thresholdLabelY + 26, controlWidth, 42);
        this.thresholdTrack.bounds = new Rectangle(this.left + controlWidth + 10, this.thresholdLabelY + 36, trackWidth, 22);
        this.thresholdPlus.bounds = new Rectangle(this.left + this.contentWidth - controlWidth, this.thresholdLabelY + 26, controlWidth, 42);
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

        IClickableMenu.drawTextureBox(b, this.thresholdMinus.bounds.X, this.thresholdMinus.bounds.Y, this.thresholdMinus.bounds.Width, this.thresholdMinus.bounds.Height, Color.White);
        IClickableMenu.drawTextureBox(b, this.thresholdPlus.bounds.X, this.thresholdPlus.bounds.Y, this.thresholdPlus.bounds.Width, this.thresholdPlus.bounds.Height, Color.White);
        b.DrawString(Game1.dialogueFont, "-", new Vector2(this.thresholdMinus.bounds.X + 14, this.thresholdMinus.bounds.Y + 2), Game1.textColor);
        b.DrawString(Game1.dialogueFont, "+", new Vector2(this.thresholdPlus.bounds.X + 12, this.thresholdPlus.bounds.Y + 2), Game1.textColor);

        Rectangle track = this.thresholdTrack.bounds;
        IClickableMenu.drawTextureBox(b, track.X, track.Y - 5, track.Width, track.Height + 10, Color.White);
        int knobX = track.X + (int)Math.Round((this.mod.Config.DrinksThreshold - ModConfig.MinDrinks)
            / (double)(ModConfig.MaxDrinks - ModConfig.MinDrinks) * Math.Max(0, track.Width - 1));
        b.Draw(Game1.mouseCursors, new Rectangle(knobX - 8, track.Y - 7, 16, track.Height + 14), new Rectangle(SliderKnobSourceX, SliderKnobSourceY, 8, 8), Color.White);

        DrawButton(b, this.alcoholFirstToggle.bounds, "Alcoholic Drinks First in Shops: " + (this.mod.Config.AlcoholFirstInShops ? "ON" : "OFF"));
        b.DrawString(Game1.smallFont, "Heart Attack Mode is disabled by default. The drink limit applies once per in-game day.", new Vector2(this.left, this.footerY), Game1.textColor);

        base.draw(b);
        this.drawMouse(b);
    }

    private static void DrawButton(SpriteBatch b, Rectangle bounds, string label)
    {
        IClickableMenu.drawTextureBox(b, bounds.X, bounds.Y, bounds.Width, bounds.Height, Color.White);
        float textWidth = Game1.smallFont.MeasureString(label).X;
        b.DrawString(Game1.smallFont, label, new Vector2(bounds.Center.X - textWidth / 2f, bounds.Y + (ButtonHeight - Game1.smallFont.LineSpacing) / 2f), Game1.textColor);
    }
}
