from __future__ import annotations

import tcod.event

# Part-10. Exercise 4: Item hotkey constants and key_label
_SPECIAL_KEY_NAMES = {
    tcod.event.KeySym.ESCAPE: "Esc",
}

def key_label(sym: tcod.event.KeySym) -> str:
    v    = int(sym)
    name = _SPECIAL_KEY_NAMES.get(sym) or (chr(v).upper() if 32 <= v <= 126 else sym.name)
    return f"[ {name} ]"

MOVE_KEYS = {
    # Arrow keys
    tcod.event.KeySym.UP:       ( 0, -1),
    tcod.event.KeySym.DOWN:     ( 0,  1),
    tcod.event.KeySym.LEFT:     (-1,  0),
    tcod.event.KeySym.RIGHT:    ( 1,  0),

    # Numpad
    tcod.event.KeySym.KP_1:     (-1,  1), # LEFT  - DOWN
    tcod.event.KeySym.KP_2:     ( 0,  1), #         DOWN
    tcod.event.KeySym.KP_3:     ( 1,  1), # RIGHT - DOWN
    tcod.event.KeySym.KP_4:     (-1,  0), # LEFT
    tcod.event.KeySym.KP_6:     ( 1,  0), # RIGHT
    tcod.event.KeySym.KP_7:     (-1, -1), # LEFT  - UP
    tcod.event.KeySym.KP_8:     ( 0, -1), #         UP
    tcod.event.KeySym.KP_9:     ( 1, -1), # RIGHT - UP
}

WAIT_KEYS = {
    tcod.event.KeySym.PERIOD,
    tcod.event.KeySym.KP_5,
    tcod.event.KeySym.CLEAR,
}

KEY_QUIT_GAME   = tcod.event.KeySym.ESCAPE
KEY_EXIT        = tcod.event.KeySym.ESCAPE
KEY_SELECT      = {tcod.event.KeySym.RETURN, tcod.event.KeySym.KP_ENTER}

CURSOR_FAST     = tcod.event.Modifier.LSHIFT | tcod.event.Modifier.RSHIFT  # x5
CURSOR_FASTER   = tcod.event.Modifier.LCTRL  | tcod.event.Modifier.RCTRL   # x10

# Part-8. Exercise 2: Scroll the message panel
LOG_SCROLL_UP   = tcod.event.KeySym.PAGEUP
LOG_SCROLL_DOWN = tcod.event.KeySym.PAGEDOWN

KEY_PICKUP      = tcod.event.KeySym.G
KEY_INVENTORY   = tcod.event.KeySym.I
KEY_DROP        = tcod.event.KeySym.D
KEY_NEW_GAME    = tcod.event.KeySym.N
KEY_CONTINUE    = tcod.event.KeySym.C

# Part-10. Exercise 4: Item hotkey constants and key_label
HEALTH_POTION    = tcod.event.KeySym.H
BACKPACK_SCROLL  = tcod.event.KeySym.B
CONFUSION_SCROLL = tcod.event.KeySym.C
FIREBALL_SCROLL  = tcod.event.KeySym.F
LIGHTNING_SCROLL = tcod.event.KeySym.L
MAPPING_SCROLL   = tcod.event.KeySym.M  # Part-11. Exercise 1: Scroll of mapping
DRAIN_SCROLL     = tcod.event.KeySym.R  # Part-11. Exercise 2: Drain scroll
TELEPORT_SCROLL  = tcod.event.KeySym.T  # Part-11. Exercise 3: Teleport scroll
