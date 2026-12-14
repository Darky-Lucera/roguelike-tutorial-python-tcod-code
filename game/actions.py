from __future__ import annotations


class Action:
    pass


class EscapeAction(Action):
    pass


class MovementAction(Action):

    def __init__(self, dx: int, dy: int) -> None:
        self.dx = dx
        self.dy = dy


# Part-1. Exercise 3: Add a wait action
class WaitAction(Action):
    pass
