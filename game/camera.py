from __future__ import annotations

from game.data import config  # Part-21. Exercise 1: Scroll margins


# Part-21. Exercise 1: Scroll margins
def _view_start(old_start: int, target: int, view_size: int, map_size: int) -> int:
    """Where the view starts on one axis. It moves only if the target enters a margin."""
    if map_size < view_size:
        return (map_size - view_size) // 2  # negative: the map is in the center of the view

    # With a margin over half the view, the two limits below would contradict each other
    margin = min(config.SCROLL_MARGIN, (view_size - 1) // 2)
    start  = min(old_start, target - margin)
    start  = max(start, target + margin + 1 - view_size)
    return max(0, min(start, map_size - view_size))


class Camera:
    """The part of the map that is on screen."""

    def __init__(self, width: int, height: int) -> None:
        self.x      = 0
        self.y      = 0
        self.width  = width
        self.height = height

    def follow(self, target_x: int, target_y: int, map_width: int, map_height: int) -> None:
        """Keep the target inside the margins without leaving the map."""
        self.x = _view_start(self.x, target_x, self.width,  map_width)
        self.y = _view_start(self.y, target_y, self.height, map_height)

    def screen_to_map(self, screen_location: tuple[int, int]) -> tuple[int, int]:
        """Return the map tile drawn at a screen position, or (-1, -1) outside the view."""
        x, y = screen_location
        if 0 <= x < self.width and 0 <= y < self.height:
            return x + self.x, y + self.y

        return -1, -1

    def visible_area(self, map_width: int, map_height: int) -> tuple[slice, slice]:
        """Return the part of the map inside the view, as slices for numpy."""
        x = max(0, self.x)
        y = max(0, self.y)
        return (
            slice(x, min(map_width,  self.x + self.width)),
            slice(y, min(map_height, self.y + self.height)),
        )
