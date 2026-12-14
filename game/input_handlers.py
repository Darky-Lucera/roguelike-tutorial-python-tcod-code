from __future__ import annotations

import tcod.event

from game.actions import Action, EscapeAction, MovementAction, WaitAction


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

            # Part-1. Exercise 1: Add diagonal movement
            case tcod.event.KeySym.KP_7 | tcod.event.KeySym.Y:
                return MovementAction(dx=-1, dy=-1)

            case tcod.event.KeySym.KP_9 | tcod.event.KeySym.U:
                return MovementAction(dx=1, dy=-1)

            case tcod.event.KeySym.KP_1 | tcod.event.KeySym.B:
                return MovementAction(dx=-1, dy=1)

            case tcod.event.KeySym.KP_3 | tcod.event.KeySym.N:
                return MovementAction(dx=1, dy=1)

            # Part-1. Exercise 3: Add a wait action
            case tcod.event.KeySym.PERIOD | tcod.event.KeySym.KP_5:
                return WaitAction()

            case tcod.event.KeySym.ESCAPE:
                return EscapeAction()

            case _:
                return None
