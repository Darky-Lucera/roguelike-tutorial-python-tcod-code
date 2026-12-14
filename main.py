from __future__ import annotations

from pathlib import Path

import tcod

from game.actions import EscapeAction, MovementAction, WaitAction
from game.input_handlers import EventHandler


def game_loop(
    context: tcod.context.Context,
    console: tcod.console.Console,
    event_handler: EventHandler,
    screen_width: int,
    screen_height: int,
    player_x: int,
    player_y: int,
) -> None:
    # Part-1. Exercise 3: Add a wait action
    turn_count = 0

    while True:
        console.clear()

        # Part-1. Exercise 2: Build the walls
        console.print(x=0, y=1, text="#" * screen_width)
        console.print(x=0, y=screen_height - 1, text="#" * screen_width)

        for y in range(2, screen_height - 1):
            console.print(x=0, y=y, text="#")
            console.print(x=screen_width - 1, y=y, text="#")

        # Part-1. Exercise 3: Add a wait action
        console.print(x=1, y=0, text=f"Turns: {turn_count}")

        console.print(x=player_x, y=player_y, text="@")
        context.present(console)

        for event in tcod.event.wait():
            action = event_handler.dispatch(event)

            if action is None:
                continue

            # Part-1. Exercise 3: Add a wait action
            turn_count += 1

            match action:
                case MovementAction(dx=dx, dy=dy):
                    # Part-1. Exercise 2: Build the walls
                    dest_x = player_x + dx
                    dest_y = player_y + dy
                    if 0 < dest_x < screen_width - 1 and 1 < dest_y < screen_height - 1:
                        player_x = dest_x
                        player_y = dest_y

                # Part-1. Exercise 3: Add a wait action
                case WaitAction():
                    pass

                case EscapeAction():
                    raise SystemExit()


def main() -> None:
    screen_width  = 80
    screen_height = 50

    player_x = screen_width  // 2
    player_y = screen_height // 2

    tileset = tcod.tileset.load_tilesheet(
        Path(__file__).parent / "res" / "curses_12x12.png",
        16,
        16,
        tcod.tileset.CHARMAP_CP437,
    )

    event_handler = EventHandler()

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
        game_loop(context, console, event_handler, screen_width, screen_height, player_x, player_y)


if __name__ == "__main__":
    main()
