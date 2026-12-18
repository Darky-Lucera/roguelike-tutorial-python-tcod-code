from __future__ import annotations

import lzma
import pickle
from pathlib import Path
from typing import TYPE_CHECKING

import tcod.constants
import tcod.map
from tcod.console import Console

from game import dice, hud
from game.actions import Action
from game.animations import Animations
from game.camera import Camera
from game.data import colors, config
from game.entities.components.ai import (
    ConfusedEnemy,  # Part-18. Exercise 3: The regenerating troll
)
from game.entities.entity import Actor
from game.exceptions import Impossible
from game.game_world import GameWorld
from game.map.game_map import GameMap
from game.message_log import MessageLog
from game.run_stats import RunStats

if TYPE_CHECKING:
    from game.game_states import BaseGameState


class Engine:
    game_map: GameMap
    game_world: GameWorld

    def __init__(
        self,
        player: Actor,

        # Part-4. Exercise 1: Variable torch radius
        fov_radius: int = config.FOV_RADIUS,

        # Part-4. Exercise 4: Fading memory
        fading_memory: bool  = False,
        memory_duration: int = 10,
    ) -> None:
        self.player = player
        self._world_console: Console | None = None

        self.mouse_location: tuple[int, int] = (0, 0)         # on the map
        self.mouse_screen_location: tuple[int, int] = (0, 0)  # on the screen
        self.camera = Camera(0, 0)  # GameState.on_render() gives it the size of the view

        # Part-4. Exercise 1: Variable torch radius
        self.fov_radius = fov_radius

        # Part-4. Exercise 4: Fading memory
        self.fading_memory   = fading_memory
        self.memory_duration = memory_duration

        self.won = False

    @property
    def run_stats(self) -> RunStats:
        run_stats = self.player.run_stats
        assert run_stats is not None, "the player always keeps run stats"
        return run_stats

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

        # Part-17. Exercise 2: XP from exploration
        self.game_map.seen |= self.game_map.visible
        self.award_exploration_xp()

    # Part-17. Exercise 2: XP from exploration
    def award_exploration_xp(self) -> None:
        game_map = self.game_map
        if game_map.explorable_tiles == 0:
            return

        seen_tiles = int((game_map.seen & game_map.tiles["walkable"]).sum())
        ratio = seen_tiles / game_map.explorable_tiles

        for index, milestone in enumerate(config.EXPLORATION_MILESTONES):
            if ratio < milestone or game_map.exploration_milestones[index]:
                continue

            xp_reward = (
                config.EXPLORATION_XP_BASE
                + index * config.EXPLORATION_XP_TIER
            ) * self.game_world.current_floor
            self.player.level.add_xp(xp_reward)
            game_map.exploration_milestones[index] = True

            message_color = colors.LEVEL_UP if milestone == 1.0 else colors.WHITE
            MessageLog.add_message(
                config.EXPLORATION_MESSAGES[index].format(xp=xp_reward),
                message_color,
            )

    def update_memory(self) -> None:
        # Part-4. Exercise 4: Fading memory
        self.game_map.memory[self.game_map.memory > 0] -= 1

    def take_turn(self, action: Action) -> bool:
        """Play a whole turn in one call. Animations end at once, without waiting."""
        if not self.start_turn(action):
            return False

        Animations.finish_all(self.game_map)
        # Part-27. Exercise 2: One enemy at a time
        waiting = self.enemies()
        while waiting and self.player.is_alive:
            self.handle_enemy_turns(waiting)
            Animations.finish_all(self.game_map)

        self.end_turn()
        return True

    def start_turn(self, action: Action) -> bool:
        """Perform the player's action. Return False if it took no turn."""
        try:
            action.perform(self, self.player)

        except Impossible as ex:
            MessageLog.add_message(str(ex), colors.INVALID)
            return False

        self.run_stats.turns += 1
        return True

    def end_turn(self) -> None:
        # Part-4. Exercise 4: Fading memory
        if self.fading_memory:
            self.update_memory()

        self.update_fov()  # recompute after every action

    # Part-27. Exercise 2: One enemy at a time
    def enemies(self) -> list[Actor]:
        return [actor for actor in self.game_map.actors if actor is not self.player]

    # Part-27. Exercise 2: One enemy at a time
    def handle_enemy_turns(self, waiting: list[Actor]) -> None:
        if not self.player.is_alive:
            return

        while waiting:
            if config.ONE_ENEMY_AT_A_TIME and Animations.playing:
                return

            actor = waiting.pop(0)
            if actor.ai:
                last_position = (actor.x, actor.y)  # Part-18. Exercise 3: The regenerating troll
                actor.ai.perform(self, actor)

                # Part-18. Exercise 3: The regenerating troll
                if actor.fighter.regeneration and actor.is_alive:
                    moved    = (actor.x, actor.y) != last_position
                    distance = max(abs(actor.x - self.player.x), abs(actor.y - self.player.y))
                    confused = isinstance(actor.ai, ConfusedEnemy)
                    if not moved and distance > 1 and not confused:
                        actor.fighter.regenerate()

            if not self.player.is_alive:
                break

    def world_console(self) -> Console:
        """Return a console as large as the current map, reused between frames."""
        game_map = self.game_map
        world    = self._world_console
        if world is None or (world.width, world.height) != (game_map.width, game_map.height):
            world = Console(game_map.width, game_map.height, order="F")
            self._world_console = world

        return world

    def __getstate__(self) -> dict[str, object]:
        """Return the attributes to save, without the world console."""
        state = self.__dict__.copy()
        state["_world_console"] = None
        return state

    def update_mouse_location(self, screen_location: tuple[int, int]) -> None:
        self.mouse_screen_location = screen_location
        self.mouse_location = self.camera.screen_to_map(screen_location)

    def update_camera(self) -> None:
        old_position = (self.camera.x, self.camera.y)
        self.camera.follow(
            target_x   = self.player.x,
            target_y   = self.player.y,
            map_width  = self.game_map.width,
            map_height = self.game_map.height,
        )

        # The mouse did not move, but it now points at another tile of the map
        if (self.camera.x, self.camera.y) != old_position:
            self.update_mouse_location(self.mouse_screen_location)

    def render_hud(self, console: Console) -> None:
        hud_y = console.height - config.HUD_HEIGHT
        hud.render_panel(console=console, y=hud_y)

        MessageLog.render(
            console = console,
            x       = config.BAR_WIDTH + 1,
            y       = hud_y + 1,
            width   = 40,
            height  = config.HUD_HEIGHT - 1,
        )

        hud.render_bar(
            console       = console,
            y             = hud_y + 1,
            current_value = self.player.fighter.hp,
            maximum_value = self.player.fighter.max_hp,
        )

        hud.render_xp_bar(
            console          = console,
            y                = hud_y + 2,
            current_xp       = self.player.level.current_xp,
            xp_to_next_level = self.player.level.xp_to_next_level,
            current_level    = self.player.level.current_level,
        )

        hud.render_gold(
            console = console,
            y       = hud_y,
            gold    = self.player.inventory.gold,
        )

        hud.render_dungeon_level(
            console       = console,
            y             = hud_y,
            dungeon_floor = self.game_world.current_floor,
        )

        hud.render_names_at_mouse_location(
            console        = console,
            x              = config.BAR_WIDTH + 1,
            y              = hud_y,
            mouse_location = self.mouse_location,
            game_map       = self.game_map,
        )

        # Part-1. Exercise 3: Add a wait action
        console.print(x=0, y=console.height - 1, text=f"Turns: {self.run_stats.turns}")

    def save_as(self, filename: str | Path, active_state: BaseGameState) -> None:
        save_data = lzma.compress(
            pickle.dumps(
                {
                    "state": active_state,
                    "message_log": MessageLog.messages,
                    "dice": dice.rng.getstate(),
                }
            )
        )

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_suffix(".tmp")
        tmp_path.write_bytes(save_data)
        tmp_path.replace(path)

    @staticmethod
    def load(filename: str | Path) -> BaseGameState:
        save_data = Path(filename).read_bytes()
        data = pickle.loads(lzma.decompress(save_data))
        state = data["state"]
        # Every GameState keeps its engine. engine.py cannot import game_states.py
        # (import cycle), so the engine is how a game state is recognized here.
        if not isinstance(getattr(state, "engine", None), Engine):
            raise TypeError(f"The save file holds {type(state).__name__}, not a game state.")

        MessageLog.messages = data["message_log"]
        dice.rng.setstate(data["dice"])
        return state
