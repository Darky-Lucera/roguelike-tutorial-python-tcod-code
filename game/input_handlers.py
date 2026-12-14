from __future__ import annotations

import tcod.event

from game.actions import Action, EscapeAction, MovementAction


class EventHandler:

    def dispatch(self, event: tcod.event.Event) -> Action | None:
        match event:
            case tcod.event.Quit():
                return self.event_quit(event)

            case tcod.event.KeyDown():
                return self.event_keydown(event)

            case _:
                return None

    def event_quit(self, _event: tcod.event.Quit) -> Action | None:
        return EscapeAction()

    def event_keydown(self, event: tcod.event.KeyDown) -> Action | None:
        key = event.sym

        match key:
            case tcod.event.KeySym.UP | tcod.event.KeySym.KP_8 | tcod.event.KeySym.K:
                return MovementAction(dx=0, dy=-1)

            case tcod.event.KeySym.DOWN | tcod.event.KeySym.KP_2 | tcod.event.KeySym.J:
                return MovementAction(dx=0, dy=1)

            case tcod.event.KeySym.LEFT | tcod.event.KeySym.KP_4 | tcod.event.KeySym.H:
                return MovementAction(dx=-1, dy=0)

            case tcod.event.KeySym.RIGHT | tcod.event.KeySym.KP_6 | tcod.event.KeySym.L:
                return MovementAction(dx=1, dy=0)

            case tcod.event.KeySym.ESCAPE:
                return EscapeAction()

            case _:
                return None
