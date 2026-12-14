from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING

import numpy as np
from tcod.console import Console

from game.entities.entity import Actor, Item
from game.map import tile_types

if TYPE_CHECKING:
    from game.entities.entity import Entity


class GameMap:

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

    def render(self, console: Console) -> None:
        console.rgb[0 : self.width, 0 : self.height] = np.select(
            condlist   = [self.visible, self.explored],
            choicelist = [self.tiles["in_fov"], self.tiles["out_of_fov"]],
            default    = tile_types.UNSEEN,
        )

        for entity in sorted(self.entities, key=lambda e: e.render_order.value):
            stays_visible = entity.stays_visible and self.explored[entity.x, entity.y]
            if self.visible[entity.x, entity.y] or stays_visible:
                console.print(entity.x, entity.y, entity.char, fg=entity.color)

    def get_blocking_entity_at(self, x: int, y: int) -> Entity | None:
        for entity in self.entities:
            if entity.blocks_movement and entity.x == x and entity.y == y:
                return entity

        return None
