from __future__ import annotations

from typing import TYPE_CHECKING

from game.map.map_generator import generate_dungeon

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
        max_rooms: int,
        room_min_size: int,
        room_max_size: int,
        min_monsters_per_room: int,
        max_monsters_per_room: int,
        min_items_per_room: int,
        max_items_per_room: int,
        seed: int,
        current_floor: int = 0,
    ) -> None:
        self.engine                = engine
        self.map_width             = map_width
        self.map_height            = map_height
        self.max_rooms             = max_rooms
        self.room_min_size         = room_min_size
        self.room_max_size         = room_max_size
        self.min_monsters_per_room = min_monsters_per_room
        self.max_monsters_per_room = max_monsters_per_room
        self.min_items_per_room    = min_items_per_room
        self.max_items_per_room    = max_items_per_room
        self.seed                  = seed
        self.current_floor         = current_floor
        self.floors: list[GameMap] = []

    def generate_floor(self) -> None:
        self.current_floor += 1
        self.engine.game_map = generate_dungeon(
            max_rooms             = self.max_rooms,
            room_min_size         = self.room_min_size,
            room_max_size         = self.room_max_size,
            map_width             = self.map_width,
            map_height            = self.map_height,
            min_monsters_per_room = self.min_monsters_per_room,
            max_monsters_per_room = self.max_monsters_per_room,
            min_items_per_room    = self.min_items_per_room,
            max_items_per_room    = self.max_items_per_room,
            player                = self.engine.player,
            seed                  = self.seed + self.current_floor,
            current_floor         = self.current_floor,
        )
        self.floors.append(self.engine.game_map)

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
