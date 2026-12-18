from __future__ import annotations

import copy
import math
from collections.abc import Callable
from enum import Enum, auto
from typing import TYPE_CHECKING

from game.data import colors, sprites
from game.data.colors import Color
from game.entities.render_order import RenderOrder

if TYPE_CHECKING:
    import tcod.event

    from game.engine import Engine
    from game.entities.components.ai import BaseAI
    from game.entities.components.consumable import Consumable
    from game.entities.components.equipment import Equipment
    from game.entities.components.equippable import Equippable
    from game.entities.components.fighter import Fighter
    from game.entities.components.inventory import Inventory
    from game.entities.components.level import Level
    from game.map.game_map import GameMap
    from game.run_stats import RunStats


class Entity:
    """A generic object: player, enemy, item, etc."""
    owner: GameMap | Inventory | None

    def __init__(
        self,
        owner: GameMap | None     = None,
        x: int                    = 0,
        y: int                    = 0,
        char: str                 = sprites.UNKNOWN,
        color: Color              = colors.DEFAULT_FG,
        name: str                 = "<unnamed>",    # Part-2. Exercise 1: Add names to entities
        stays_visible: bool       = False,          # Part-4. Exercise 3: Remember a discovered marker
        blocks_movement: bool     = False,
        render_order: RenderOrder = RenderOrder.UNKNOWN,
    ) -> None:
        self.owner           = owner
        self.x               = x
        self.y               = y
        self.char            = char
        self.color           = color
        self.name            = name             # Part-2. Exercise 1: Add names to entities
        self.stays_visible   = stays_visible    # Part-4. Exercise 3: Remember a discovered marker
        self.blocks_movement = blocks_movement
        self.render_order    = render_order
        if owner is not None:
            owner.entities.append(self)

    def spawn(self, game_map: GameMap, x: int, y: int) -> Entity:
        """Create a deep copy of this entity and place it on the map."""
        clone = copy.deepcopy(self)
        clone.x     = x
        clone.y     = y
        clone.owner = game_map
        game_map.entities.append(clone)

        return clone

    def place(self, x: int, y: int, game_map: GameMap | None = None) -> None:
        from game.map.game_map import GameMap

        self.x = x
        self.y = y
        if game_map is not None:
            if isinstance(self.owner, GameMap):
                self.owner.entities.remove(self)

            self.owner = game_map
            game_map.entities.append(self)

    def set_position(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy

    def distance(self, x: int, y: int) -> float:
        return math.hypot(self.x - x, self.y - y)


class Actor(Entity):
    """An entity that can fight: has a Fighter component and optional AI."""

    def __init__(
        self,
        *,
        x: int            = 0,
        y: int            = 0,
        char: str         = sprites.UNKNOWN,
        color: Color      = colors.DEFAULT_FG,
        name: str         = "<unnamed>",
        ai: BaseAI | None = None,
        fighter: Fighter,
        inventory: Inventory,
        level: Level,
        equipment: Equipment,
        drops: list[Item] | None = None,
    ) -> None:
        super().__init__(
            x               = x,
            y               = y,
            char            = char,
            color           = color,
            name            = name,
            blocks_movement = True,
            render_order    = RenderOrder.ACTOR,
        )
        self.fighter = fighter
        self.fighter.entity = self

        self.inventory = inventory
        self.inventory.entity = self

        self.level = level
        self.level.entity = self

        self.equipment = equipment
        self.equipment.entity = self

        self.ai = ai
        if self.ai is not None:
            self.ai.entity = self

        self.drops = drops if drops is not None else []

        self.run_stats: RunStats | None = None

    @property
    def is_alive(self) -> bool:
        return self.fighter.hp > 0


class Item(Entity):

    def __init__(
        self,
        *,
        x: int       = 0,
        y: int       = 0,
        char: str    = sprites.UNKNOWN,
        color: Color = colors.DEFAULT_FG,
        name: str    = "<unnamed>",
        consumable: Consumable | None = None,
        equippable: Equippable | None = None,
        # Part-10. Exercise 3: Persistent item keys
        key: tcod.event.KeySym | None,
        on_pickup: Callable[[Engine], None] | None = None,
    ) -> None:
        super().__init__(
            x               = x,
            y               = y,
            char            = char,
            color           = color,
            name            = name,
            blocks_movement = False,
            render_order    = RenderOrder.ITEM,
        )
        self.consumable = consumable
        if self.consumable:
            self.consumable.entity = self

        self.equippable = equippable
        if self.equippable:
            self.equippable.entity = self

        # Part-10. Exercise 3: Persistent item keys
        self.key = key

        self.on_pickup = on_pickup


class StairsDirection(Enum):
    UP   = auto()
    DOWN = auto()


class Stairs(Entity):
    def __init__(
        self,
        *,
        direction: StairsDirection,
        x: int       = 0,
        y: int       = 0,
        char: str    = sprites.UNKNOWN,
        color: Color = colors.DEFAULT_FG,
        name: str    = "Stairs",
    ) -> None:
        super().__init__(
            x               = x,
            y               = y,
            char            = char,
            color           = color,
            name            = name,
            blocks_movement = False,
            stays_visible   = True,
            render_order    = RenderOrder.ITEM,
        )
        self.direction = direction
