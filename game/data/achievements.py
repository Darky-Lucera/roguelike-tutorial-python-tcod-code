# Part-20. Exercise 4: Achievements
from __future__ import annotations

from typing import NamedTuple


class Achievement(NamedTuple):
    title: str
    monster: str
    kills: int
    description: str


ACHIEVEMENTS = [
    Achievement("Orc Slayer",   "Orc",   20, "kill 20 orcs"),
    Achievement("Troll Hunter", "Troll", 10, "kill 10 trolls"),
    Achievement("Ghoul Warden", "Ghoul",  5, "kill 5 ghouls"),
    Achievement("Ogre Breaker", "Ogre",   5, "kill 5 ogres"),
    Achievement("Kingslayer",   "Grakh",  1, "defeat Grakh"),
]
