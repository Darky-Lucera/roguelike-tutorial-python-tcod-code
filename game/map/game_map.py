from __future__ import annotations

import math
from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING

import numpy as np
import tcod
from tcod.console import Console

from game.entities.entity import (
    Actor,
    Item,
    Stairs,
)
from game.map import tile_types

if TYPE_CHECKING:
    from game.entities.entity import Entity


class GameMap:
    downstairs_location: tuple[int, int] = (0, 0)
    upstairs_location:   tuple[int, int] = (0, 0)

    def __init__(
        self,
        width: int,
        height: int,
        entities: Iterable[Entity] = (),
    ) -> None:
        self.width = width
        self.height = height
        self.entities: list[Entity] = list(entities)
        self.tiles = np.full((width, height), fill_value=tile_types.wall, order="F")
        self.visible = np.full((width, height), fill_value=False, order="F")
        self.explored = np.full((width, height), fill_value=False, order="F")

        # Part-4. Exercise 4: Fading memory
        self.memory = np.full((width, height), fill_value=0, order="F")

        # Part-11. Exercise 1: Scroll of mapping
        self.mapped_tiles = np.full((width, height), fill_value=False, order="F")
        self.revealed     = np.full((width, height), fill_value=False, order="F")

        # Part-17. Exercise 2: XP from exploration
        self.seen = np.full((width, height), fill_value=False, order="F")
        self.explorable_tiles: int = 0
        self.exploration_milestones = [False, False, False, False]
        self.descent_xp_awarded = False

    @property
    def actors(self) -> Iterator[Actor]:
        yield from (
            entity for entity in self.entities
            if isinstance(entity, Actor) and entity.is_alive
        )

    @property
    def items(self) -> Iterator[Item]:
        yield from (
            entity for entity in self.entities
            if isinstance(entity, Item)
        )

    def in_bounds(self, x: int, y: int) -> bool:
        """True if (x, y) is inside the map."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_transparent(self, x: int, y: int) -> bool:
        if not self.in_bounds(x, y):
            return False

        return bool(self.tiles["transparent"][x, y])

    def is_opaque(self, x: int, y: int) -> bool:
        return not self.is_transparent(x, y)

    def is_walkable(self, x: int, y: int) -> bool:
        if not self.in_bounds(x, y):
            return False

        return bool(self.tiles["walkable"][x, y])

    def is_blocking(self, x: int, y: int) -> bool:
        return not self.is_walkable(x, y)

    def has_line_of_sight(self, origin_x: int, origin_y: int, target_x: int, target_y: int) -> bool:
        if not self.in_bounds(origin_x, origin_y) or not self.in_bounds(target_x, target_y):
            return False

        if self.is_opaque(origin_x, origin_y):
            return False

        if self.is_opaque(target_x, target_y):
            return False

        path = tcod.los.bresenham((origin_x, origin_y), (target_x, target_y))
        for x, y in path[1:-1]:
            if self.is_opaque(x, y):
                return False

        return True

    def get_aoe_tiles_in_radius(self, center_x: int, center_y: int, radius: float) -> np.ndarray:
        area = np.zeros((self.width, self.height), dtype=bool, order="F")

        if not self.in_bounds(center_x, center_y):
            return area

        if radius < 0:
            return area

        if self.is_blocking(center_x, center_y):
            return area

        min_x = max(0,           math.floor(center_x - radius))
        max_x = min(self.width,  math.ceil( center_x + radius) + 1)
        min_y = max(0,           math.floor(center_y - radius))
        max_y = min(self.height, math.ceil( center_y + radius) + 1)

        radius_sqr = radius * radius + radius
        for y in range(min_y, max_y):
            dy = y - center_y
            dy_sqr = dy * dy
            for x in range(min_x, max_x):
                dx = x - center_x
                if dx * dx + dy_sqr > radius_sqr:
                    continue

                if self.has_line_of_sight(center_x, center_y, x, y):
                    area[x, y] = True

        return area

    def get_aoe_weights_in_radius(self, center_x: int, center_y: int, radius: float) -> np.ndarray:
        weights = np.zeros((self.width, self.height), dtype=np.float32, order="F")

        if not self.in_bounds(center_x, center_y):
            return weights

        if radius < 0:
            return weights

        if self.is_blocking(center_x, center_y):
            return weights

        min_x = max(0,           math.floor(center_x - radius - 1.0))
        max_x = min(self.width,  math.ceil( center_x + radius + 1.0) + 1)
        min_y = max(0,           math.floor(center_y - radius - 1.0))
        max_y = min(self.height, math.ceil( center_y + radius + 1.0) + 1)

        for y in range(min_y, max_y):
            dy = y - center_y
            for x in range(min_x, max_x):
                dx = x - center_x
                dist = math.hypot(dx, dy)

                if dist > radius + 1.0:
                    continue

                if not self.has_line_of_sight(center_x, center_y, x, y):
                    continue

                if dist <= radius:
                    alpha = 1.0
                else:
                    alpha = max(0.0, 1.0 - (dist - radius))

                weights[x, y] = alpha

        return weights

    def get_items_at(self, x: int, y: int) -> list[Item]:
        return [
            entity for entity in self.entities
            if isinstance(entity, Item) and entity.x == x and entity.y == y
        ]

    def get_actor_at(self, x: int, y: int) -> Actor | None:
        for actor in self.actors:
            if actor.x == x and actor.y == y:
                return actor

        return None

    def get_stairs_at_location(self, x: int, y: int) -> Stairs | None:
        for entity in self.entities:
            if isinstance(entity, Stairs) and entity.x == x and entity.y == y:
                return entity
        return None

    def render(self, console: Console, area: tuple[slice, slice]) -> None:
        console.rgb[area] = np.select(
            condlist   = [self.visible[area], self.explored[area]],
            choicelist = [self.tiles["in_fov"][area], self.tiles["out_of_fov"][area]],
            default    = tile_types.UNSEEN,
        )

        for entity in sorted(self.entities, key=lambda e: e.render_order.value):
            stays_visible = entity.stays_visible and self.explored[entity.x, entity.y]
            if self.visible[entity.x, entity.y] or stays_visible:
                console.print(entity.x, entity.y, entity.char, fg=entity.color)

    def free_tiles_around(self, x: int, y: int) -> list[tuple[int, int]]:
        """The walkable tiles next to (x, y) that hold no entity at all."""
        occupied = {(entity.x, entity.y) for entity in self.entities}
        return [
            (x + dx, y + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if (dx, dy) != (0, 0)
            and self.is_walkable(x + dx, y + dy)
            and (x + dx, y + dy) not in occupied
        ]

    def get_blocking_entity_at(self, x: int, y: int) -> Entity | None:
        for entity in self.entities:
            if entity.blocks_movement and entity.x == x and entity.y == y:
                return entity

        return None
