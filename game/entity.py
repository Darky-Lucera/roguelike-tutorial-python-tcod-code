from __future__ import annotations

import copy
from typing import TYPE_CHECKING

from game.data import colors, sprites
from game.data.colors import Color

if TYPE_CHECKING:
    from game.components.ai import BaseAI
    from game.map.game_map import GameMap


class Entity:
    """A generic object: player, enemy, item, etc."""

    def __init__(
        self,
        x: int                = 0,
        y: int                = 0,
        char: str             = sprites.UNKNOWN,
        color: Color          = colors.DEFAULT_FG,
        name: str             = "<unnamed>",    # Part-2. Exercise 1: Add names to entities
        stays_visible: bool   = False,          # Part-4. Exercise 3: Remember a discovered marker
        blocks_movement: bool = False,
        ai: BaseAI | None     = None,
    ) -> None:
        self.x               = x
        self.y               = y
        self.char            = char
        self.color           = color
        self.name            = name             # Part-2. Exercise 1: Add names to entities
        self.stays_visible   = stays_visible    # Part-4. Exercise 3: Remember a discovered marker
        self.blocks_movement = blocks_movement
        self.ai              = ai

    def spawn(self, game_map: GameMap, x: int, y: int) -> Entity:
        """Create a deep copy of this entity and place it on the map."""
        clone = copy.deepcopy(self)
        clone.x = x
        clone.y = y
        game_map.entities.append(clone)

        return clone

    def set_position(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy
