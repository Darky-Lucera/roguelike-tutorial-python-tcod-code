from __future__ import annotations

import logging
from collections.abc import Callable

import tcod

from game.data import config
from game.game_states import (
    ActionModalState,
    BaseGameState,
    GameOverState,
    GameState,
    MainGameState,
    MainMenuState,
    PopupMessageState,
)

logger = logging.getLogger(__name__)


def run(
    state: BaseGameState,
    context: tcod.context.Context,
    console: tcod.console.Console,
    on_exit: Callable[[BaseGameState], None] | None = None,
) -> None:
    """Drive the game state machine until SystemExit. Calls on_exit(state) before re-raising."""
    try:
        while True:
            console.clear()
            state.on_render(console = console)
            context.present(console)

            for event in tcod.event.wait():
                event = context.convert_event(event)
                state = state.handle_events(event)

    except SystemExit:
        if on_exit is not None:
            on_exit(state)
        raise


def save_game(state: BaseGameState) -> None:
    while isinstance(state, PopupMessageState):
        state = state.parent

    if isinstance(state, ActionModalState):
        state = MainGameState(state.engine)

    if isinstance(state, GameState) and not isinstance(state, GameOverState):
        try:
            state.engine.save_as(config.SAVE_PATH, state)
            print(f"Game saved at {config.SAVE_PATH}.")

        except Exception:  # pylint: disable=broad-exception-caught
            logger.exception("Could not save the game.")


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
        run(state, context, console, on_exit=save_game)


if __name__ == "__main__":
    main()
