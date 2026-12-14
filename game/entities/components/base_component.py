from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.entities.entity import Entity


class BaseComponent:
    entity: Entity  # set by the owning Entity after creation
