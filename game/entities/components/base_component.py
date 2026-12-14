from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.entities.entity import Actor, Item


class BaseComponent:
    pass


class ActorComponent(BaseComponent):
    entity: Actor


class ItemComponent(BaseComponent):
    entity: Item
