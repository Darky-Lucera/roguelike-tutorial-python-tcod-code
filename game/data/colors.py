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

# Entity colors
PLAYER              = Color(255, 255, 255)
ORC                 = Color( 63, 127,  63)
TROLL               = Color(  0, 127,   0)

CORPSE              = Color(191,   0,   0)
CHEST               = Color(180, 128,  40)  # Part-5. Exercise 3: Passive blocking entities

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
