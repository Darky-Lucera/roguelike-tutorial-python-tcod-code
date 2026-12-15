from __future__ import annotations

import random
from typing import TYPE_CHECKING

from game.data import config
from game.entities import factories
from game.map.map_generator import generate_dungeon, generate_final_floor

if TYPE_CHECKING:
    from game.engine import Engine
    from game.entities.entity import Item
    from game.map.game_map import GameMap


def floor_size(floor: int) -> tuple[int, int]:
    """Return the width and height of a floor, in tiles."""
    if floor == config.FINAL_FLOOR:
        return config.FINAL_FLOOR_WIDTH, config.FINAL_FLOOR_HEIGHT

    scale = config.FLOOR_GROWTH ** (floor - 1)
    return round(config.FIRST_FLOOR_WIDTH * scale), round(config.FIRST_FLOOR_HEIGHT * scale)


class GameWorld:
    """Holds the settings for map generation and tracks the current floor."""

    def __init__(
        self,
        *,
        engine: Engine,
        room_min_size: int,
        room_max_size: int,
        seed: int,
        current_floor: int = 0,
    ) -> None:
        self.engine                = engine
        self.room_min_size         = room_min_size
        self.room_max_size         = room_max_size
        self.seed                  = seed
        self.current_floor         = current_floor
        self.floors: list[GameMap] = []

    def equipment_for_floor(self) -> list[Item]:
        """The guaranteed equipment whose floor roll matches the current floor."""
        rng = random.Random(self.seed)
        return [
            item
            for item, (first_floor, last_floor) in factories.equipment_spawns.items()
            if rng.randint(first_floor, last_floor) == self.current_floor
        ]

    def generate_floor(self) -> None:
        self.current_floor += 1
        map_width, map_height = floor_size(self.current_floor)
        if self.current_floor == config.FINAL_FLOOR:
            game_map = generate_final_floor(
                map_width  = map_width,
                map_height = map_height,
                player     = self.engine.player,
            )
        else:
            game_map = generate_dungeon(
                room_min_size = self.room_min_size,
                room_max_size = self.room_max_size,
                map_width     = map_width,
                map_height    = map_height,
                player        = self.engine.player,
                seed          = self.seed + self.current_floor,
                current_floor = self.current_floor,
                equipment     = self.equipment_for_floor(),
            )

        self.engine.game_map = game_map
        self.floors.append(game_map)

    def descend_floor(self) -> None:
        next_floor_index = self.current_floor
        if next_floor_index < len(self.floors):
            self.current_floor += 1
            next_floor = self.floors[next_floor_index]
            self.engine.player.place(*next_floor.upstairs_location, next_floor)
            self.engine.game_map = next_floor
            return
        self.generate_floor()

    def ascend_floor(self) -> None:
        previous_floor_index = self.current_floor - 2
        self.current_floor -= 1
        previous_floor = self.floors[previous_floor_index]
        self.engine.player.place(*previous_floor.downstairs_location, previous_floor)
        self.engine.game_map = previous_floor
