from __future__ import annotations

from dataclasses import dataclass

import tcod.event

_SPECIAL_KEY_NAMES = {
    tcod.event.KeySym.ESCAPE: "Esc",
    tcod.event.KeySym.SPACE:  "Space",
    tcod.event.KeySym.TAB:    "Tab",
    # Part-15. Exercise 1: Friendlier key names
    tcod.event.KeySym.PAGEUP:   "PgUp",
    tcod.event.KeySym.PAGEDOWN: "PgDn",
    tcod.event.KeySym.RETURN:   "Enter",
    tcod.event.KeySym.UP:       "Up",
    tcod.event.KeySym.DOWN:     "Down",
    tcod.event.KeySym.LEFT:     "Left",
    tcod.event.KeySym.RIGHT:    "Right",
}

def key_label(sym: tcod.event.KeySym) -> str:
    v    = int(sym)
    name = _SPECIAL_KEY_NAMES.get(sym) or (chr(v).upper() if 32 <= v <= 126 else sym.name)
    return f"[ {name} ]"


@dataclass(eq=False)
class Command:
    """An action the player triggers with one or more keys."""

    syms:        list[tcod.event.KeySym]
    description: str

    def __contains__(self, sym: tcod.event.KeySym) -> bool:
        return sym in self.syms

    @property
    def label(self) -> str:
        return " ".join(key_label(sym) for sym in self.syms)


# Movement (also moves the targeting cursor)
MOVE_UP         = Command([tcod.event.KeySym.UP,    tcod.event.KeySym.KP_8], "Move up")
MOVE_DOWN       = Command([tcod.event.KeySym.DOWN,  tcod.event.KeySym.KP_2], "Move down")
MOVE_LEFT       = Command([tcod.event.KeySym.LEFT,  tcod.event.KeySym.KP_4], "Move left")
MOVE_RIGHT      = Command([tcod.event.KeySym.RIGHT, tcod.event.KeySym.KP_6], "Move right")
MOVE_UP_LEFT    = Command([tcod.event.KeySym.KP_7], "Move up and left")
MOVE_UP_RIGHT   = Command([tcod.event.KeySym.KP_9], "Move up and right")
MOVE_DOWN_LEFT  = Command([tcod.event.KeySym.KP_1], "Move down and left")
MOVE_DOWN_RIGHT = Command([tcod.event.KeySym.KP_3], "Move down and right")

MOVES = [
    (MOVE_UP,         ( 0, -1)),
    (MOVE_DOWN,       ( 0,  1)),
    (MOVE_LEFT,       (-1,  0)),
    (MOVE_RIGHT,      ( 1,  0)),
    (MOVE_UP_LEFT,    (-1, -1)),
    (MOVE_UP_RIGHT,   ( 1, -1)),
    (MOVE_DOWN_LEFT,  (-1,  1)),
    (MOVE_DOWN_RIGHT, ( 1,  1)),
]

def move_direction(sym: tcod.event.KeySym) -> tuple[int, int] | None:
    for command, direction in MOVES:
        if sym in command:
            return direction

    return None

WAIT = Command(
    [tcod.event.KeySym.PERIOD, tcod.event.KeySym.KP_5, tcod.event.KeySym.CLEAR],
    "Wait a turn",
)

# In game
PICKUP    = Command([tcod.event.KeySym.G],      "Pick up an item")
INVENTORY = Command([tcod.event.KeySym.I],      "Use an item")
DROP      = Command([tcod.event.KeySym.D],      "Drop an item")
FIRE      = Command([tcod.event.KeySym.SPACE],  "Shoot the nearest enemy")
AIM       = Command([tcod.event.KeySym.TAB],    "Aim and shoot")
STAIRS    = Command([tcod.event.KeySym.RETURN, tcod.event.KeySym.KP_ENTER], "Take the stairs")
LOOK      = Command([tcod.event.KeySym.X],      "Look around")  # Part-21. Exercise 2: Look mode
CHARACTER = Command([tcod.event.KeySym.S],      "Show your stats")
HELP      = Command([tcod.event.KeySym.F1],     "Show this help")
MAIN_MENU = Command([tcod.event.KeySym.ESCAPE], "Save and return to the menu")

# Part-8. Exercise 2: Scroll the message panel
LOG_SCROLL_UP   = Command([tcod.event.KeySym.PAGEUP],   "Scroll the message log up")
LOG_SCROLL_DOWN = Command([tcod.event.KeySym.PAGEDOWN], "Scroll the message log down")

# Menus and targeting
NEW_GAME = Command([tcod.event.KeySym.N],      "Play a new game")
CONTINUE = Command([tcod.event.KeySym.C],      "Continue last game")
QUIT     = Command([tcod.event.KeySym.ESCAPE], "Quit")
SELECT   = Command([tcod.event.KeySym.RETURN, tcod.event.KeySym.KP_ENTER], "Confirm the target")
EXIT     = Command([tcod.event.KeySym.ESCAPE], "Close the menu or cancel targeting")

# Modifiers are not keys: they change what another key does
CURSOR_FAST   = tcod.event.Modifier.LSHIFT | tcod.event.Modifier.RSHIFT  # x5
CURSOR_FASTER = tcod.event.Modifier.LCTRL  | tcod.event.Modifier.RCTRL   # x10

# Window zoom: Ctrl and one of these keys, on every screen
ZOOM_MODIFIER = tcod.event.Modifier.LCTRL | tcod.event.Modifier.RCTRL
ZOOM_IN  = (tcod.event.KeySym.PLUS, tcod.event.KeySym.EQUALS, tcod.event.KeySym.KP_PLUS)
ZOOM_OUT = (tcod.event.KeySym.MINUS, tcod.event.KeySym.KP_MINUS)
ZOOM_RESET = (tcod.event.KeySym.N0, tcod.event.KeySym.KP_0)  # Part-22. Exercise 2: Reset the zoom

HELP_SECTIONS = {
    "Movement": [
        MOVE_UP, MOVE_DOWN, MOVE_LEFT, MOVE_RIGHT,
        MOVE_UP_LEFT, MOVE_UP_RIGHT, MOVE_DOWN_LEFT, MOVE_DOWN_RIGHT,
        WAIT,
    ],
    "Actions":     [PICKUP, INVENTORY, DROP, FIRE, AIM, STAIRS, LOOK, CHARACTER, HELP, MAIN_MENU],  # Part-21. Exercise 2: Look mode
    "Message log": [LOG_SCROLL_UP, LOG_SCROLL_DOWN],
}

TARGETING_HELP = [SELECT, EXIT]

TARGETING_MODIFIERS = [
    ("[ Shift ] + move", "Move the cursor 5 tiles"),
    ("[ Ctrl ] + move",  "Move the cursor 10 tiles"),
]

WINDOW_HELP = [
    ("[ Ctrl ] + [ + ]", "Zoom in"),
    ("[ Ctrl ] + [ - ]", "Zoom out"),
    ("[ Ctrl ] + [ 0 ]", "Reset the zoom"),  # Part-22. Exercise 2: Reset the zoom
]

# Part-10. Exercise 4: Item hotkey constants and key_label
HEALTH_POTION    = tcod.event.KeySym.H
BACKPACK_SCROLL  = tcod.event.KeySym.B
CONFUSION_SCROLL = tcod.event.KeySym.C
FIREBALL_SCROLL  = tcod.event.KeySym.F
LIGHTNING_SCROLL = tcod.event.KeySym.L
MAPPING_SCROLL   = tcod.event.KeySym.M  # Part-11. Exercise 1: Scroll of mapping
DRAIN_SCROLL     = tcod.event.KeySym.R  # Part-11. Exercise 2: Drain scroll
TELEPORT_SCROLL  = tcod.event.KeySym.T  # Part-11. Exercise 3: Teleport scroll

# Part-10. Exercise 4: Item hotkey constants and key_label
# Equipment keys are numbers: weapons 1-5, armor 6-0.
DAGGER        = tcod.event.KeySym.N1
SWORD         = tcod.event.KeySym.N2
BOW           = tcod.event.KeySym.N3
LEATHER_ARMOR = tcod.event.KeySym.N6
CHAIN_MAIL    = tcod.event.KeySym.N7
