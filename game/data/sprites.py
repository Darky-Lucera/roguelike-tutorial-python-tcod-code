from __future__ import annotations

# Entity sprites
PLAYER  = "@"
ORC     = "o"
TROLL   = "T"
OGRE    = "O"
GHOUL   = "g"  # Part-18. Exercise 2: New monster: Ghoul
ARCHER  = "a"
GRAKH   = "G"

CORPSE  = "%"
CHEST   = "$" # Part-5. Exercise 3: Passive blocking entities

# Map sprites
UNKNOWN = "?"
UNSEEN  = " "
FLOOR   = " "
WALL    = "#"
WATER   = "~" # Part-2. Exercise 3: Add a new tile type

# Items
HEALTH_POTION = "!"
BACKPACK_SCROLL = "?"  # Part-10. Exercise 2: Backpack growing scroll

CONFUSION_SCROLL = "~"
FIREBALL_SCROLL  = "~"
LIGHTNING_SCROLL = "~"
MAPPING_SCROLL   = "~"  # Part-11. Exercise 1: Scroll of mapping
DRAIN_SCROLL     = "~"  # Part-11. Exercise 2: Drain scroll
TELEPORT_SCROLL  = "~"  # Part-11. Exercise 3: Teleport scroll

DURUM = "&"

# Equipment sprites
DAGGER        = "/"
SWORD         = "/"
LEATHER_ARMOR = "["
CHAIN_MAIL    = "["
BOW           = "}"

# Projectile sprites
FIREBALL  = "*"
CONFUSION = "."

# Projectile sprites, by direction of travel
PROJECTILE_HORIZONTAL = "-"
PROJECTILE_VERTICAL   = "|"
PROJECTILE_RISING     = "/"
PROJECTILE_FALLING    = "\\"

# Stairs
DOWN_STAIRS = ">"
UP_STAIRS   = "<"
