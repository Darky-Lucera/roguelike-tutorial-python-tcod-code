from __future__ import annotations

from typing import TYPE_CHECKING

from game.data import colors, config, keys, sprites
from game.entities.components.ai import ArcherEnemy, HostileEnemy
from game.entities.components.consumable import (
    BackpackConsumable,  # Part-10. Exercise 2: Backpack growing scroll
    ConfusionConsumable,
    DrainConsumable,  # Part-11. Exercise 2: Drain scroll
    FireballDamageConsumable,
    HealingConsumable,
    LightningDamageConsumable,
    MappingConsumable,  # Part-11. Exercise 1: Scroll of mapping
    TeleportConsumable,  # Part-11. Exercise 3: Teleport scroll
    TreasureConsumable,
)
from game.entities.components.equipment import Equipment
from game.entities.components.equippable import Equippable
from game.entities.components.fighter import Fighter
from game.entities.components.inventory import Inventory
from game.entities.components.level import Level
from game.entities.entity import (
    Actor,
    Item,
    Stairs,
    StairsDirection,
)
from game.entities.equipment_type import EquipmentType

if TYPE_CHECKING:
    from game.engine import Engine

player = Actor(
    char            = sprites.PLAYER,
    color           = colors.PLAYER,
    name            = "Player",
    ai              = None,  # player is controlled by the keyboard
    fighter         = Fighter(hp=30.0, defense=2.0, strength=6.0, dexterity=2.0),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=8, max_capacity=16),
    level           = Level(level_up_base=config.DEFAULT_LEVEL_UP_BASE),
    equipment       = Equipment(),
)

orc = Actor(
    char            = sprites.ORC,
    color           = colors.ORC,
    name            = "Orc",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=18.0, defense=1.0, strength=4.0),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=54),
    equipment       = Equipment(),
)

troll = Actor(
    char            = sprites.TROLL,
    color           = colors.TROLL,
    name            = "Troll",
    ai              = HostileEnemy(),
    # Part-7. Exercise 3: Flee behavior
    fighter         = Fighter(
        hp             = 12.0,
        defense        = 0.0,
        strength       = 3.0,
        flee_threshold = 0.6,
        regeneration   = 1.0,  # Part-18. Exercise 3: The regenerating troll
    ),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=36),
    equipment       = Equipment(),
)

# Part-18. Exercise 2: New monster: Ghoul
ghoul = Actor(
    char            = sprites.GHOUL,
    color           = colors.GHOUL,
    name            = "Ghoul",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=14.0, defense=0.0, strength=5.0, lifesteal=0.75),
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=75),
    equipment       = Equipment(),
)

ogre = Actor(
    char            = sprites.OGRE,
    color           = colors.OGRE,
    name            = "Ogre",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=40.0, defense=2.0, strength=9.0),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=100),
    equipment       = Equipment(),
)

# Items
health_potion = Item(
    char       = sprites.HEALTH_POTION,
    color      = colors.HEALTH_POTION,
    name       = "Health Potion",
    consumable = HealingConsumable(fraction=0.5),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.HEALTH_POTION,         # Part-10. Exercise 4: Item hotkey constants and key_label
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
    # Part-10. Exercise 3: Persistent item keys
    key        = None,
)

# Part-10. Exercise 2: Backpack growing scroll
backpack_scroll = Item(
    char       = sprites.BACKPACK_SCROLL,
    color      = colors.BACKPACK_SCROLL,
    name       = "Backpack Growing Scroll",
    consumable = BackpackConsumable(amount=4),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.BACKPACK_SCROLL,       # Part-10. Exercise 4: Item hotkey constants and key_label
)

confusion_scroll = Item(
    char       = sprites.CONFUSION_SCROLL,
    color      = colors.CONFUSION_SCROLL,
    name       = "Confusion Scroll",
    consumable = ConfusionConsumable(number_of_turns=10),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.CONFUSION_SCROLL,      # Part-10. Exercise 4: Item hotkey constants and key_label
)

fireball_scroll = Item(
    char       = sprites.FIREBALL_SCROLL,
    color      = colors.FIREBALL_SCROLL,
    name       = "Fireball Scroll",
    consumable = FireballDamageConsumable(damage=20.0, radius=3),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.FIREBALL_SCROLL,       # Part-10. Exercise 4: Item hotkey constants and key_label
)

lightning_scroll = Item(
    char       = sprites.LIGHTNING_SCROLL,
    color      = colors.LIGHTNING_SCROLL,
    name       = "Lightning Scroll",
    consumable = LightningDamageConsumable(damage=30.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.LIGHTNING_SCROLL,      # Part-10. Exercise 4: Item hotkey constants and key_label
)


# Part-11. Exercise 1: Scroll of mapping
mapping_scroll = Item(
    char       = sprites.MAPPING_SCROLL,
    color      = colors.MAPPING_SCROLL,
    name       = "Mapping Scroll",
    consumable = MappingConsumable(),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.MAPPING_SCROLL,       # Part-10. Exercise 4: Item hotkey constants and key_label
)

# Part-11. Exercise 2: Drain scroll
drain_scroll = Item(
    char       = sprites.DRAIN_SCROLL,
    color      = colors.DRAIN_SCROLL,
    name       = "Drain Scroll",
    consumable = DrainConsumable(damage=20.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.DRAIN_SCROLL,         # Part-10. Exercise 4: Item hotkey constants and key_label
)

# Part-11. Exercise 3: Teleport scroll
teleport_scroll = Item(
    char       = sprites.TELEPORT_SCROLL,
    color      = colors.TELEPORT_SCROLL,
    name       = "Teleport Scroll",
    consumable = TeleportConsumable(),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.TELEPORT_SCROLL,      # Part-10. Exercise 4: Item hotkey constants and key_label
)

# Weapons and armor
dagger = Item(
    char       = sprites.DAGGER,
    color      = colors.DAGGER,
    name       = "Dagger",
    equippable = Equippable(equipment_type=EquipmentType.WEAPON, attack_bonus=2.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.DAGGER,
)

sword = Item(
    char       = sprites.SWORD,
    color      = colors.SWORD,
    name       = "Sword",
    equippable = Equippable(equipment_type=EquipmentType.WEAPON, attack_bonus=4.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.SWORD,
)

bow = Item(
    char       = sprites.BOW,
    color      = colors.BOW,
    name       = "Bow",
    equippable = Equippable(
        equipment_type  = EquipmentType.WEAPON,
        dexterity_bonus = 1.0,
        ranged          = True,
    ),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.BOW,
)

leather_armor = Item(
    char       = sprites.LEATHER_ARMOR,
    color      = colors.LEATHER_ARMOR,
    name       = "Leather Armor",
    equippable = Equippable(equipment_type=EquipmentType.ARMOR, defense_bonus=1.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.LEATHER_ARMOR,
)

chain_mail = Item(
    char       = sprites.CHAIN_MAIL,
    color      = colors.CHAIN_MAIL,
    name       = "Chain Mail",
    equippable = Equippable(equipment_type=EquipmentType.ARMOR, defense_bonus=3.0),
    # Part-10. Exercise 3: Persistent item keys
    key        = keys.CHAIN_MAIL,
)

# The archer carries a bow, so it is defined after the weapons
archer = Actor(
    char            = sprites.ARCHER,
    color           = colors.ARCHER,
    name            = "Archer",
    ai              = ArcherEnemy(),
    fighter         = Fighter(hp=10.0, defense=0.0, strength=2.0, dexterity=2.0),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=60),
    equipment       = Equipment(weapon=bow),
)

# Spawn weights by floor: (floor_minimum, weight), sorted by floor
monster_chances = {
    troll:  [(1, 80), (6, 50), (9, 40)],
    orc:    [(1, 10), (3, 20), (5, 40), (7, 60), (9, 80)],
    archer: [(4, 15), (7, 25)],
    ogre:   [(6, 15), (7, 30), (8, 45), (9, 60)],
    ghoul:  [(6,  5), (8, 15), (9, 30)],  # Part-18. Exercise 2: New monster: Ghoul
}

# Spawn weights by floor: (floor_minimum, weight), sorted by floor
item_chances = {
    health_potion:    [(1, 15)],
    chest:            [(1, 25)],
    confusion_scroll: [(2, 10)],
    mapping_scroll:   [(3, 10)],   # Part-11. Exercise 1: Scroll of mapping
    backpack_scroll:  [(3, 10)],   # Part-10. Exercise 2: Backpack growing scroll
    drain_scroll:     [(4, 10)],   # Part-11. Exercise 2: Drain scroll
    lightning_scroll: [(5, 15)],
    teleport_scroll:  [(6, 10)],   # Part-11. Exercise 3: Teleport scroll
    fireball_scroll:  [(7, 15)],
}

# Guaranteed equipment: each template spawns once per run,
# on a floor rolled from its (first_floor, last_floor) band
equipment_spawns = {
    dagger:        (1, 1),
    leather_armor: (2, 3),
    bow:           (3, 4),
    sword:         (4, 5),
    chain_mail:    (6, 7),
}

# pickle saves a function by its module and name, so on_pickup callbacks must
# be module-level functions: a lambda would make the game impossible to save
def win_game(engine: Engine) -> None:
    engine.won = True


durum = Item(
    char       = sprites.DURUM,
    color      = colors.DURUM,
    name       = "Durum",
    consumable = HealingConsumable(fraction=0.5),
    # Part-10. Exercise 3: Persistent item keys
    key        = None,
    on_pickup  = win_game,
)

# The boss lives only on the final floor, so it has no entry in monster_chances
grakh = Actor(
    char            = sprites.GRAKH,
    color           = colors.GRAKH,
    name            = "Grakh",
    ai              = HostileEnemy(),
    fighter         = Fighter(hp=150.0, defense=6.0, strength=13.0),
    # Part-10. Exercise 2: Backpack growing scroll
    inventory       = Inventory(capacity=0, max_capacity=0),
    level           = Level(xp_given=500),
    equipment       = Equipment(),
    drops           = [durum],
)

down_stairs = Stairs(
    char      = sprites.DOWN_STAIRS,
    color     = colors.DOWN_STAIRS,
    direction = StairsDirection.DOWN,
)

up_stairs = Stairs(
    char      = sprites.UP_STAIRS,
    color     = colors.UP_STAIRS,
    direction = StairsDirection.UP,
)
