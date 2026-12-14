from __future__ import annotations


class Entity:
    """A generic object: player, enemy, item, etc."""

    def __init__(
        self,
        x: int,
        y: int,
        char: str,
        color: tuple[int, int, int],

        # Part-2. Exercise 1: Add names to entities
        name: str,

        # Part-4. Exercise 3: Remember a discovered marker
        stays_visible: bool = False,
    ) -> None:
        self.x = x
        self.y = y
        self.char = char
        self.color = color

        # Part-2. Exercise 1: Add names to entities
        self.name = name

        # Part-4. Exercise 3: Remember a discovered marker
        self.stays_visible = stays_visible

    def set_position(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy
