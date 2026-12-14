from __future__ import annotations

from typing import TYPE_CHECKING

from game.entities.components.base_component import ActorComponent

if TYPE_CHECKING:
    from game.entities.entity import Item
    from game.map.game_map import GameMap


class Inventory(ActorComponent):

    def __init__(
        self,
        capacity: int,
        # Part-10. Exercise 2: Backpack growing scroll
        max_capacity: int,
    ) -> None:
        self.capacity: int     = capacity
        self.max_capacity: int = max_capacity  # Part-10. Exercise 2: Backpack growing scroll
        self.items: list[Item] = []
        self.gold: int         = 0

    def add_item(self, item: Item, game_map: GameMap | None) -> bool:
        if len(self.items) >= self.capacity:
            return False

        if game_map is not None:
            game_map.entities.remove(item)

        item.owner = self
        self.items.append(item)

        return True

    def drop_item(self, item: Item, game_map: GameMap) -> bool:
        if item not in self.items:
            return False

        self.items.remove(item)
        item.place(self.entity.x, self.entity.y, game_map)

        return True
