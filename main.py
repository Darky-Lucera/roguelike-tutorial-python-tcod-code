from __future__ import annotations

import tcod

from game.data import config
from game.game_states import (
    BaseGameState,
    MainMenuState,
)


def run(
    state: BaseGameState,
    context: tcod.context.Context,
    console: tcod.console.Console,
) -> None:
    """Drive the game state machine until the program exits."""
    while True:
        console.clear()
        state.on_render(console = console)
        context.present(console)

        for event in tcod.event.wait():
            event = context.convert_event(event)
            state = state.handle_events(event)


def main() -> None:
    state: BaseGameState = MainMenuState()

    tileset = tcod.tileset.load_tilesheet(
        config.RES_DIR / "curses_12x12.png",
        16,
        16,
        tcod.tileset.CHARMAP_CP437,
    )

    tcod.lib.SDL_SetAppMetadata(
        config.TITLE.encode("utf-8"),
        config.VERSION.encode("utf-8"),
        config.APP_ID.encode("utf-8"),
    )
    tcod.lib.SDL_SetHint(
        b"SDL_RENDER_SCALE_QUALITY",
        b"1",   # Pixel Sampling: 0 Nearest, 1 Linear
    )

    with tcod.context.new(
        columns          = config.SCREEN_WIDTH,
        rows             = config.SCREEN_HEIGHT,
        tileset          = tileset,
        title            = config.TITLE,
        vsync            = True,
        sdl_window_flags = tcod.context.SDL_WINDOW_ALLOW_HIGHDPI | tcod.context.SDL_WINDOW_RESIZABLE,
    ) as context:
        console = tcod.console.Console(config.SCREEN_WIDTH, config.SCREEN_HEIGHT, order="F")
        run(state, context, console)


if __name__ == "__main__":
    main()
