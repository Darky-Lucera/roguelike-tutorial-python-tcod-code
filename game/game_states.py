# pylint: disable=too-many-lines
from __future__ import annotations

import logging
import math
import textwrap
from collections.abc import Callable
from typing import TYPE_CHECKING, ClassVar

import tcod
from tcod.image import Image

from game import hud
from game.actions import (
    Action,
    AreaTargetRequest,
    BumpAction,
    DropItem,
    EquipAction,
    EscapeAction,
    FireAction,
    ItemAction,
    PickupAction,
    TakeStairsAction,
    TargetRequest,
    WaitAction,
)
from game.animations import Animations
from game.data import colors, config, keys
from game.data.colors import Color
from game.entities.equipment_type import (
    EquipmentType,  # Part-24. Exercise 1: Show equipment bonuses in the inventory
)
from game.graveyard import (  # Part-20. Exercise 1: Graveyard
    RunRecord,
    best_runs,  # Part-20. Exercise 2: Hall of fame
    load_runs,
    make_record,
    new_records,  # Part-20. Exercise 3: New records
    save_runs,
)
from game.message_log import MessageLog
from game.morgue import describe_outcome, summary_rows, write_morgue
from game.setup_game import load_game, new_game

if TYPE_CHECKING:
    from game.engine import Engine
    from game.entities.entity import Actor, Item

logger = logging.getLogger(__name__)


def _draw_panel(
    console: tcod.console.Console,
    x: int,
    y: int,
    width: int,
    height: int,
    frame_color: Color,
    bg_color: Color,
    shadow: bool = True,
) -> None:
    if shadow:
        # Draw the panel shadow one tile down and to the right
        console.draw_rect(
            x      = x + 1,
            y      = y + 1,
            width  = width,
            height = height,
            ch     = ord(" "),
            bg     = colors.BLACK,
        )

    # Fill the panel interior with the selected background color
    console.draw_rect(
        x        = x,
        y        = y,
        width    = width,
        height   = height,
        ch       = ord(" "),
        fg       = frame_color,
        bg       = bg_color,
        bg_blend = tcod.constants.BKGND_SET,
    )

    # Draw the panel frame over the filled background
    console.draw_frame(
        x      = x,
        y      = y,
        width  = width,
        height = height,
        clear  = False,
        fg     = frame_color,
        bg     = bg_color,
    )


def _trim_text(text: str, max_width: int) -> str:
    ellipsis = "..."

    if len(text) <= max_width:
        return text

    if max_width <= len(ellipsis):
        return text[:max_width]

    return text[:max_width - len(ellipsis)] + ellipsis


# Part-24. Exercise 1: Show equipment bonuses in the inventory
def _item_display_name(item: Item) -> str:
    equippable = item.equippable
    if equippable is None:
        return item.name

    if equippable.ranged:
        return f"{item.name} (+{equippable.dexterity_bonus:g} dexterity)"

    if equippable.equipment_type == EquipmentType.WEAPON:
        return f"{item.name} (+{equippable.attack_bonus:g} attack)"

    return f"{item.name} (+{equippable.defense_bonus:g} defense)"


class BaseGameState:

    @property
    def frame_timeout(self) -> float | None:
        """Seconds to wait for input before the next frame. None waits for input."""
        return None

    def update(self, _delta_time: float) -> BaseGameState:
        return self

    def handle_events(self, event: tcod.event.Event) -> BaseGameState:
        state = self.dispatch(event)
        if isinstance(state, BaseGameState):
            return state

        return self

    def dispatch(self, event: tcod.event.Event) -> Action | BaseGameState | None:
        match event:
            case tcod.event.Quit():
                raise SystemExit()

            case tcod.event.KeyDown():
                return self.event_keydown(event)

            case tcod.event.MouseButtonDown():
                return self.event_mousebuttondown(event)

        return None

    def event_keydown(self, _event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        return None

    def event_mousebuttondown(self, _event: tcod.event.MouseButtonDown) -> Action | None:
        return None

    def on_render(self, console: tcod.console.Console) -> None:
        raise NotImplementedError()


def _help_text() -> str:
    rows: list[tuple[str, str]] = []
    for section, commands in keys.HELP_SECTIONS.items():
        rows.append((section, ""))
        rows.extend((command.label, command.description) for command in commands)
        rows.append(("", ""))

    rows.append(("Targeting", ""))
    rows.extend((command.label, command.description) for command in keys.TARGETING_HELP)
    rows.extend(keys.TARGETING_MODIFIERS)
    rows.append(("", ""))

    rows.append(("Window", ""))
    rows.extend(keys.WINDOW_HELP)

    label_width = max(len(label) for label, _ in rows)
    return "\n".join(f"{label:<{label_width}}  {description}" for label, description in rows)


def _stat_text(base: float, bonus: float) -> str:
    if bonus == 0:
        return f"{base:g}"

    return f"{base + bonus:g} ({base:g} + {bonus:g} from equipment)"


# Part-24. Exercise 2: Worn equipment on the character screen
def _slot_text(item: Item | None) -> str:
    return "None" if item is None else _item_display_name(item)


def _character_text(engine: Engine) -> str:
    player    = engine.player
    level     = player.level
    fighter   = player.fighter
    equipment = player.equipment

    rows = [
        ("Level",   f"{level.current_level}"),
        ("XP",      f"{level.current_xp} / {level.xp_to_next_level}"),
        ("HP",      f"{fighter.hp:.1f} / {fighter.max_hp:.1f}"),
        ("Attack",  _stat_text(fighter.base_strength, equipment.attack_bonus)),
        ("Defense", _stat_text(fighter.base_defense,  equipment.defense_bonus)),
        ("Dexterity", _stat_text(fighter.base_dexterity, equipment.dexterity_bonus)),
        # Part-24. Exercise 2: Worn equipment on the character screen
        ("Weapon",  _slot_text(equipment.weapon)),
        ("Armor",   _slot_text(equipment.armor)),
    ]
    label_width = max(len(label) for label, _ in rows)
    return "\n".join(f"{label:<{label_width}}  {value}" for label, value in rows)


class PopupMessageState(BaseGameState):
    """Display a message rendered over the parent state with a darkened overlay."""

    def __init__(self, parent_state: BaseGameState, text: str, title: str = "Message") -> None:
        self.parent = parent_state
        self.text   = text
        self.title  = title

    def on_render(self, console: tcod.console.Console) -> None:
        self.parent.on_render(console)

        # Dim the screen behind the popup
        console.fg[:] = console.fg // 2
        console.bg[:] = console.bg // 2

        title = f" {self.title} "
        hint = "Press any key"
        max_lines = max(1, console.height - 8)
        max_width = console.width - 10
        lines: list[str] = []
        for raw_line in self.text.split("\n"):
            # Wrap long lines instead of cutting them, like the message log
            lines.extend(textwrap.wrap(raw_line, max_width) or [""])
        lines = lines[:max_lines]
        width = min(
            console.width - 4,
            max(len(title), len(hint), *(len(line) for line in lines)) + 6,
        )
        height = len(lines) + 5
        x      = (console.width  - width)  // 2
        y      = (console.height - height) // 2

        # Draw the popup box
        _draw_panel(console, x, y, width, height, colors.POPUP_FRAME, colors.POPUP_BG)

        # Draw the popup title over the frame
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.POPUP_TITLE,
            bg   = colors.POPUP_BG,
        )

        # Center the text as one block, so lines that start in the same column stay aligned
        text_x = (console.width - max(len(line) for line in lines)) // 2
        for i, line in enumerate(lines):
            # Draw each message line inside the popup
            console.print(
                x    = text_x,
                y    = y + 2 + i,
                text = line,
                fg   = colors.POPUP_TEXT,
                bg   = colors.POPUP_BG,
            )

        # Draw the close hint at the bottom of the popup
        console.print(
            x         = console.width // 2,
            y         = y + height - 2,
            text      = hint,
            fg        = colors.POPUP_DIM,
            bg        = colors.POPUP_BG,
            alignment = tcod.constants.CENTER,
        )

    def event_keydown(self, _event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        return self.parent


# Part-20. Exercise 2: Hall of fame
def _hall_of_fame_line(rank: int, run: RunRecord) -> str:
    return f"{rank}. {run['outcome']:<32} {run['kills']:>4} kills  {run['date']}"


class MainMenuState(BaseGameState):
    """Renders the main menu and handles its options."""

    def __init__(self, author: str = "by caragones") -> None:
        self.author = author
        self._bg = Image.from_file(config.RES_DIR / "menu_background.png")
        # Part-20. Exercise 2: Hall of fame
        self.best_runs = best_runs(load_runs(), config.HALL_OF_FAME_SIZE)

    def on_render(self, console: tcod.console.Console) -> None:
        menu = tcod.console.Console(config.SCREEN_WIDTH, config.SCREEN_HEIGHT, order="F")
        self._render_menu(menu)
        menu.blit(
            dest   = console,
            dest_x = (console.width  - menu.width)  // 2,
            dest_y = (console.height - menu.height) // 2,
        )

    def _render_menu(self, console: tcod.console.Console) -> None:
        # Draw the main menu background image
        console.draw_semigraphics(self._bg, 0, 0)

        menu_options = [
            (keys.NEW_GAME, True),
            (keys.CONTINUE, config.SAVE_PATH.exists()),
            (keys.QUIT,     True),
        ]

        title_text = "ROGUELIKE TUTORIAL"
        width      = max(len(title_text) + 4, console.width // 2 - 2)
        height     = len(menu_options) + 6
        x          = (console.width  - width)  // 2
        y          = console.height // 3 - 5

        # Draw the main box containing the title and options
        _draw_panel(
            console,
            x,
            y,
            width,
            height,
            colors.MENU_TITLE,
            colors.MENU_ROW_BG,
            shadow = False,
        )

        title = f" {title_text} "
        # Draw the centered title over the top frame
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.MENU_TITLE,
            bg   = colors.MENU_BG,
        )

        key_width = max(len(command.label) for command, _ in menu_options) + 2
        row_x     = x + 4

        for i, (command, enabled) in enumerate(menu_options):
            row = y + 3 + i
            fg = colors.MENU_TEXT if enabled else colors.MENU_TEXT_DISABLED
            # Draw the key bound to this option
            console.print(
                row_x + 2,
                row,
                command.label,
                fg = colors.BLACK if enabled else colors.MENU_TEXT_DISABLED,
                bg = colors.MENU_ACCENT if enabled else colors.MENU_BG,
            )

            # Draw the option description
            console.print(
                row_x + key_width + 2,
                row,
                command.description,
                fg = fg,
            )

        # Part-20. Exercise 2: Hall of fame
        if self.best_runs:
            self._render_hall_of_fame(console, y + height + 3)

        # Draw the author credit in the bottom-right corner
        console.print(
            console.width - 2,
            console.height - 2,
            self.author,
            fg        = colors.MENU_DIM,
            alignment = tcod.constants.RIGHT,
        )

    # Part-20. Exercise 2: Hall of fame
    def _render_hall_of_fame(self, console: tcod.console.Console, y: int) -> None:
        lines = [_hall_of_fame_line(rank, run) for rank, run in enumerate(self.best_runs, start=1)]

        title  = " HALL OF FAME "
        width  = max(len(title) + 4, max(len(line) for line in lines) + 6)
        height = len(lines) + 4
        x      = (console.width - width) // 2

        _draw_panel(
            console,
            x,
            y,
            width,
            height,
            colors.MENU_ACCENT,
            colors.MENU_ROW_BG,
            shadow = False,
        )
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.MENU_TITLE,
            bg   = colors.MENU_BG,
        )

        for i, (line, run) in enumerate(zip(lines, self.best_runs, strict=True)):
            console.print(
                x    = x + 3,
                y    = y + 2 + i,
                text = line,
                fg   = colors.VICTORY_FRAME if run["won"] else colors.MENU_TEXT,
            )

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        key = event.sym

        if key in keys.NEW_GAME:
            engine = new_game()
            return MainGameState(engine)

        if key in keys.QUIT:
            raise SystemExit()

        if key in keys.CONTINUE:
            if not config.SAVE_PATH.exists():
                return PopupMessageState(self, "No saved game to load.")

            try:
                state = load_game(config.SAVE_PATH)

            except FileNotFoundError:
                return PopupMessageState(self, "No saved game to load.")

            except (RuntimeError, OSError) as ex:
                return PopupMessageState(self, f"Failed to load save:\n{ex}")

            # Part-17. Exercise 2: XP from exploration
            if isinstance(state, MainGameState) and state.engine.player.level.requires_level_up:
                return LevelUpState(state.engine)

            return state

        return None


class GameState(BaseGameState):
    # Shared by every game state, and not saved: pickle keeps only instance attributes
    last_console: ClassVar[tcod.console.Console | None] = None

    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        self.floors_before = 0  # Part-16. Exercise 1: Autosave on a new floor

    def handle_events(self, event: tcod.event.Event) -> BaseGameState:
        action: Action | BaseGameState | None = None
        match event:
            case tcod.event.Quit():
                action = EscapeAction()

            case tcod.event.MouseMotion():
                self.engine.update_mouse_location(event.integer_position)
                return self

            case tcod.event.MouseButtonDown():
                action = self.event_mousebuttondown(event)  # pylint: disable=assignment-from-none

            case tcod.event.KeyDown():
                action = self.event_keydown(event)  # pylint: disable=assignment-from-none

        if isinstance(action, BaseGameState):
            return action

        self.floors_before = len(self.engine.game_world.floors)  # Part-16. Exercise 1: Autosave on a new floor
        if action is None or not self.engine.start_turn(action):
            return self

        return self.play_animations(then=self.run_enemy_turns)

    def play_animations(self, then: Callable[[], BaseGameState]) -> BaseGameState:
        """Play the pending animations, if any, and then call `then`."""
        # End now what needs no real time, so a key pressed right after the action is not lost
        Animations.update(0.0, self.engine.game_map)
        if Animations.playing:
            return AnimationState(self.engine, on_done=then)

        return then()

    # Part-27. Exercise 2: One enemy at a time
    def run_enemy_turns(self, waiting: list[Actor] | None = None) -> BaseGameState:
        if waiting is None:
            waiting = self.engine.enemies()

        self.engine.handle_enemy_turns(waiting)
        if waiting and self.engine.player.is_alive:
            return self.play_animations(then=lambda: self.run_enemy_turns(waiting))

        return self.play_animations(then=self.finish_turn)

    def finish_turn(self) -> BaseGameState:
        self.engine.end_turn()

        if not self.engine.player.is_alive:
            new_state = GameOverState(self.engine)
            new_state.on_enter()
            return new_state

        if self.engine.won:
            new_state = VictoryState(self.engine)
            new_state.on_enter()
            return new_state

        # Part-16. Exercise 1: Autosave on a new floor
        if len(self.engine.game_world.floors) > self.floors_before:
            self.autosave()

        if self.engine.player.level.requires_level_up:
            return LevelUpState(self.engine)

        if isinstance(self, ActionModalState):
            return MainGameState(self.engine)

        return self

    # Part-16. Exercise 1: Autosave on a new floor
    def autosave(self) -> None:
        try:
            self.engine.save_as(config.SAVE_PATH, self)
        except Exception:  # pylint: disable=broad-exception-caught
            logger.exception("Could not autosave the game.")
            return

        MessageLog.add_message("Game saved.")

    def use_item(self, item: Item) -> Action | BaseGameState | None:
        if item.equippable:
            return EquipAction(item=item)

        if item.consumable is None:
            return None

        request = item.consumable.get_action(self.engine.player, self.engine)
        if not isinstance(request, TargetRequest):
            return request

        MessageLog.add_message(request.prompt, colors.NEEDS_TARGET)
        if isinstance(request, AreaTargetRequest):
            return AreaRangedAttackState(
                self.engine,
                item   = request.item,
                radius = request.radius,
                color  = request.color,
            )

        return SingleRangedAttackState(self.engine, request.item)

    def event_keydown(self, _event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        return None

    def event_mousebuttondown(self, _event: tcod.event.MouseButtonDown) -> Action | None:
        return None

    def on_render(self, console: tcod.console.Console) -> None:
        if console is not GameState.last_console:
            # A new size or zoom puts another tile under the pointer: ignore it until the mouse moves
            GameState.last_console = console
            self.engine.update_mouse_location((-1, -1))

        camera        = self.engine.camera
        camera.width  = console.width
        camera.height = console.height - config.HUD_HEIGHT
        self.update_camera()  # Part-21. Exercise 2: Look mode
        game_map = self.engine.game_map
        area_x, area_y = camera.visible_area(game_map.width, game_map.height)

        world = self.engine.world_console()
        self.on_render_world(world)
        world.blit(
            dest   = console,
            dest_x = area_x.start - camera.x,
            dest_y = area_y.start - camera.y,
            src_x  = area_x.start,
            src_y  = area_y.start,
            width  = area_x.stop - area_x.start,
            height = area_y.stop - area_y.start,
        )

        self.engine.render_hud(console)

    # Part-21. Exercise 2: Look mode
    def update_camera(self) -> None:
        self.engine.update_camera()

    def on_render_world(self, world: tcod.console.Console) -> None:
        """Draw what is on the map, in map coordinates."""
        game_map = self.engine.game_map
        area     = self.engine.camera.visible_area(game_map.width, game_map.height)
        game_map.render(world, area)


class MainGameState(GameState):
    def __init__(self, engine: Engine) -> None:
        super().__init__(engine)
        # A selector may have left its cursor in mouse_location
        engine.update_mouse_location(engine.mouse_screen_location)

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        key = event.sym

        # Part-8. Exercise 2: Scroll the message panel
        if key in keys.LOG_SCROLL_UP:
            MessageLog.scroll_up()
            return None

        if key in keys.LOG_SCROLL_DOWN:
            MessageLog.scroll_down()
            return None

        direction = keys.move_direction(key)
        if direction is not None:
            dx, dy = direction
            return BumpAction(dx, dy)

        if key in keys.WAIT:
            return WaitAction()

        if key in keys.CHARACTER:
            return PopupMessageState(self, _character_text(self.engine), title="Character")

        if key in keys.HELP:
            return PopupMessageState(self, _help_text(), title="Help")

        if key in keys.MAIN_MENU:
            try:
                self.engine.save_as(config.SAVE_PATH, self)
                print(f"Game saved at {config.SAVE_PATH}.")

            except Exception:  # pylint: disable=broad-exception-caught
                logger.exception("Could not save the game.")
                return PopupMessageState(
                    self,
                    "Could not save the game.\nSee the terminal for details.",
                )

            return MainMenuState()

        if key in keys.PICKUP:
            return PickupAction()

        if key in keys.INVENTORY:
            return InventoryUseState(self.engine)

        if key in keys.DROP:
            return InventoryDropState(self.engine)

        if key in keys.FIRE:
            return self.shoot_nearest_enemy()

        if key in keys.AIM:
            return self.aim()

        if key in keys.STAIRS:
            return TakeStairsAction()

        # Part-21. Exercise 2: Look mode
        if key in keys.LOOK:
            return LookState(self.engine)

        # Part-10. Exercise 3: Persistent item keys
        for item in self.engine.player.inventory.items:
            if item.key is not None and item.key == key:
                return self.use_item(item)

        return None

    def bow_ready(self) -> bool:
        if self.engine.player.equipment.has_ranged_weapon:
            return True

        MessageLog.add_message("You have no bow equipped.", colors.INVALID)
        return False

    def shoot_nearest_enemy(self) -> Action | None:
        if not self.bow_ready():
            return None

        player   = self.engine.player
        game_map = self.engine.game_map
        targets = [
            actor for actor in game_map.actors
            if actor is not player
            and game_map.visible[actor.x, actor.y]
            and game_map.has_line_of_sight(player.x, player.y, actor.x, actor.y)
        ]
        if not targets:
            MessageLog.add_message("No enemy in sight.", colors.INVALID)
            return None

        target = min(targets, key=lambda actor: player.distance(actor.x, actor.y))
        return FireAction(target.x, target.y)

    def aim(self) -> BaseGameState | None:
        if not self.bow_ready():
            return None

        MessageLog.add_message("Select a target.", colors.NEEDS_TARGET)
        return AimState(self.engine)

    def on_render(self, console: tcod.console.Console) -> None:
        super().on_render(console)
        hud.render_help_hint(console)


class GameOverState(GameState):
    TITLE        = "GAME OVER"
    MESSAGE      = "The dungeon claims another adventurer"
    FG_COLOR     = colors.GAME_OVER_FRAME
    BG_COLOR     = colors.GAME_OVER_PANEL_BG
    ROW_BG_COLOR = colors.GAME_OVER_ROW_BG
    BAR_COLOR    = colors.GAME_OVER_KILL_BAR
    CARD_WIDTH   = 21
    CARD_GAP     = 2

    # Part-20. Exercise 3: New records
    def __init__(self, engine: Engine) -> None:
        super().__init__(engine)
        self.new_records: list[str] = []

    def on_enter(self) -> None:
        try:
            config.SAVE_PATH.unlink(missing_ok=True)
        except OSError:
            logger.exception("Could not delete the save file.")

        # A failed write loses the morgue file, never the final screen
        try:
            path = write_morgue(self.engine)
        except OSError:
            logger.exception("Failed to write the morgue file.")
        else:
            MessageLog.add_message(f"Morgue file saved as {path.name}.")

        # Part-20. Exercise 1: Graveyard
        try:
            runs   = load_runs()
            record = make_record(self.engine)
            self.new_records = new_records(record, runs)  # Part-20. Exercise 3: New records
            save_runs([*runs, record])
        except OSError:
            logger.exception("Failed to update the graveyard.")

    def on_render(self, console: tcod.console.Console) -> None:
        super().on_render(console)

        # Dim the map background to highlight the game-over screen
        console.fg[:] = console.fg // 2
        console.bg[:] = console.bg // 2

        title   = f" {self.TITLE} "
        message = self.MESSAGE
        outcome = describe_outcome(self.engine)
        # Part-13. Exercise 1: Return to main menu on death
        hint_key  = keys.QUIT.label
        hint_text = "Return to menu"
        hint      = f"{hint_key} {hint_text}"
        # Part-20. Exercise 3: New records
        records   = f"New record: {', '.join(self.new_records)}!" if self.new_records else ""

        stat_rows   = summary_rows(self.engine)
        kills       = self.engine.run_stats.kills.most_common()
        card_height = max(len(stat_rows), len(kills), 1)
        cards_width = 2 * self.CARD_WIDTH + self.CARD_GAP

        width   = max(
            len(title) + 4,
            len(message) + 6,
            len(outcome) + 6,
            len(hint) + 6,
            len(records) + 6,  # Part-20. Exercise 3: New records
            cards_width + 6,
        )
        height  = card_height + 9
        # Part-20. Exercise 3: New records
        if records:
            height += 1
        x = (console.width  - width)  // 2
        y = (console.height - height) // 2

        # Draw the game-over box
        _draw_panel(console, x, y, width, height, self.FG_COLOR, self.BG_COLOR)

        # Draw the centered game-over title over the frame
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.GAME_OVER_TITLE,
            bg   = self.BG_COLOR,
        )

        # Draw the main game-over line
        console.print(
            x         = console.width // 2,
            y         = y + 2,
            text      = message,
            fg        = colors.GAME_OVER_TEXT,
            alignment = tcod.constants.CENTER,
        )

        console.print(
            x         = console.width // 2,
            y         = y + 3,
            text      = outcome,
            fg        = colors.GAME_OVER_DIM,
            alignment = tcod.constants.CENTER,
        )

        cards_y = y + 5
        # Part-20. Exercise 3: New records
        if records:
            console.print(
                x         = console.width // 2,
                y         = y + 4,
                text      = records,
                fg        = colors.NEW_RECORD,
                alignment = tcod.constants.CENTER,
            )
            cards_y += 1

        cards_x = x + (width - cards_width) // 2
        self._render_stats_card(console, cards_x, cards_y, card_height, stat_rows)
        self._render_kills_card(
            console,
            cards_x + self.CARD_WIDTH + self.CARD_GAP,
            cards_y,
            card_height,
            kills,
        )

        # Part-13. Exercise 1: Return to main menu on death
        # Draw the hint for returning to the main menu
        hint_x = (console.width - len(hint)) // 2
        hint_y = y + height - 2
        # Draw the key that returns to the main menu
        console.print(
            x    = hint_x,
            y    = hint_y,
            text = hint_key,
            fg   = colors.BLACK,
            bg   = colors.GAME_OVER_ACCENT,
        )

        # Draw the description for the return-to-menu action
        console.print(
            x    = hint_x + len(hint_key) + 1,
            y    = hint_y,
            text = hint_text,
            fg   = colors.GAME_OVER_DIM,
        )

    def _render_card(
        self,
        console: tcod.console.Console,
        x: int,
        y: int,
        height: int,
        title: str,
    ) -> None:
        console.print(x=x + 1, y=y, text=title, fg=colors.GAME_OVER_TITLE)
        console.draw_rect(
            x      = x,
            y      = y + 1,
            width  = self.CARD_WIDTH,
            height = height,
            ch     = ord(" "),
            bg     = self.ROW_BG_COLOR,
        )

    def _render_stats_card(
        self,
        console: tcod.console.Console,
        x: int,
        y: int,
        height: int,
        rows: list[tuple[str, str]],
    ) -> None:
        self._render_card(console, x, y, height, "Run")

        right = x + self.CARD_WIDTH - 2
        for i, (label, value) in enumerate(rows, start=1):
            console.print(x=x + 1, y=y + i, text=label, fg=colors.GAME_OVER_DIM)
            console.print(
                x         = right,
                y         = y + i,
                text      = value,
                fg        = colors.GAME_OVER_TEXT,
                alignment = tcod.constants.RIGHT,
            )

    def _render_kills_card(
        self,
        console: tcod.console.Console,
        x: int,
        y: int,
        height: int,
        kills: list[tuple[str, int]],
    ) -> None:
        self._render_card(console, x, y, height, "Kills")

        right = x + self.CARD_WIDTH - 2
        console.print(
            x         = right,
            y         = y,
            text      = str(self.engine.run_stats.total_kills),
            fg        = colors.GAME_OVER_DIM,
            alignment = tcod.constants.RIGHT,
        )

        if not kills:
            console.print(x=x + 1, y=y + 1, text="Nobody", fg=colors.GAME_OVER_DIM)
            return

        most_kills = kills[0][1]
        bar_x      = x + 2
        for i, (name, count) in enumerate(kills, start=1):
            # The bar behind each name compares its count with the most killed monster
            bar_width = max(1, round((x + self.CARD_WIDTH - bar_x) * count / most_kills))
            console.draw_rect(
                x      = bar_x,
                y      = y + i,
                width  = bar_width,
                height = 1,
                ch     = ord(" "),
                bg     = self.BAR_COLOR,
            )

            # A black tile shows the glyph in its true color, as on the map
            char, color = self.engine.run_stats.kill_looks[name]
            console.print(x=x + 1, y=y + i, text=char, fg=color, bg=colors.BLACK)
            console.print(x=x + 3, y=y + i, text=name, fg=colors.GAME_OVER_TEXT)
            console.print(
                x         = right,
                y         = y + i,
                text      = str(count),
                fg        = colors.GAME_OVER_TEXT,
                alignment = tcod.constants.RIGHT,
            )

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        if event.sym in keys.QUIT:
            return MainMenuState()  # Part-13. Exercise 1: Return to main menu on death

        return None


class AnimationState(GameState):
    """Plays the pending animations, then continues the turn. Ignores input."""

    def __init__(self, engine: Engine, on_done: Callable[[], BaseGameState]) -> None:
        super().__init__(engine)
        self.on_done = on_done

    @property
    def frame_timeout(self) -> float | None:
        return config.FRAME_TIME

    def update(self, delta_time: float) -> BaseGameState:
        Animations.update(delta_time, self.engine.game_map)
        if Animations.playing:
            return self

        return self.on_done()

    def handle_events(self, event: tcod.event.Event) -> BaseGameState:
        if isinstance(event, tcod.event.Quit):
            raise SystemExit()

        if isinstance(event, tcod.event.MouseMotion):
            self.engine.update_mouse_location(event.integer_position)

        return self

    def on_render_world(self, world: tcod.console.Console) -> None:
        super().on_render_world(world)
        Animations.render(world, self.engine.game_map)

    def finish_now(self) -> BaseGameState:
        """Apply every pending effect and the rest of the turn without animating."""
        state: BaseGameState = self
        while isinstance(state, AnimationState):
            Animations.finish_all(self.engine.game_map)
            state = state.on_done()

        return state


class VictoryState(GameOverState):
    TITLE        = "VICTORY"
    MESSAGE      = "The Durum is yours. You beat the dungeon!"
    FG_COLOR     = colors.VICTORY_FRAME
    BG_COLOR     = colors.VICTORY_PANEL_BG
    ROW_BG_COLOR = colors.VICTORY_ROW_BG
    BAR_COLOR    = colors.VICTORY_KILL_BAR


class ActionModalState(GameState):
    """State that returns to the main game after a successful action."""


class InventoryState(ActionModalState):
    """Base class for inventory screens (use and drop share the same UI)."""

    TITLE        = "<missing title>"
    PROMPT       = "<missing prompt>"
    EMPTY_TEXT   = "Your pack is empty."
    FG_COLOR     = colors.WHITE
    BG_COLOR     = colors.BLACK
    ACCENT_COLOR = colors.WHITE
    ROW_BG_COLOR = colors.BLACK

    # Part-10. Exercise 1: Item stacking
    @staticmethod
    def stack_items(items: list[Item]) -> list[list[Item]]:
        stacks_by_name: dict[str, list[Item]] = {}
        for item in items:
            stacks_by_name.setdefault(item.name, []).append(item)

        stacks = list(stacks_by_name.values())

        # Part-10. Exercise 3: Persistent item keys
        stacks.sort(key=lambda s: s[0].key or 0)

        return stacks

    # Part-10. Exercise 1: Item stacking
    @staticmethod
    def stack_name(stack: list[Item]) -> str:
        if len(stack) > 1:
            return f"{_item_display_name(stack[0])} (x{len(stack)})"  # Part-24. Exercise 1: Show equipment bonuses in the inventory

        return _item_display_name(stack[0])  # Part-24. Exercise 1: Show equipment bonuses in the inventory

    def _grouped_items(self) -> tuple[list[list[Item]], list[list[Item]], list[list[Item]]]:
        """Equipped, carried equippable, and other, as stacks."""
        equipment = self.engine.player.equipment

        equipped:   list[list[Item]] = []
        equippable: list[list[Item]] = []
        other:      list[list[Item]] = []
        for stack in self.stack_items(self.engine.player.inventory.items):
            item = stack[0]
            if equipment.item_is_equipped(item):
                equipped.append(stack)
            elif item.equippable is not None:
                equippable.append(stack)
            else:
                other.append(stack)

        return equipped, equippable, other

    def _inventory_rows(self) -> list[tuple[str, str, list[Item] | None]]:
        """Display rows as (kind, label, stack); kind is header, blank or item."""
        equipped, equippable, other = self._grouped_items()

        rows: list[tuple[str, str, list[Item] | None]] = []

        for header, group in (
            ("Equipped",   equipped),
            ("Equippable", equippable),
            ("Items",      other),
        ):
            if not group:
                continue

            if rows:
                rows.append(("blank", "", None))

            rows.append(("header", header, None))
            for stack in group:
                key   = stack[0].key
                label = chr(key) if key is not None else "-"
                rows.append(("item", label, stack))

        return rows

    def on_render(self, console: tcod.console.Console) -> None:
        super().on_render(console)  # draws the map behind the overlay

        # Dim the map background to highlight the inventory
        console.fg[:] = console.fg // 2
        console.bg[:] = console.bg // 2

        inventory = self.engine.player.inventory

        # Part-10. Exercise 1: Item stacking
        item_stacks = self.stack_items(inventory.items)
        rows           = self._inventory_rows()
        number_of_rows = len(rows)

        slot_count   = f"({len(inventory.items)} / {inventory.capacity} slots)"
        max_height   = console.height - 4
        height       = min(max(8, number_of_rows + 7), max_height)
        visible_rows = min(number_of_rows, max(0, height - 7))

        # Part-10. Exercise 1: Item stacking
        item_width = max((len(self.stack_name(stack)) for stack in item_stacks), default=0) + 18
        width = min(
            console.width - 4,
            max(
                46,
                len(self.TITLE) + 4,
                len(self.PROMPT) + 6,
                len(slot_count) + 6,
                item_width,
            ),
        )

        x = (console.width  - width)  // 2
        y = (console.height - height) // 2

        # Draw the inventory box
        _draw_panel(console, x, y, width, height, self.FG_COLOR, self.BG_COLOR)

        title = f" {self.TITLE} "
        # Draw the inventory title over the frame
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.INVENTORY_MENU_TITLE,
            bg   = self.BG_COLOR,
        )

        # Draw the main help text
        console.print(
            x         = console.width // 2,
            y         = y + 2,
            text      = self.PROMPT,
            fg        = colors.INVENTORY_MENU_TEXT,
            alignment = tcod.constants.CENTER,
        )

        row_x = x + 3
        row_width = width - 6
        if visible_rows > 0:
            name_width = max(1, row_width - 12)
            # Part-10. Exercise 1: Item stacking
            for i, (kind, label, stack) in enumerate(rows[:visible_rows]):
                row_y = y + 4 + i

                # A blank row is a true gap: draw nothing, not even a background
                if kind == "blank":
                    continue

                # Draw the background for one row
                console.draw_rect(
                    x      = row_x,
                    y      = row_y,
                    width  = row_width,
                    height = 1,
                    ch     = ord(" "),
                    bg     = self.ROW_BG_COLOR,
                )

                if kind == "header":
                    console.print(
                        row_x,
                        row_y,
                        label,
                        fg = colors.INVENTORY_MENU_DIM,
                        bg = self.ROW_BG_COLOR,
                    )
                    continue

                assert stack is not None
                item = stack[0]

                # Draw the key that selects this item
                console.print(
                    row_x + 2,
                    row_y,
                    f"[ {label} ]",
                    fg = colors.INVENTORY_MENU_KEY,
                    bg = self.ACCENT_COLOR,
                )

                # Draw the item glyph using its own color
                console.print(
                    row_x + 8,
                    row_y,
                    item.char,
                    fg = item.color,
                    bg = self.ROW_BG_COLOR,
                )

                # Draw the item name, trimmed if it does not fit
                console.print(
                    row_x + 10,
                    row_y,
                    _trim_text(self.stack_name(stack), name_width),  # Part-10. Exercise 1: Item stacking
                    fg = colors.INVENTORY_MENU_TEXT,
                    bg = self.ROW_BG_COLOR,
                )

        else:
            row_y = y + 4

            # Draw the empty row when there are no items
            console.draw_rect(
                x      = row_x,
                y      = row_y,
                width  = row_width,
                height = 1,
                ch     = ord(" "),
                bg     = self.ROW_BG_COLOR,
            )

            # Draw the empty-inventory message
            console.print(
                x         = console.width // 2,
                y         = row_y,
                text      = self.EMPTY_TEXT,
                fg        = colors.INVENTORY_MENU_DIM,
                bg        = self.ROW_BG_COLOR,
                alignment = tcod.constants.CENTER,
            )

        # Draw the used-slots counter after the item list
        console.print(
            x         = console.width // 2,
            y         = y + height - 2,
            text      = slot_count,
            fg        = colors.INVENTORY_MENU_DIM,
            bg        = self.BG_COLOR,
            alignment = tcod.constants.CENTER,
        )

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        player = self.engine.player
        key = event.sym
        if key in keys.EXIT:
            return MainGameState(self.engine)

        # Part-10. Exercise 1: Item stacking
        # Part-10. Exercise 3: Persistent item keys
        for stack in self.stack_items(player.inventory.items):
            if stack[0].key is not None and stack[0].key == key:
                return self.on_item_selected(stack[0])

        # Part-10. Exercise 3: Persistent item keys
        # Equipment uses number keys, so reject stray digits too.
        if ord("a") <= int(key) <= ord("z") or ord("0") <= int(key) <= ord("9"):
            MessageLog.add_message("Invalid entry.", colors.INVALID)
            return None

        return super().event_keydown(event)

    def on_item_selected(self, item: Item) -> Action | BaseGameState | None:
        raise NotImplementedError()


class InventoryUseState(InventoryState):
    TITLE        = "Use Item"
    PROMPT       = "Select an item to use:"
    FG_COLOR     = colors.INVENTORY_USE_FG
    BG_COLOR     = colors.INVENTORY_USE_BG
    ACCENT_COLOR = colors.INVENTORY_USE_ACCENT
    ROW_BG_COLOR = colors.INVENTORY_USE_ROW_BG

    def on_item_selected(self, item: Item) -> Action | BaseGameState | None:
        return self.use_item(item)


class InventoryDropState(InventoryState):
    TITLE        = "Drop Item"
    PROMPT       = "Select an item to drop:"
    FG_COLOR     = colors.INVENTORY_DROP_FG
    BG_COLOR     = colors.INVENTORY_DROP_BG
    ACCENT_COLOR = colors.INVENTORY_DROP_ACCENT
    ROW_BG_COLOR = colors.INVENTORY_DROP_ROW_BG

    def on_item_selected(self, item: Item) -> Action | None:
        return DropItem(item=item)


class SelectIndexState(ActionModalState):
    """Base for states that ask the player to select a map tile."""

    def __init__(self, engine: Engine) -> None:
        super().__init__(engine)
        player = self.engine.player
        # The player may have moved since the last frame
        engine.update_camera()
        engine.mouse_location = player.x, player.y

    # Part-21. Exercise 2: Look mode
    def update_camera(self) -> None:
        """Do nothing: here the view follows the cursor, not the player."""

    def on_render_world(self, world: tcod.console.Console) -> None:
        super().on_render_world(world)

        x, y = self.engine.mouse_location
        if self.engine.game_map.in_bounds(x, y):
            world.bg[x, y] = colors.WHITE
            world.fg[x, y] = colors.BLACK

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | BaseGameState | None:
        key = event.sym
        direction = keys.move_direction(key)
        if direction is not None:
            modifier = 1
            if event.mod & keys.CURSOR_FAST:
                modifier *= 5
            if event.mod & keys.CURSOR_FASTER:
                modifier *= 10

            game_map = self.engine.game_map

            x, y = self.engine.mouse_location
            if not game_map.in_bounds(x, y):
                # The mouse is outside the map: start again from the player
                x, y = self.engine.player.x, self.engine.player.y

            dx, dy = direction
            # Part-21. Exercise 2: Look mode
            x = max(0, min(x + dx * modifier, game_map.width  - 1))
            y = max(0, min(y + dy * modifier, game_map.height - 1))
            self.engine.mouse_location = x, y
            self.engine.camera.follow(x, y, game_map.width, game_map.height)

            return None

        if key in keys.SELECT:
            x, y = self.engine.mouse_location
            if self.engine.game_map.in_bounds(x, y):
                return self.on_index_selected(x, y)

            return None

        if key in keys.EXIT:
            return MainGameState(self.engine)

        return super().event_keydown(event)

    def event_mousebuttondown(self, event: tcod.event.MouseButtonDown) -> Action | None:
        x, y = self.engine.camera.screen_to_map(event.integer_position)
        if self.engine.game_map.in_bounds(x, y) and event.button == 1:
            return self.on_index_selected(x, y)

        return None

    def on_index_selected(self, x: int, y: int) -> Action | None:
        raise NotImplementedError()


# Part-21. Exercise 2: Look mode
class LookState(SelectIndexState):
    """Moves the view over the map while the player stays in place."""

    def on_index_selected(self, x: int, y: int) -> Action | None:
        return None


class SingleRangedAttackState(SelectIndexState):
    """Asks the player to select a single target tile for an item."""

    def __init__(self, engine: Engine, item: Item) -> None:
        super().__init__(engine)
        self.item = item

    def on_index_selected(self, x: int, y: int) -> Action | None:
        return ItemAction(self.item, target_pos=(x, y))


class AimState(SelectIndexState):
    """Asks the player to pick the tile to shoot at."""

    def on_index_selected(self, x: int, y: int) -> Action | None:
        return FireAction(x, y)


class AreaRangedAttackState(SelectIndexState):
    """Shows an Area of Effect (AoE) radius and asks the player to confirm."""

    def __init__(self, engine: Engine, item: Item, radius: int, color: Color) -> None:
        super().__init__(engine)
        self.item   = item
        self.radius = radius
        self.color  = color

    def on_index_selected(self, x: int, y: int) -> Action | None:
        return ItemAction(self.item, target_pos=(x, y))

    def on_render_world(self, world: tcod.console.Console) -> None:
        super().on_render_world(world)

        x, y = self.engine.mouse_location
        game_map = self.engine.game_map
        if not game_map.in_bounds(x, y) or not game_map.visible[x, y]:
            return

        weights = game_map.get_aoe_weights_in_radius(x, y, self.radius)
        width  = game_map.width
        height = game_map.height
        min_x = max(0,      math.floor(x - self.radius - 1.0))
        max_x = min(width,  math.ceil( x + self.radius + 1.0) + 1)
        min_y = max(0,      math.floor(y - self.radius - 1.0))
        max_y = min(height, math.ceil( y + self.radius + 1.0) + 1)

        for grid_y in range(min_y, max_y):
            for grid_x in range(min_x, max_x):
                alpha = weights[grid_x, grid_y]
                if alpha > 0:
                    world.bg[grid_x, grid_y] = self.color.scale(alpha)

class LevelUpState(GameState):
    TITLE = "Level Up"

    def on_render(self, console: tcod.console.Console) -> None:
        super().on_render(console)

        # Dim the map background to highlight the level-up menu
        console.fg[:] = console.fg // 2
        console.bg[:] = console.bg // 2

        fighter         = self.engine.player.fighter
        hp_bonus        = f"+{config.LEVEL_STAT_HP:g} HP"
        strength_bonus  = f"+{config.LEVEL_STAT_STRENGTH:g} strength"
        defense_bonus   = f"+{config.LEVEL_STAT_DEFENSE:g} defense"
        dexterity_bonus = f"+{config.LEVEL_STAT_DEXTERITY:g} dexterity"
        options = [
            ("a", "HP",        hp_bonus,        f"from {fighter.max_hp:g}"),
            ("b", "Strength",  strength_bonus,  f"from {fighter.base_strength:g}"),
            ("c", "Defense",   defense_bonus,   f"from {fighter.base_defense:g}"),
            ("d", "Dexterity", dexterity_bonus, f"from {fighter.base_dexterity:g}"),
        ]

        width  = 52
        height = 15
        x = (console.width  - width)  // 2
        y = (console.height - height) // 2

        # Draw the level-up menu box
        _draw_panel(
            console,
            x,
            y,
            width,
            height,
            colors.LEVEL_UP_MENU_FRAME,
            colors.LEVEL_UP_MENU_BG,
        )

        title = f" {self.TITLE} "
        # Draw the title over the top frame
        console.print(
            x    = x + (width - len(title)) // 2,
            y    = y,
            text = title,
            fg   = colors.LEVEL_UP_MENU_TITLE,
            bg   = colors.LEVEL_UP_MENU_BG,
        )

        # Draw the congratulations message
        console.print(
            x         = console.width // 2,
            y         = y + 2,
            text      = "Congratulations! You level up!",
            fg        = colors.LEVEL_UP_MENU_CONGRATS,
            alignment = tcod.constants.CENTER,
        )

        # Draw the instruction for choosing an attribute
        console.print(
            x         = console.width // 2,
            y         = y + 3,
            text      = "Select an attribute to increase:",
            fg        = colors.LEVEL_UP_MENU_TEXT,
            alignment = tcod.constants.CENTER,
        )

        row_x = x + 3
        row_width = width - 6
        for index, (key, name, bonus, current) in enumerate(options):
            row_y = y + 6 + index * 2

            # Draw the background for one attribute option
            console.draw_rect(
                x      = row_x,
                y      = row_y,
                width  = row_width,
                height = 1,
                ch     = ord(" "),
                bg     = colors.LEVEL_UP_MENU_ROW_BG,
            )

            # Draw the key that selects this option
            console.print(
                row_x + 2,
                row_y,
                f"[ {key} ]",
                fg = colors.LEVEL_UP_MENU_KEY,
                bg = colors.LEVEL_UP_MENU_ACCENT,
            )

            # Draw the attribute name
            console.print(
                row_x + 8,
                row_y,
                f"{name:<12}",
                fg = colors.LEVEL_UP_MENU_TEXT,
                bg = colors.LEVEL_UP_MENU_ROW_BG,
            )

            # Draw the bonus that will be applied
            console.print(
                row_x + 22,
                row_y,
                f"{bonus:<11}",
                fg = colors.LEVEL_UP_MENU_BONUS,
                bg = colors.LEVEL_UP_MENU_ROW_BG,
            )

            # Draw the current attribute value
            console.print(
                row_x + 35,
                row_y,
                current,
                fg = colors.LEVEL_UP_MENU_DIM,
                bg = colors.LEVEL_UP_MENU_ROW_BG,
            )

    def event_keydown(self, event: tcod.event.KeyDown) -> BaseGameState | None:
        player = self.engine.player
        index  = event.sym - tcod.event.KeySym.A

        if index == 0:
            player.level.increase_max_hp()

        elif index == 1:
            player.level.increase_strength()

        elif index == 2:
            player.level.increase_defense()

        elif index == 3:
            player.level.increase_dexterity()

        else:
            MessageLog.add_message("Invalid entry.", colors.INVALID)
            return None

        if player.level.requires_level_up:
            return None

        return MainGameState(self.engine)
