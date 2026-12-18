from __future__ import annotations

from game.data import colors, sprites
from game.entities.components.ai import HostileEnemy
from game.entities.components.consumable import (
    HealingConsumable,
    TreasureConsumable,
)
from game.entities.components.fighter import Fighter
from game.entities.components.inventory import Inventory
from game.entities.entity import Actor, Item

player = Actor(
    char            = sprites.PLAYER,
    color           = colors.PLAYER,
    name            = "Player",
    ai              = None,  # player is controlled by the keyboard
    fighter         = Fighter(hp=30.0, defense=2.0, attack=6.0),
    inventory       = Inventory(capacity=8),
)

orc = Actor(
    char            = sprites.ORC,
    color           = colors.ORC,
    name            = "Orc",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=18.0, defense=1.0, attack=4.0),
    inventory       = Inventory(capacity=0),
)

troll = Actor(
    char            = sprites.TROLL,
    color           = colors.TROLL,
    name            = "Troll",
    ai              = HostileEnemy(),
    # Part-7. Exercise 3: Flee behavior
    fighter         = Fighter(hp=12.0, defense=0.0, attack=3.0, flee_threshold=0.6),
    inventory       = Inventory(capacity=0),
)

# Part-5. Exercise 2: Weighted monster table
monster_chances = [
    (orc,   25),
    (troll, 75),
]

# Items
health_potion = Item(
    char       = sprites.HEALTH_POTION,
    color      = colors.HEALTH_POTION,
    name       = "Health Potion",
    consumable = HealingConsumable(fraction=0.5),
)

chest = Item(
    char       = sprites.CHEST,
    color      = colors.CHEST,
    name       = "Chest",
    # Part-9. Exercise 1: Chests with surprises
    consumable = TreasureConsumable(
        min_value   = 5,
        max_value   = 20,
        trap_chance = 0.1,
        trap_damage = 5.0,
    ),
)

item_chances = [
    (health_potion, 40),
    (chest,         60),
]
