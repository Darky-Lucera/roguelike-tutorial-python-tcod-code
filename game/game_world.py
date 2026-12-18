from __future__ import annotations

from typing import TYPE_CHECKING

from game.data import config
from game.map.map_generator import generate_dungeon, generate_final_floor

if TYPE_CHECKING:
    from game.engine import Engine
    from game.map.game_map import GameMap


class GameWorld:
    """Holds the settings for map generation and tracks the current floor."""

    def __init__(
        self,
        *,
        engine: Engine,
        map_width: int,
        map_height: int,
        room_min_size: int,
        room_max_size: int,
        seed: int,
        current_floor: int = 0,
    ) -> None:
        self.engine                = engine
        self.map_width             = map_width
        self.map_height            = map_height
        self.room_min_size         = room_min_size
        self.room_max_size         = room_max_size
        self.seed                  = seed
        self.current_floor         = current_floor
        self.floors: list[GameMap] = []

    def generate_floor(self) -> None:
        self.current_floor += 1
        if self.current_floor == config.FINAL_FLOOR:
            game_map = generate_final_floor(
                map_width  = self.map_width,
                map_height = self.map_height,
                player     = self.engine.player,
            )
        else:
            game_map = generate_dungeon(
                room_min_size = self.room_min_size,
                room_max_size = self.room_max_size,
                map_width     = self.map_width,
                map_height    = self.map_height,
                player        = self.engine.player,
                seed          = self.seed + self.current_floor,
                current_floor = self.current_floor,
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
