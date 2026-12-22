from __future__ import annotations

import logging
import math
import sys
import time
from collections.abc import Callable

import tcod

from game.data import config, keys
from game.game_states import (
    ActionModalState,
    AnimationState,
    BaseGameState,
    GameOverState,
    GameState,
    MainGameState,
    MainMenuState,
    PopupMessageState,
)

logger = logging.getLogger(__name__)


def new_console(context: tcod.context.Context, zoom: float) -> tcod.console.Console:
    """Return a console with as many tiles as fit in the window at this zoom."""
    return context.new_console(
        min_columns   = config.SCREEN_WIDTH,
        min_rows      = config.SCREEN_HEIGHT,
        magnification = zoom,
        order         = "F",
    )


def fit_zoom(width: int, height: int, tileset: tcod.tileset.Tileset) -> float:
    """Return the largest zoom step that fits the smallest console in this many pixels."""
    fit = min(
        width  / (tileset.tile_width  * config.SCREEN_WIDTH),
        height / (tileset.tile_height * config.SCREEN_HEIGHT),
    )
    return max(config.ZOOM_MIN, math.floor(fit / config.ZOOM_STEP) * config.ZOOM_STEP)


def max_zoom(context: tcod.context.Context, tileset: tcod.tileset.Tileset) -> float:
    """Return the largest zoom step that fits the smallest console in the window."""
    renderer = context.sdl_renderer
    assert renderer is not None
    width, height = renderer.output_size
    return fit_zoom(width, height, tileset)


def zoom_change(event: tcod.event.Event) -> float:
    """Return how much a key press changes the zoom: one step up, one step down, or nothing."""
    if not isinstance(event, tcod.event.KeyDown) or not event.mod & keys.ZOOM_MODIFIER:
        return 0.0

    if event.sym in keys.ZOOM_IN:
        return config.ZOOM_STEP

    if event.sym in keys.ZOOM_OUT:
        return -config.ZOOM_STEP

    return 0.0


def usable_area(window: tcod.sdl.video.Window) -> tuple[int, int, int, int]:
    """Return x, y, width and height of the monitor area where the inside of the window fits."""
    display = tcod.lib.SDL_GetDisplayForWindow(window.p)
    area    = tcod.ffi.new("SDL_Rect *")
    tcod.lib.SDL_GetDisplayUsableBounds(display, area)

    # The title bar is outside the window size, but it also needs room on the monitor
    title_bar = window.border_size[0]
    return area.x, area.y + title_bar, area.w, area.h - title_bar


def fit_window(context: tcod.context.Context, tileset: tcod.tileset.Tileset) -> float:
    """Size the window for the smallest console at the largest zoom its monitor allows."""
    window = context.sdl_window
    assert window is not None
    x, y, width, height = usable_area(window)

    # On some screens (macOS Retina) a window point is more than one pixel
    density = tcod.lib.SDL_GetWindowPixelDensity(window.p)
    zoom    = fit_zoom(round(width * density), round(height * density), tileset)

    window_width  = round(tileset.tile_width  * config.SCREEN_WIDTH  * zoom / density)
    window_height = round(tileset.tile_height * config.SCREEN_HEIGHT * zoom / density)
    window.size     = (window_width, window_height)
    window.position = (x + (width - window_width) // 2, y + (height - window_height) // 2)
    return zoom


# Part-22. Exercise 1: Remember the zoom
def load_zoom() -> float | None:
    """Return the zoom saved by the last run, or None if there is no usable one."""
    if not config.ZOOM_PATH.exists():
        return None

    try:
        text  = config.ZOOM_PATH.read_text(encoding="utf-8-sig", errors="replace")
        steps = math.floor(float(text) / config.ZOOM_STEP)

    except (OSError, ValueError, OverflowError) as ex:
        logger.warning("Could not read the zoom from %s: %s", config.ZOOM_PATH, ex)
        return None

    zoom = steps * config.ZOOM_STEP
    if zoom < config.ZOOM_MIN:
        logger.warning("%s: %s is smaller than the smallest zoom, ignored.", config.ZOOM_PATH, zoom)
        return None

    return zoom


# Part-22. Exercise 1: Remember the zoom
def save_zoom(zoom: float) -> None:
    try:
        config.ZOOM_PATH.parent.mkdir(parents=True, exist_ok=True)
        config.ZOOM_PATH.write_text(f"{zoom}\n", encoding="utf-8")

    except OSError:
        logger.exception("Could not save the zoom.")


def run(
    state: BaseGameState,
    context: tcod.context.Context,
    tileset: tcod.tileset.Tileset,
    on_exit: Callable[[BaseGameState], None] | None = None,
) -> None:
    """Drive the game state machine until SystemExit. Calls on_exit(state) before re-raising."""
    default_zoom   = fit_window(context, tileset)  # Part-22. Exercise 2: Reset the zoom
    preferred_zoom = default_zoom

    # Part-22. Exercise 1: Remember the zoom
    saved_zoom = load_zoom()
    if saved_zoom is not None:
        preferred_zoom = saved_zoom

    zoom           = min(preferred_zoom, max_zoom(context, tileset))
    console        = new_console(context, zoom)
    try:
        previous_time = time.monotonic()
        while True:
            now           = time.monotonic()
            delta_time    = now - previous_time
            previous_time = now

            state = state.update(delta_time)

            console.clear()
            state.on_render(console = console)
            context.present(console)

            timeout = state.frame_timeout
            for event in tcod.event.wait(timeout=timeout):
                event = context.convert_event(event)
                if isinstance(event, tcod.event.WindowResized):
                    zoom    = min(preferred_zoom, max_zoom(context, tileset))
                    console = new_console(context, zoom)
                    continue

                # Part-22. Exercise 2: Reset the zoom
                if (
                    isinstance(event, tcod.event.KeyDown)
                    and event.mod & keys.ZOOM_MODIFIER
                    and event.sym in keys.ZOOM_RESET
                ):
                    preferred_zoom = default_zoom
                    zoom           = min(preferred_zoom, max_zoom(context, tileset))
                    console        = new_console(context, zoom)
                    continue

                change = zoom_change(event)
                if change:
                    preferred_zoom = max(config.ZOOM_MIN, min(zoom + change, max_zoom(context, tileset)))
                    zoom           = preferred_zoom
                    console        = new_console(context, zoom)
                    continue

                state = state.handle_events(event)

            # Time spent waiting for the player must not count as animation time
            if timeout is None:
                previous_time = time.monotonic()

    except SystemExit:
        save_zoom(preferred_zoom)  # Part-22. Exercise 1: Remember the zoom
        if on_exit is not None:
            on_exit(state)
        raise


def save_game(state: BaseGameState) -> None:
    if isinstance(state, AnimationState):
        state = state.finish_now()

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


# Part-29. Exercise 3: A log file
def start_log_file() -> None:
    """Send the log to a file when the game runs without a terminal."""
    if not getattr(sys, "frozen", False):
        return

    try:
        config.SAVE_DIR.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            filename = config.LOG_PATH,
            filemode = "w",
            encoding = "utf-8",
            format   = "%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

    except OSError:
        # The log only helps to find problems; the game must start without it.
        return


def main() -> None:
    start_log_file()  # Part-29. Exercise 3: A log file

    # Part-28. Exercise 1: Key file problems on screen
    problems = keys.load_bindings(config.KEYS_PATH)
    state: BaseGameState = MainMenuState()
    if problems:
        state = PopupMessageState(state, "\n".join(problems), title="keys.toml")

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
        run(state, context, tileset, on_exit=save_game)


if __name__ == "__main__":
    main()
