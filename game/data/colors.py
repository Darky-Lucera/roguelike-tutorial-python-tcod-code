from __future__ import annotations

from typing import NamedTuple


class Color(NamedTuple):
    r: int
    g: int
    b: int

    def scale(self, factor: float) -> Color:
        f = max(0.0, min(1.0, factor))
        aux_r = round(self.r * f)
        aux_g = round(self.g * f)
        aux_b = round(self.b * f)

        return Color(aux_r, aux_g, aux_b)

    @property
    def grey(self) -> Color:
        grey = round(0.299  * self.r + 0.587  * self.g + 0.114  * self.b)
        return Color(grey, grey, grey)


# Generic colors
DEFAULT_FG          = Color(255, 255, 255)
WHITE               = Color(255, 255, 255)
BLACK               = Color(  0,   0,   0)

# Entity colors
PLAYER              = Color(255, 255, 255)
ORC                 = Color( 63, 127,  63)
TROLL               = Color(  0, 127,   0)
OGRE                = Color(130, 110,  70)
ARCHER              = Color(191, 127,  63)
GHOUL               = Color(127, 191, 127)  # Part-18. Exercise 2: New monster: Ghoul
GRAKH               = Color(160,  32,  32)

CORPSE              = Color(191,   0,   0)
LOOT                = Color(220, 170,  80)
FINAL_FLOOR_WARNING = Color(255, 128,  64)  # Part-19. Exercise 1: Final floor warning

# Stairs colors
DOWN_STAIRS         = Color(255, 255, 100)
UP_STAIRS           = Color(200, 200, 255)

# Item colors
HEALTH_POTION       = Color(127,   0, 255)
BACKPACK_SCROLL     = Color(255, 224, 160)  # Part-10. Exercise 2: Backpack growing scroll
CHEST               = Color(180, 128,  40)  # Part-5. Exercise 3: Passive blocking entities
DURUM               = Color(220, 170,  80)

CONFUSION_SCROLL    = Color(207,  63, 255)
FIREBALL_SCROLL     = Color(255,   0,   0)
LIGHTNING_SCROLL    = Color(255, 255,   0)
MAPPING_SCROLL      = Color(127, 191, 255)  # Part-11. Exercise 1: Scroll of mapping
DRAIN_SCROLL        = Color(127, 255,  63)  # Part-11. Exercise 2: Drain scroll
TELEPORT_SCROLL     = Color(255,  63, 191)  # Part-11. Exercise 3: Teleport scroll

# Equipment colors
DAGGER              = Color(  0, 191, 255)
SWORD               = Color(  0, 191, 255)
LEATHER_ARMOR       = Color(139,  69,  19)
CHAIN_MAIL          = Color(139,  69,  19)
BOW                 = Color(160, 110,  60)

# Animation colors
LIGHTNING_BOLT       = Color(255, 255,   0)
LIGHTNING_FLASH      = Color(255, 255, 160)
FIREBALL_PROJECTILE  = Color(255, 160,   0)
FIREBALL_EXPLOSION   = Color(255,  96,   0)
CONFUSION_PROJECTILE = Color(207,  63, 255)
CONFUSION_FLASH      = Color(223, 127, 255)
PLAYER_ATTACK_FLASH  = Color(224, 224, 224)
ENEMY_ATTACK_FLASH   = Color(255,  64,  64)
ARROW                = Color(224, 224, 224)

# Map colors: unseen
UNSEEN_FG           = Color(255, 255, 255)
UNSEEN_BG           = Color(  0,   0,   0)

# Map colors: floor
FLOOR_FG            = Color(255, 255, 255)
FLOOR_OUT_OF_FOV    = Color( 35,  35,  90)
FLOOR_IN_FOV        = Color(190, 170,  80)

# Map colors: wall
WALL_FG_OUT_OF_FOV  = Color( 80,  80, 120)
WALL_BG_OUT_OF_FOV  = Color(  0,   0,  70)
WALL_FG_IN_FOV      = Color(220, 210, 170)
WALL_BG_IN_FOV      = Color(110,  95,  60)

# Part-2. Exercise 3: Add a new tile type
# Map colors: water
WATER_FG_OUT_OF_FOV = Color( 64, 255, 255)
WATER_BG_OUT_OF_FOV = Color(  0,   0, 180)
WATER_FG_IN_FOV     = Color(180, 255, 255)
WATER_BG_IN_FOV     = Color( 20,  90, 220)

# Combat message colors
PLAYER_ATTACK       = Color(224, 224, 224)
ENEMY_ATTACK        = Color(255, 192, 192)
PLAYER_DEATH        = Color(255,  48,  48)
ENEMY_DEATH         = Color(255, 160,  48)
BLOCKED             = Color(160, 168, 184)
ENEMY_FLEE          = Color(192, 224, 112)
HEALTH_RECOVERED    = Color(  0, 255,   0)
LEVEL_UP            = Color(0xFF, 0xFF, 0x00)

# Stairs message colors
DESCEND             = Color(0x9F, 0x3F, 0xFF)
ASCEND              = Color(0x9F, 0x9F, 0xFF)

# UI colors
HUD_BG              = Color( 15,  15,  63)
WELCOME_TEXT        = Color( 32, 160, 255)
ACHIEVEMENT         = Color(224, 160, 255)  # Part-20. Exercise 4: Achievements
BAR_TEXT            = WHITE
BAR_TEXT_DARK       = BLACK
HP_BAR_FILLED       = Color(  0,  96,   0)
HP_BAR_EMPTY        = Color( 64,  16,  16)
GOLD                = Color(255, 215,   0)
FLOOR               = Color(0x00, 0xD7, 0xFF)
INVALID             = Color(255, 255,   0)
HELP_HINT           = Color(112, 112, 160)

# Targeting colors
NEEDS_TARGET          = Color(63, 255, 255)
STATUS_EFFECT_APPLIED = Color(63, 255, 63)
FIREBALL_AOE          = Color(255, 0, 0)

# Inventory overlay colors
INVENTORY_MENU_TITLE = Color(255, 245, 160)
INVENTORY_MENU_TEXT  = Color(232, 255, 255)
INVENTORY_MENU_DIM   = Color(168, 216, 216)
INVENTORY_MENU_KEY   = BLACK

INVENTORY_USE_FG     = Color( 80, 255, 184)
INVENTORY_USE_BG     = Color(  5,  36,  30)
INVENTORY_USE_ACCENT = Color( 32, 168, 112)
INVENTORY_USE_ROW_BG = Color( 10,  58,  44)

INVENTORY_DROP_FG     = Color(224, 128, 255)
INVENTORY_DROP_BG     = Color( 38,  14,  58)
INVENTORY_DROP_ACCENT = Color(160,  80, 232)
INVENTORY_DROP_ROW_BG = Color( 58,  22,  82)

# Game over screen colors
GAME_OVER_FRAME     = Color(255,  72,  72)
GAME_OVER_PANEL_BG  = Color( 38,   5,   8)
GAME_OVER_TITLE     = Color(255, 192, 160)
GAME_OVER_TEXT      = Color(255, 232, 224)
GAME_OVER_DIM       = Color(216, 144, 144)
GAME_OVER_ACCENT    = Color(160,  32,  32)  # Part-13. Exercise 1: Return to main menu on death
GAME_OVER_ROW_BG    = Color( 64,  12,  16)
GAME_OVER_KILL_BAR  = Color(112,  26,  34)
NEW_RECORD          = Color(255, 215,  96)  # Part-20. Exercise 3: New records

# Victory screen colors
VICTORY_FRAME       = Color(255, 210,  80)
VICTORY_PANEL_BG    = Color( 36,  28,   4)
VICTORY_ROW_BG      = Color( 64,  50,  10)
VICTORY_KILL_BAR    = Color(112,  88,  18)

# Part-8. Exercise 1: Colored HP bar
HP_BAR_HEALTHY_FILLED  = Color( 32, 160,  64)
HP_BAR_HEALTHY_EMPTY   = Color( 16,  48,  24)
HP_BAR_INJURED_FILLED  = Color(216, 168,  32)
HP_BAR_INJURED_EMPTY   = Color( 58,  42,   8)
HP_BAR_CRITICAL_FILLED = Color(200,  48,  48)
HP_BAR_CRITICAL_EMPTY  = Color( 58,  16,  16)

# Main menu colors
MENU_TITLE             = Color(255, 255, 63)
MENU_TEXT              = WHITE
MENU_TEXT_DISABLED     = Color(128, 128, 128)
MENU_BG                = Color(  0,   0,   0)
MENU_ACCENT            = Color(192, 168,  32)
MENU_ROW_BG            = Color( 34,  30,  12)
MENU_DIM               = Color(184, 176, 112)

# Popup colors
POPUP_FRAME = Color(255, 245, 160)
POPUP_BG    = Color( 14,  18,  26)
POPUP_TITLE = Color(255, 245, 160)
POPUP_TEXT  = Color(232, 240, 255)
POPUP_DIM   = Color(160, 176, 200)

# Level-up menu colors
LEVEL_UP_MENU_FRAME    = Color( 32, 255, 255)
LEVEL_UP_MENU_BG       = Color(  6,  34,  42)
LEVEL_UP_MENU_ACCENT   = Color( 32, 160, 160)
LEVEL_UP_MENU_ROW_BG   = Color( 10,  54,  64)
LEVEL_UP_MENU_TITLE    = Color(255, 245, 160)
LEVEL_UP_MENU_CONGRATS = Color(255, 215,  96)
LEVEL_UP_MENU_TEXT     = Color(232, 255, 255)
LEVEL_UP_MENU_DIM      = Color(168, 216, 216)
LEVEL_UP_MENU_BONUS    = Color(128, 255, 208)
LEVEL_UP_MENU_KEY      = BLACK

# Part-17. Exercise 1: XP display
XP_BAR_LOW_FILLED  = Color(0x70, 0x30, 0xC8)
XP_BAR_LOW_EMPTY   = Color(0x30, 0x10, 0x54)
XP_BAR_MID_FILLED  = Color(0x20, 0x60, 0xC0)
XP_BAR_MID_EMPTY   = Color(0x0C, 0x28, 0x60)
XP_BAR_HIGH_FILLED = LEVEL_UP
XP_BAR_HIGH_EMPTY  = Color(0x58, 0x48, 0x08)
