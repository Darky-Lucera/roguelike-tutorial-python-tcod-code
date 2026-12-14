from __future__ import annotations

import copy
import os
import random
from pathlib import Path

import tcod

from game import dice
from game.data import colors
from game.engine import Engine
from game.entities import factories
from game.map.map_generator import generate_dungeon
from game.message_log import MessageLog


def main() -> None:
    seed = int(os.environ.get("GAME_SEED", random.getrandbits(64)))
    # seed = 12345  # Write here the game seed to reproduce a map
    print(f"Game seed: {seed}")
    dice.rng.seed(f"{seed}:dice")  # Part-7. Exercise 2: Combat effect: critical hits

    screen_width  = 80
    screen_height = 50

    map_width  = 80
    map_height = 44

    room_max_size = 12
    room_min_size = 7

    max_rooms = 30
    min_monsters_per_room = 0
    max_monsters_per_room = 2
    min_items_per_room    = 0
    max_items_per_room    = 2

    tileset = tcod.tileset.load_tilesheet(
        Path(__file__).parent / "res" / "curses_12x12.png",
        16,
        16,
        tcod.tileset.CHARMAP_CP437,
    )

    player = copy.deepcopy(factories.player)

    game_map = generate_dungeon(
        max_rooms             = max_rooms,
        room_min_size         = room_min_size,
        room_max_size         = room_max_size,
        map_width             = map_width,
        map_height            = map_height,
        min_monsters_per_room = min_monsters_per_room,
        max_monsters_per_room = max_monsters_per_room,
        min_items_per_room    = min_items_per_room,
        max_items_per_room    = max_items_per_room,
        player                = player,
        seed                  = seed,
    )

    engine = Engine(
        game_map = game_map,
        player   = player,

        # Part-4. Exercise 1: Variable torch radius
        fov_radius = 10,

        # Part-4. Exercise 4: Fading memory
        fading_memory   = False,
        memory_duration = 10,
    )

    MessageLog.add_message(
        "Hello and welcome, adventurer, to yet another dungeon!",
        colors.WELCOME_TEXT,
    )

    title   = "Roguelike Tutorial"
    version = "0.1.0"
    app_id  = "com.tutorial.roguelike"

    tcod.lib.SDL_SetAppMetadata(
        title.encode("utf-8"),
        version.encode("utf-8"),
        app_id.encode("utf-8"),
    )
    tcod.lib.SDL_SetHint(
        b"SDL_RENDER_SCALE_QUALITY",
        b"1",   # Pixel Sampling: 0 Nearest, 1 Linear
    )

    with tcod.context.new(
        columns          = screen_width,
        rows             = screen_height,
        tileset          = tileset,
        title            = title,
        vsync            = True,
        sdl_window_flags = tcod.context.SDL_WINDOW_ALLOW_HIGHDPI | tcod.context.SDL_WINDOW_RESIZABLE,
    ) as context:
        console = tcod.console.Console(screen_width, screen_height, order="F")
        engine.run(context, console)


if __name__ == "__main__":
    main()
