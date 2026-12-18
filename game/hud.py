from __future__ import annotations

import math
from typing import TYPE_CHECKING

from game.data import colors, config, keys
from game.data.colors import Color
from game.entities.entity import Actor

if TYPE_CHECKING:
    from tcod.console import Console

    from game.entities.entity import Entity
    from game.map.game_map import GameMap


def _contrast_text_color(background: Color, light: Color, dark: Color) -> Color:
    return dark if background.grey.r > 128 else light

def _bar_background_at(
    x: int, bar_x: int, bar_width: int,
    filled_color: Color, empty_color: Color,
) -> Color:
    return filled_color if x < bar_x + bar_width else empty_color

def _print_bar_text(
    console: Console,
    text: str, x: int, y: int,
    bar_width: int,
    filled_color: Color, empty_color: Color,
    light_text_color: Color, dark_text_color: Color,
    bar_x: int = 0,
) -> None:
    for offset, character in enumerate(text):
        text_x = x + offset
        bg = _bar_background_at(
            x            = text_x,
            bar_x        = bar_x,
            bar_width    = bar_width,
            filled_color = filled_color,
            empty_color  = empty_color,
        )
        console.print(
            x    = text_x,
            y    = y,
            text = character,
            fg   = _contrast_text_color(bg, light_text_color, dark_text_color),
            bg   = bg,
        )


def render_panel(
    console: Console,
    y: int      = config.HUD_Y,
    height: int = config.HUD_HEIGHT,
) -> None:
    console.draw_rect(
        x      = 0,
        y      = y,
        width  = console.width,
        height = height,
        ch     = ord(' '),
        bg     = colors.HUD_BG,
    )


def render_bar(
    console: Console,
    current_value: float,
    maximum_value: float,
    total_width: int = config.BAR_WIDTH,
    y: int           = config.HUD_Y + 1,
) -> None:
    # Part-8. Exercise 1: Colored HP bar
    hp_ratio = float(current_value) / maximum_value
    bar_width = math.ceil(hp_ratio * total_width)
    if hp_ratio > 0.70:
        bar_color_fg = colors.HP_BAR_HEALTHY_FILLED
        bar_color_bg = colors.HP_BAR_HEALTHY_EMPTY
    elif hp_ratio > 0.30:
        bar_color_fg = colors.HP_BAR_INJURED_FILLED
        bar_color_bg = colors.HP_BAR_INJURED_EMPTY
    else:
        bar_color_fg = colors.HP_BAR_CRITICAL_FILLED
        bar_color_bg = colors.HP_BAR_CRITICAL_EMPTY

    console.draw_rect(
        x      = 0,
        y      = y,
        width  = total_width,
        height = 1,
        ch     = ord(' '),
        bg     = bar_color_bg,
    )

    if bar_width > 0:
        console.draw_rect(
            x      = 0,
            y      = y,
            width  = bar_width,
            height = 1,
            ch     = ord(' '),
            bg     = bar_color_fg,
        )

    hp_text = f"HP: {math.ceil(current_value)}/{math.ceil(maximum_value)}"
    _print_bar_text(
        console          = console,
        text             = hp_text,
        x                = (total_width - len(hp_text)) // 2,
        y                = y,
        bar_width        = bar_width,
        filled_color     = bar_color_fg,
        empty_color      = bar_color_bg,
        light_text_color = colors.BAR_TEXT,
        dark_text_color  = colors.BAR_TEXT_DARK,
    )


def render_xp_bar(
    console: Console,
    current_xp: int,
    xp_to_next_level: int,
    current_level: int,
    total_width: int      = config.BAR_WIDTH,
    y: int                = config.HUD_Y + 2,
) -> None:
    # Part-17. Exercise 1: XP display
    xp_ratio  = min(1.0, float(current_xp) / xp_to_next_level)
    bar_width = int(xp_ratio * total_width)
    if xp_ratio < 0.33:
        bar_color_fg = colors.XP_BAR_LOW_FILLED
        bar_color_bg = colors.XP_BAR_LOW_EMPTY
    elif xp_ratio < 0.66:
        bar_color_fg = colors.XP_BAR_MID_FILLED
        bar_color_bg = colors.XP_BAR_MID_EMPTY
    else:
        bar_color_fg = colors.XP_BAR_HIGH_FILLED
        bar_color_bg = colors.XP_BAR_HIGH_EMPTY

    console.draw_rect(
        x      = 0,
        y      = y,
        width  = total_width,
        height = 1,
        ch     = ord(" "),
        bg     = bar_color_bg,
    )

    if bar_width > 0:
        console.draw_rect(
            x      = 0,
            y      = y,
            width  = bar_width,
            height = 1,
            ch     = ord(" "),
            bg     = bar_color_fg,
        )

    _print_bar_text(
        console          = console,
        text             = f"{current_level:>2}",
        x                = 1,
        y                = y,
        bar_width        = bar_width,
        filled_color     = bar_color_fg,
        empty_color      = bar_color_bg,
        light_text_color = colors.LEVEL_UP,
        dark_text_color  = colors.BAR_TEXT_DARK,
    )

    xp_text  = f"XP: {current_xp}/{xp_to_next_level}"
    xp_width = total_width - config.XP_LEVEL_WIDTH
    _print_bar_text(
        console          = console,
        text             = xp_text,
        x                = config.XP_LEVEL_WIDTH + (xp_width - len(xp_text)) // 2,
        y                = y,
        bar_width        = bar_width,
        filled_color     = bar_color_fg,
        empty_color      = bar_color_bg,
        light_text_color = colors.BAR_TEXT,
        dark_text_color  = colors.BAR_TEXT_DARK,
    )


def render_gold(
    console: Console,
    gold: int,
    total_width: int = config.BAR_WIDTH,
    y: int           = config.HUD_Y,
) -> None:
    text = f"$ {gold}"
    console.print(
        x    = total_width - len(text),
        y    = y,
        text = text,
        fg   = colors.GOLD,
    )


def render_dungeon_level(
    console: Console,
    dungeon_floor: int,
    y: int = config.HUD_Y,
) -> None:
    # Part-19. Exercise 2: Final floor label
    if dungeon_floor == config.FINAL_FLOOR:
        text = "Final floor"
    else:
        text = f"Floor: {dungeon_floor}"

    console.print(
        x    = 0,
        y    = y,
        text = text,
        fg   = colors.FLOOR,
    )


def display_name(entity: Entity) -> str:
    if isinstance(entity, Actor) and not entity.is_alive:
        return f"remains of {entity.name}"
    return entity.name


def render_names_at_mouse_location(
    console: Console,
    x: int,
    y: int,
    mouse_location: tuple[int, int],
    game_map: GameMap,
) -> None:
    mouse_x, mouse_y = mouse_location

    if game_map.in_bounds(mouse_x, mouse_y) and game_map.visible[mouse_x, mouse_y]:
        # Part-8. Exercise 3: Entity details
        names_at: list[str] = []
        for entity in game_map.entities:
            if entity.x != mouse_x or entity.y != mouse_y:
                continue

            if isinstance(entity, Actor) and entity.is_alive:
                names_at.append(
                    f"{entity.name} "
                    f"(HP: {entity.fighter.hp:.1f}/{entity.fighter.max_hp:.1f}, "
                    f"ATK: {entity.fighter.attack:.1f}, "
                    f"DEF: {entity.fighter.defense:.1f})"
                )
            else:
                names_at.append(display_name(entity))

        names = ", ".join(names_at)
        console.print(x=x, y=y, text=names)


def render_help_hint(console: Console) -> None:
    hint = f"{keys.HELP.label} Help"
    console.print(
        x    = console.width - len(hint),
        y    = console.height - 1,
        text = hint,
        fg   = colors.HELP_HINT,
    )
