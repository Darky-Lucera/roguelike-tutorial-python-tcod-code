from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import tcod.constants
import tcod.event
import tcod.map
from tcod.console import Console
from tcod.context import Context

from game.actions import Action
from game.entities.entity import Actor
from game.input_handlers import EventHandler, GameOverEventHandler
from game.map.game_map import GameMap


class Engine:

    def __init__(
        self,
        game_map: GameMap,
        player: Actor,

        # Part-4. Exercise 1: Variable torch radius
        fov_radius: int = 8,

        # Part-4. Exercise 4: Fading memory
        fading_memory: bool  = False,
        memory_duration: int = 10,
    ) -> None:
        self.game_map = game_map
        self.player = player
        self.event_handler = EventHandler()

        # Part-4. Exercise 1: Variable torch radius
        self.fov_radius = fov_radius

        # Part-4. Exercise 4: Fading memory
        self.fading_memory   = fading_memory
        self.memory_duration = memory_duration

        self.update_fov()  # compute FOV for the starting position

        # Part-1. Exercise 3: Add a wait action
        self.turn_count    = 0

    def update_fov(self) -> None:
        self.game_map.visible[:] = tcod.map.compute_fov(
            self.game_map.tiles["transparent"],
            (self.player.x, self.player.y),
            radius    = self.fov_radius,    # Part-4. Exercise 1: Variable torch radius
            algorithm = tcod.constants.FOV_SHADOW,
        )
        if not self.fading_memory:
            # Any tile now visible is permanently remembered
            self.game_map.explored |= self.game_map.visible
        else:
            # Part-4. Exercise 4: Fading memory
            self.game_map.memory[self.game_map.visible] = self.memory_duration
            self.game_map.explored[:] = self.game_map.memory > 0

    def update_memory(self) -> None:
        # Part-4. Exercise 4: Fading memory
        self.game_map.memory[self.game_map.memory > 0] -= 1

    def handle_events(self, events: Iterable[Any]) -> None:
        for event in events:
            action = self.event_handler.dispatch(event)
            if action is None:
                continue
            self.take_turn(action)

    def take_turn(self, action: Action) -> None:
        # Part-1. Exercise 3: Add a wait action
        self.turn_count += 1

        action.perform(self, self.player)
        self.handle_enemy_turns()

        # Part-4. Exercise 4: Fading memory
        if self.fading_memory:
            self.update_memory()

        self.update_fov()  # recompute after every action

        if not self.player.is_alive:
            self.event_handler = GameOverEventHandler()

    def handle_enemy_turns(self) -> None:
        for actor in list(self.game_map.actors):
            if actor.ai:
                actor.ai.perform(self, actor)

            if not self.player.is_alive:
                break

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
