from __future__ import annotations

import numpy as np
from tcod.console import Console

from game import tile_types


class GameMap:

    def __init__(self, width: int, height: int) -> None:
        self.width  = width
        self.height = height
        # Fill the entire map with floor tiles for now
        # Part 3 will change this to walls, which we dig out
        self.tiles = np.full((width, height), fill_value=tile_types.floor, order="F")

        half_width  = width  // 2
        half_height = height // 2

        # A small wall for testing: we will remove it in Part 3
        self.tiles[half_width-10:half_width+10+1, half_height] = (
            tile_types.wall
        )

        # Part-2. Exercise 3: Add a new tile type
        self.tiles[10:16, 5:9] = tile_types.water

    def in_bounds(self, x: int, y: int) -> bool:
        """True if (x, y) is inside the map."""
        return 0 <= x < self.width and 0 <= y < self.height

    def render(self, console: Console) -> None:
        console.rgb[0 : self.width, 0 : self.height] = self.tiles["out_of_fov"]
