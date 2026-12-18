from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from game.data import config
from game.data.achievements import ACHIEVEMENTS  # Part-20. Exercise 4: Achievements
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.engine import Engine


def describe_outcome(engine: Engine) -> str:
    floor = engine.game_world.current_floor
    if engine.won:
        return f"Won on floor {floor}"

    return f"Killed by {engine.run_stats.killed_by} on floor {floor}"


def summary_rows(engine: Engine) -> list[tuple[str, str]]:
    """The short summary shown on the final screen and at the top of the morgue file."""
    player = engine.player
    return [
        ("Deepest floor", str(len(engine.game_world.floors))),
        ("Level",         str(player.level.current_level)),
        ("Turns",         str(engine.run_stats.turns)),
        ("Gold",          str(player.inventory.gold)),
    ]


def _section(title: str, lines: list[str]) -> list[str]:
    return ["", title, "-" * len(title), *lines]


def morgue_text(engine: Engine, date: datetime) -> str:
    fighter = engine.player.fighter
    stats   = engine.run_stats

    header = [
        f"{config.TITLE}: morgue file",
        "",
        f"Date:    {date:%Y-%m-%d %H:%M:%S}",
        f"Seed:    {engine.game_world.seed}",
        f"Result:  {describe_outcome(engine)}",
    ]

    rows       = summary_rows(engine)
    label_size = max(len(label) for label, _ in rows) + 1
    summary    = [f"{label + ':':<{label_size}}  {value}" for label, value in rows]

    final_stats = [
        f"HP:       {fighter.hp:.1f} / {fighter.max_hp:.1f}",
        f"Attack:   {fighter.attack:.1f}",
        f"Defense:  {fighter.defense:.1f}",
    ]

    kills = [f"{count:4}  {name}" for name, count in stats.kills.most_common()]
    if kills:
        kills.append(f"{stats.total_kills:4}  Total")

    # Part-20. Exercise 4: Achievements
    achievements = [
        f"{achievement.title}: {achievement.description}"
        for achievement in ACHIEVEMENTS
        if stats.kills[achievement.monster] >= achievement.kills
    ]

    items     = Counter(item.name for item in engine.player.inventory.items)
    inventory = [f"{count:4}  {name}" for name, count in items.items()]

    last_messages = MessageLog.messages[-config.MORGUE_LAST_MESSAGES:]
    messages      = [message.full_text for message in last_messages]

    lines = [
        *header,
        *_section("Summary", summary),
        *_section("Final stats", final_stats),
        *_section("Kills", kills or ["None"]),
        *_section("Achievements", achievements or ["None"]),  # Part-20. Exercise 4: Achievements
        *_section("Inventory", inventory or ["Empty"]),
        *_section("Last messages", messages),
    ]
    return "\n".join(lines) + "\n"


def write_morgue(engine: Engine) -> Path:
    date = datetime.now()
    path = config.MORGUE_DIR / f"morgue-{date:%Y%m%d-%H%M%S}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    # "x" fails if the file already exists, so a run never replaces an older report
    with path.open("x", encoding="utf-8") as file:
        file.write(morgue_text(engine, date))
    return path
