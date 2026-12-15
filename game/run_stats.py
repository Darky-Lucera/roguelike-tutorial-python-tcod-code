from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.data.colors import Color
    from game.entities.entity import Actor


@dataclass
class RunStats:
    """What the player did during one run."""

    turns: int                               = 0
    kills: Counter[str]                      = field(default_factory=Counter)
    kill_looks: dict[str, tuple[str, Color]] = field(default_factory=dict)
    killed_by: str | None                    = None

    @property
    def total_kills(self) -> int:
        return self.kills.total()

    def record_kill(self, victim: Actor) -> None:
        self.kills[victim.name] += 1
        self.kill_looks[victim.name] = (victim.char, victim.color)
