from __future__ import annotations

from collections.abc import Iterable

import tcod.constants
import tcod.event
import tcod.map
from tcod.console import Console
from tcod.context import Context

from game import hud
from game.actions import Action
from game.data import colors
from game.entities.entity import Actor
from game.exceptions import Impossible
from game.game_states import GameState, MainGameState
from game.map.game_map import GameMap
from game.message_log import MessageLog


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

        self.mouse_location: tuple[int, int] = (0, 0)
        self.game_state: GameState = MainGameState(self)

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
            # Part-11. Exercise 1: Scroll of mapping
            self.game_map.explored[:] = (self.game_map.memory > 0) | self.game_map.revealed

    def update_memory(self) -> None:
        # Part-4. Exercise 4: Fading memory
        self.game_map.memory[self.game_map.memory > 0] -= 1

    def handle_events(self, events: Iterable[tcod.event.Event]) -> None:
        for event in events:
            self.game_state.handle_events(event)

    def take_turn(self, action: Action) -> bool:
        try:
            action.perform(self, self.player)

        except Impossible as ex:
            MessageLog.add_message(str(ex), colors.INVALID)
            return False

        # Part-1. Exercise 3: Add a wait action
        self.turn_count += 1

        if self.player.is_alive:
            self.handle_enemy_turns()

        # Part-4. Exercise 4: Fading memory
        if self.fading_memory:
            self.update_memory()

        self.update_fov()  # recompute after every action
        return True

    def handle_enemy_turns(self) -> None:
        for actor in list(self.game_map.actors):
            if actor.ai:
                actor.ai.perform(self, actor)

            if not self.player.is_alive:
                break

    def render(self, console: Console) -> None:
        self.game_map.render(console)

        hud.render_panel(console=console)

        MessageLog.render(
            console = console,
            x       = 21,
            y       = hud.HUD_Y + 1,
            width   = 40,
            height  = hud.HUD_HEIGHT - 1,
        )

        hud.render_bar(
            console       = console,
            current_value = self.player.fighter.hp,
            maximum_value = self.player.fighter.max_hp,
            total_width   = 20,
        )

        hud.render_gold(
            console = console,
            gold    = self.player.inventory.gold,
        )

        hud.render_names_at_mouse_location(
            console        = console,
            x              = 21,
            y              = hud.HUD_Y,
            mouse_location = self.mouse_location,
            game_map       = self.game_map,
        )

        # Part-1. Exercise 3: Add a wait action
        console.print(x=0, y=console.height - 1, text=f"Turns: {self.turn_count}")

    def run(self, context: Context, console: Console) -> None:
        while True:
            console.clear()
            self.game_state.on_render(console=console)
            context.present(console)
            for event in tcod.event.wait():
                event = context.convert_event(event)
                self.handle_events([event])
