from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, ClassVar

import numpy as np
import tcod.los
from tcod.console import Console

from game.data import config, sprites
from game.data.colors import Color

if TYPE_CHECKING:
    from game.map.game_map import GameMap


class Animation:
    """A short visual effect. When it ends, it calls on_finish."""

    def __init__(self, duration: float, on_finish: Callable[[], None] | None = None) -> None:
        self.duration  = duration
        self.on_finish = on_finish
        self.delay     = 0.0
        self.elapsed   = 0.0
        self.visible   = True
        self.prepared  = False

    @property
    def started(self) -> bool:
        return self.elapsed >= self.delay

    @property
    def time_left(self) -> float:
        return max(0.0, self.delay + self.duration - self.elapsed)

    @property
    def progress(self) -> float:
        """0.0 when the animation starts, 1.0 when it ends."""
        if self.duration <= 0.0:
            return 1.0

        return min(1.0, max(0.0, (self.elapsed - self.delay) / self.duration))

    def finish(self) -> None:
        if self.on_finish is not None:
            self.on_finish()

    def prepare(self, game_map: GameMap) -> None:
        """Called once, before the first update, when every actor has made its move."""

    def is_visible(self, game_map: GameMap) -> bool:
        raise NotImplementedError()

    def render(self, console: Console, game_map: GameMap) -> None:
        raise NotImplementedError()


def _projectile_char(dx: int, dy: int) -> str:
    if dy == 0:
        return sprites.PROJECTILE_HORIZONTAL

    if dx == 0:
        return sprites.PROJECTILE_VERTICAL

    # The y axis points down, so dx == dy moves down and to the right
    if dx == dy:
        return sprites.PROJECTILE_FALLING

    return sprites.PROJECTILE_RISING


class Projectile(Animation):
    """A glyph that flies in a straight line from start to end."""

    def __init__(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
        color: Color,
        char: str | None = None,
        trail: bool = False,
        on_finish: Callable[[], None] | None = None,
        stop_at_actor: bool = False,
    ) -> None:
        self.path: list[list[int]] = tcod.los.bresenham(start, end).tolist()
        super().__init__(
            duration  = self.flight_time(),
            on_finish = on_finish,
        )
        self.color         = color
        self.char          = char
        self.trail         = trail
        self.stop_at_actor = stop_at_actor

    def flight_time(self) -> float:
        distance = len(self.path) - 1
        return min(distance / config.PROJECTILE_SPEED, config.PROJECTILE_MAX_DURATION)

    def prepare(self, game_map: GameMap) -> None:
        if not self.stop_at_actor:
            return

        for i in range(1, len(self.path)):
            x, y = self.path[i]
            if game_map.get_actor_at(x, y) is not None:
                self.path = self.path[: i + 1]
                break

        self.duration = self.flight_time()
        self.visible  = self.is_visible(game_map)

    def is_visible(self, game_map: GameMap) -> bool:
        return any(game_map.visible[x, y] for x, y in self.path)

    def render(self, console: Console, game_map: GameMap) -> None:
        if len(self.path) < 2:
            return

        # path[0] is the shooter's own tile, so the flight starts at index 1
        index = min(len(self.path) - 1, 1 + int(self.progress * (len(self.path) - 1)))
        first = 1 if self.trail else index
        for i in range(first, index + 1):
            x, y = self.path[i]
            previous_x, previous_y = self.path[i - 1]
            if game_map.visible[x, y]:
                char = self.char or _projectile_char(x - previous_x, y - previous_y)
                console.print(x, y, char, fg=self.color)


class Flash(Animation):
    """A color on the background of one tile that fades away."""

    def __init__(
        self,
        x: int,
        y: int,
        color: Color,
        on_finish: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(duration=config.FLASH_DURATION, on_finish=on_finish)
        self.x     = x
        self.y     = y
        self.color = color

    def is_visible(self, game_map: GameMap) -> bool:
        return bool(game_map.visible[self.x, self.y])

    def render(self, console: Console, game_map: GameMap) -> None:
        if not game_map.visible[self.x, self.y]:
            return

        alpha = 1.0 - self.progress
        background = console.rgb["bg"][self.x, self.y]
        background[:] = background * (1.0 - alpha) + np.asarray(self.color) * alpha


class Explosion(Animation):
    """A flash on many tiles at once, stronger where the weight is higher."""

    def __init__(
        self,
        weights: np.ndarray,
        color: Color,
        on_finish: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(duration=config.FLASH_DURATION, on_finish=on_finish)
        self.weights = weights
        self.color   = color

    def is_visible(self, game_map: GameMap) -> bool:
        return bool(np.any((self.weights > 0.0) & game_map.visible))

    def render(self, console: Console, game_map: GameMap) -> None:
        width, height = self.weights.shape
        alpha = self.weights * game_map.visible * (1.0 - self.progress)
        alpha = alpha[..., np.newaxis]
        background = console.rgb["bg"][0:width, 0:height]
        background[:] = background * (1.0 - alpha) + np.asarray(self.color) * alpha


class Animations:
    """Every animation that has not finished yet."""

    playing: ClassVar[list[Animation]] = []

    @classmethod
    def add(cls, animation: Animation, game_map: GameMap) -> None:
        animation.visible = animation.is_visible(game_map)
        animation.delay   = len(cls.playing) * config.ANIMATION_STAGGER
        cls.playing.append(animation)

    @classmethod
    def update(cls, delta_time: float, game_map: GameMap) -> None:
        if config.ANIMATION_DURATION_SCALE <= 0.0:
            time_budget = math.inf
        else:
            time_budget = delta_time / config.ANIMATION_DURATION_SCALE

        while cls.playing:
            for animation in cls.playing:
                if not animation.prepared:
                    animation.prepare(game_map)
                    animation.prepared = True

            # min() returns the first of equal values, so ties end in the order they were added
            next_to_end = min(cls.playing, key=lambda animation: animation.time_left)
            step = next_to_end.time_left
            # Time that nobody can see costs no real time
            if any(animation.visible for animation in cls.playing):
                if step > time_budget:
                    for animation in cls.playing:
                        animation.elapsed += time_budget
                    return
                time_budget -= step

            for animation in cls.playing:
                animation.elapsed += step

            cls.playing.remove(next_to_end)
            next_to_end.finish()

    @classmethod
    def finish_all(cls, game_map: GameMap) -> None:
        cls.update(math.inf, game_map)

    @classmethod
    def render(cls, console: Console, game_map: GameMap) -> None:
        for animation in cls.playing:
            if animation.visible and animation.started:
                animation.render(console, game_map)
