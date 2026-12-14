from __future__ import annotations

from game.data import colors, sprites
from game.entities.components.ai import HostileEnemy
from game.entities.components.fighter import Fighter
from game.entities.entity import Actor, Entity
from game.entities.render_order import RenderOrder

player = Actor(
    char            = sprites.PLAYER,
    color           = colors.PLAYER,
    name            = "Player",
    ai              = None,  # player is controlled by the keyboard
    fighter         = Fighter(hp=30.0, defense=2.0, attack=6.0),
)

orc = Actor(
    char            = sprites.ORC,
    color           = colors.ORC,
    name            = "Orc",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=18.0, defense=1.0, attack=4.0),
)

troll = Actor(
    char            = sprites.TROLL,
    color           = colors.TROLL,
    name            = "Troll",
    ai              = HostileEnemy(),
    # Part-7. Exercise 3: Flee behavior
    fighter         = Fighter(hp=12.0, defense=0.0, attack=3.0, flee_threshold=0.6),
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
    render_order    = RenderOrder.ITEM,
)
