# Part-20. Exercise 1: Graveyard
from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import TYPE_CHECKING, Literal, TypedDict, TypeGuard, get_type_hints

from game.data import config
from game.morgue import describe_outcome

if TYPE_CHECKING:
    from game.engine import Engine

logger = logging.getLogger(__name__)


class RunRecord(TypedDict):
    date: str
    outcome: str
    won: bool
    deepest_floor: int
    level: int
    turns: int
    kills: int
    gold: int


def make_record(engine: Engine) -> RunRecord:
    player = engine.player
    return {
        "date":          f"{datetime.now():%Y-%m-%d}",
        "outcome":       describe_outcome(engine),
        "won":           engine.won,
        "deepest_floor": len(engine.game_world.floors),
        "level":         player.level.current_level,
        "turns":         engine.run_stats.turns,
        "kills":         engine.run_stats.total_kills,
        "gold":          player.inventory.gold,
    }


def _is_record(value: object) -> TypeGuard[RunRecord]:
    if not isinstance(value, dict):
        return False

    fields = get_type_hints(RunRecord)
    return all(isinstance(value.get(name), kind) for name, kind in fields.items())


def load_runs() -> list[RunRecord]:
    try:
        text = config.GRAVEYARD_PATH.read_text(encoding="utf-8-sig", errors="replace")
    except FileNotFoundError:
        return []
    except OSError:
        logger.exception("Failed to read the graveyard.")
        return []

    # A broken file loses the old runs, but the game must still start
    try:
        data: object = json.loads(text)
    except json.JSONDecodeError:
        logger.exception("The graveyard file is broken; starting a new one.")
        return []

    if not isinstance(data, list):
        logger.error("The graveyard file holds no list of runs; starting a new one.")
        return []

    runs = [run for run in data if _is_record(run)]
    if len(runs) < len(data):
        logger.warning("Skipped %d broken runs in the graveyard file.", len(data) - len(runs))
    return runs


def save_runs(runs: list[RunRecord]) -> None:
    config.GRAVEYARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.GRAVEYARD_PATH.write_text(json.dumps(runs, indent=2), encoding="utf-8")


# Part-20. Exercise 2: Hall of fame
def _score(run: RunRecord) -> tuple[bool, int, int, int]:
    # A win beats any death; then deeper is better, then more kills, then fewer turns
    return (run["won"], run["deepest_floor"], run["kills"], -run["turns"])


# Part-20. Exercise 2: Hall of fame
def best_runs(runs: list[RunRecord], count: int) -> list[RunRecord]:
    return sorted(runs, key=_score, reverse=True)[:count]


# Part-20. Exercise 3: New records
RECORDS: list[tuple[Literal["deepest_floor", "kills", "gold"], str]] = [
    ("deepest_floor", "deepest floor"),
    ("kills",         "most kills"),
    ("gold",          "most gold"),
]


# Part-20. Exercise 3: New records
def new_records(record: RunRecord, runs: list[RunRecord]) -> list[str]:
    # With no earlier runs there is nothing to beat
    if not runs:
        return []

    return [
        label
        for key, label in RECORDS
        if record[key] > max(run[key] for run in runs)
    ]
