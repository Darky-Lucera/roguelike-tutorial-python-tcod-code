from __future__ import annotations

from game.data import colors, sprites
from game.entity import Entity

player = Entity(
    char            = sprites.PLAYER,
    color           = colors.PLAYER,
    name            = "Player",
    blocks_movement = True,
)

orc = Entity(
    char            = sprites.ORC,
    color           = colors.ORC,
    name            = "Orc",
    blocks_movement = True,
)

troll = Entity(
    char            = sprites.TROLL,
    color           = colors.TROLL,
    name            = "Troll",
    blocks_movement = True,
)

# Part-5. Exercise 2: Weighted monster table
monster_chances = [
    (orc,   25),
    (troll, 75),
]

# Part-5. Exercise 3: Passive blocking entities
chest = Entity(
    char            = sprites.CHEST,
    color           = colors.CHEST,
    name            = "Chest",
    blocks_movement = True,
)
