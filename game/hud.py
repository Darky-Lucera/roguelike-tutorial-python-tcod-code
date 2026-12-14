from __future__ import annotations

import math
from typing import TYPE_CHECKING

from game.data import colors, config, keys
from game.entities.entity import Actor

if TYPE_CHECKING:
    from tcod.console import Console

    from game.entities.entity import Entity
    from game.map.game_map import GameMap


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
    total_width: int,
    y: int = config.HUD_Y + 1,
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

    console.print(
        x    = 1,
        y    = y,
        text = f"HP: {math.ceil(current_value)}/{math.ceil(maximum_value)}",
        fg   = colors.BAR_TEXT,
    )


def render_gold(
    console: Console,
    gold: int,
    y: int = config.HUD_Y,
) -> None:
    console.print(
        x    = 0,
        y    = y,
        text = f"$ {gold}",
        fg   = colors.GOLD,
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
