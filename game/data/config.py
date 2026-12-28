from __future__ import annotations

import sys
from pathlib import Path

from tcod.cffi import ffi, lib

# Paths
_ROOT      = Path(__file__).parent.parent.parent

# Part-29. Exercise 4: The player's data folder
def _user_dir() -> Path:
    """Return the folder for the files the player writes."""
    if not getattr(sys, "frozen", False):
        return _ROOT

    path = lib.SDL_GetPrefPath(b"Roguelike Tutorial", b"roguelike")
    if path == ffi.NULL:
        return Path(sys.executable).parent

    try:
        return Path(ffi.string(path).decode("utf-8"))

    finally:
        lib.SDL_free(path)


_USER_DIR = _user_dir()

RES_DIR    = _ROOT / "res"
SAVE_DIR   = _USER_DIR / "savegames"
SAVE_PATH  = SAVE_DIR / "savegame.sav"
MORGUE_DIR = SAVE_DIR / "morgue"
KEYS_PATH  = _USER_DIR / "keys.toml"
LOG_PATH   = SAVE_DIR / "game.log"  # Part-29. Exercise 3: A log file
ZOOM_PATH  = SAVE_DIR / "zoom.txt"  # Part-22. Exercise 1: Remember the zoom
GRAVEYARD_PATH = SAVE_DIR / "graveyard.json"  # Part-20. Exercise 1: Graveyard

# Screen / window
SCREEN_WIDTH  = 80  # the smallest console: a larger window shows more tiles
SCREEN_HEIGHT = 50
TITLE         = "Roguelike Tutorial"
VERSION       = "0.1.0"
APP_ID        = "com.tutorial.roguelike"
ZOOM_STEP     = 0.25
ZOOM_MIN      = 0.75

# HUD layout
HUD_HEIGHT     = 6
BAR_WIDTH      = 24
XP_LEVEL_WIDTH = 4  # Part-17. Exercise 1: XP display

# Part-21. Exercise 1: Scroll margins
SCROLL_MARGIN = 10  # at least FOV_RADIUS, so that everything the player sees is on screen

# Map generation
FIRST_FLOOR_WIDTH     = 60
FIRST_FLOOR_HEIGHT    = 30
FLOOR_GROWTH          = 1.1  # each floor is 10% wider and 10% taller
ROOM_MIN_SIZE         = 7
ROOM_MAX_SIZE         = 12

# Final floor
FINAL_FLOOR        = 10
FINAL_FLOOR_WIDTH  = 80
FINAL_FLOOR_HEIGHT = 44
BOSS_ROOM_WIDTH    = 24
BOSS_ROOM_HEIGHT   = 14

# Morgue file
MORGUE_LAST_MESSAGES = 10

# Part-20. Exercise 2: Hall of fame
HALL_OF_FAME_SIZE = 5

# Limits by floor: (floor_minimum, value), sorted by floor
MAX_ROOMS_BY_FLOOR    = [(1, 6), (2, 8), (3, 10), (5, 12), (7, 14), (9, 16)]
MIN_MONSTERS_BY_FLOOR = [(1, 0)]
MAX_MONSTERS_BY_FLOOR = [(1, 2), (3, 3), (5, 4), (7, 6)]
MIN_ITEMS_BY_FLOOR    = [(1, 0)]
MAX_ITEMS_BY_FLOOR    = [(1, 1), (7, 2)]

# Field of view
FOV_RADIUS = 10  # Part-4. Exercise 1: Variable torch radius

# Part-4. Exercise 4: Fading memory
FADING_MEMORY   = False
MEMORY_DURATION = 10

# Part-26. Exercise 1: Light beyond the radius
SPELL_LIGHT_RADIUS = 6

# Animations
FRAME_TIME               = 1 / 60  # seconds between frames while animating
PROJECTILE_SPEED         = 20.0    # tiles per second
PROJECTILE_MAX_DURATION  = 0.33    # seconds
FLASH_DURATION           = 0.15    # seconds
ANIMATION_STAGGER        = 0.05    # seconds between the starts of two animations
ANIMATION_DURATION_SCALE = 1.0     # 0.0 resolves every animation at once

# Part-27. Exercise 2: One enemy at a time
ONE_ENEMY_AT_A_TIME      = False   # True plays each monster's animations before the next one acts

# Combat
DEFAULT_CRITICAL_CHANCE     = 0.1
DEFAULT_CRITICAL_MULTIPLIER = 2.0

# Level / XP
DEFAULT_LEVEL_UP_BASE   = 200
DEFAULT_LEVEL_UP_FACTOR = 100

# Stat bonuses on level-up
LEVEL_STAT_HP        = 20.0
LEVEL_STAT_STRENGTH  = 1.0
LEVEL_STAT_DEFENSE   = 1.0
LEVEL_STAT_DEXTERITY = 1.0

# Part-17. Exercise 2: XP from exploration
EXPLORATION_MILESTONES = (0.25, 0.50, 0.75, 1.00)
EXPLORATION_MESSAGES = (
    "You have explored 25% of this floor. You gain {xp} XP.",
    "You have explored half of this floor. You gain {xp} XP.",
    "You have explored 75% of this floor. You gain {xp} XP.",
    "You have fully explored this floor! You gain {xp} XP.",
)
EXPLORATION_XP_BASE  = 13
EXPLORATION_XP_TIER  = 8
DESCENT_XP_PER_FLOOR = 50
