from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import tcod.constants
import tcod.event
import tcod.map
from tcod.console import Console
from tcod.context import Context

from game.entity import Entity
from game.input_handlers import EventHandler
from game.map.game_map import GameMap


class Engine:

    def __init__(self, game_map: GameMap, player: Entity) -> None:
        self.game_map = game_map
        self.player = player
        self.event_handler = EventHandler()
        self.update_fov()  # compute FOV for the starting position

        # Part-1. Exercise 3: Add a wait action
        self.turn_count    = 0

    def update_fov(self) -> None:
        self.game_map.visible[:] = tcod.map.compute_fov(
            self.game_map.tiles["transparent"],
            (self.player.x, self.player.y),
            radius    = 8,
            algorithm = tcod.constants.FOV_SHADOW,
        )
        # Any tile now visible is permanently remembered
        self.game_map.explored |= self.game_map.visible

    def handle_events(self, events: Iterable[Any]) -> None:
        for event in events:
            action = self.event_handler.dispatch(event)
            if action is None:
                continue

            # Part-1. Exercise 3: Add a wait action
            self.turn_count += 1

            action.perform(self, self.player)
            self.update_fov()  # recompute after every action

    def render(self, console: Console, context: Context) -> None:
        console.clear()
        self.game_map.render(console)

        # Part-1. Exercise 3: Add a wait action
        console.print(x=0, y=44, text=f"Turns: {self.turn_count}")

        context.present(console)

    def run(self, context: Context, console: Console) -> None:
        while True:
            self.render(console=console, context=context)
            self.handle_events(tcod.event.wait())
