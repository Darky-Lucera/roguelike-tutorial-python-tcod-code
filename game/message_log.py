from __future__ import annotations

import textwrap
from typing import ClassVar

import tcod

from game.data import colors
from game.data.colors import Color


class Message:
    def __init__(self, text: str, fg: Color) -> None:
        self.plain_text = text
        self.fg = fg
        self.count = 1

    @property
    def full_text(self) -> str:
        if self.count > 1:
            return f"{self.plain_text} (x{self.count})"

        return self.plain_text


class MessageLog:
    messages: ClassVar[list[Message]] = []
    # Part-8. Exercise 2: Scroll the message panel
    scroll: ClassVar[int] = 0

    @classmethod
    def add_message(
        cls,
        text: str,
        fg: Color   = colors.WHITE,
        *,
        stack: bool = True,
    ) -> None:
        if stack and cls.messages and cls.messages[-1].plain_text == text:
            cls.messages[-1].count += 1
        else:
            cls.messages.append(Message(text, fg))

        # Part-8. Exercise 2: Scroll the message panel
        cls.scroll = 0

    @classmethod
    def clear(cls) -> None:
        cls.messages.clear()
        # Part-8. Exercise 2: Scroll the message panel
        cls.scroll = 0

    # Part-8. Exercise 2: Scroll the message panel
    @classmethod
    def scroll_up(cls, amount: int = 1) -> None:
        cls.scroll += amount

    @classmethod
    def scroll_down(cls, amount: int = 1) -> None:
        cls.scroll = max(0, cls.scroll - amount)

    @classmethod
    def render(
        cls,
        console: tcod.console.Console,
        x: int,
        y: int,
        width: int,
        height: int,
    ) -> None:
        wrapped_lines: list[tuple[str, Color]] = []
        for message in MessageLog.messages:
            for line in textwrap.wrap(message.full_text, width):
                wrapped_lines.append((line, message.fg))

        total = len(wrapped_lines)
        max_scroll = max(0, total - height)
        cls.scroll = max(0, min(cls.scroll, max_scroll))
        start = max(0, total - height - cls.scroll)
        end   = start + height

        for y_offset, (line, color) in enumerate(wrapped_lines[start:end]):
            console.print(
                x    = x,
                y    = y + y_offset,
                text = line,
                fg   = color,
            )
