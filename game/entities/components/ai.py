from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import tcod

from game import dice
from game.actions import BumpAction, FireAction, MovementAction
from game.data import colors
from game.entities.components.base_component import ActorComponent
from game.exceptions import Impossible
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.engine import Engine
    from game.entities.entity import Actor


class BaseAI(ActorComponent):

    def perform(self, engine: Engine, entity: Actor) -> None:
        raise NotImplementedError()

    def get_path_to(
        self,
        engine: Engine,
        entity: Actor,
        dest_x: int,
        dest_y: int,
    ) -> list[tuple[int, int]]:
        """Compute an A* path from entity to (dest_x, dest_y)."""
        cost = np.array(engine.game_map.tiles["walkable"], dtype=np.int8)

        # Increase cost of tiles occupied by other entities so the pathfinder
        # routes around them rather than through them
        for other in engine.game_map.entities:
            if other is not entity and other.blocks_movement and cost[other.x, other.y]:
                cost[other.x, other.y] += 10

        graph = tcod.path.SimpleGraph(cost=cost, cardinal=2, diagonal=3)
        pathfinder = tcod.path.Pathfinder(graph)
        pathfinder.add_root((entity.x, entity.y))

        # [1:] drops the starting position (current tile)
        path: list[list[int]] = pathfinder.path_to((dest_x, dest_y))[1:].tolist()

        # pylint: disable=unnecessary-comprehension
        return [(x, y) for x, y in path]


class HostileEnemy(BaseAI):
    """Chases the player when visible; otherwise goes to where it last saw the player."""

    # Part-6. Exercise 1: Monsters that remember
    def __init__(self) -> None:
        super().__init__()
        self.target_position: tuple[int, int] | None = None
        self.home: tuple[int, int] | None = None   # Part-18. Exercise 4: A guardian that holds its post

    def perform(self, engine: Engine, entity: Actor) -> None:
        # Part-6. Exercise 1: Monsters that remember
        target = engine.player

        if engine.game_map.visible[entity.x, entity.y]:
            # In sight: remember where the player is, then engage
            self.target_position = (target.x, target.y)

            # Part-7. Exercise 3: Flee behavior
            if entity.fighter.should_flee():
                entity.ai = CowardEnemy(previous_ai=self)
                entity.ai.entity = entity
                MessageLog.add_message(f"The {entity.name} flees!", colors.ENEMY_FLEE)
                entity.ai.perform(engine, entity)
                return

            dx = target.x - entity.x
            dy = target.y - entity.y
            distance = max(abs(dx), abs(dy))
            if distance <= 1:
                BumpAction(dx, dy).perform(engine, entity)
                return

        # Reached the last seen tile without finding the player: the trail goes cold
        elif (entity.x, entity.y) == self.target_position:
            self.target_position = None

        # Part-18. Exercise 4: A guardian that holds its post
        destination = self.target_position or self.home
        if destination is None:
            return

        path = self.get_path_to(engine, entity, *destination)
        if path:
            dest_x, dest_y = path[0]
            MovementAction(
                dx = dest_x - entity.x,
                dy = dest_y - entity.y,
            ).perform(engine, entity)


class ArcherEnemy(BaseAI):
    """Never moves. Shoots at the player whenever it can see them."""

    def perform(self, engine: Engine, entity: Actor) -> None:
        if not engine.game_map.visible[entity.x, entity.y]:
            return

        # Part-27. Exercise 1: Archers keep their distance
        if self.step_away(engine, entity):
            return

        try:
            FireAction(engine.player.x, engine.player.y).perform(engine, entity)

        except Impossible:
            pass  # No clear shot this turn: the archer waits

    # Part-27. Exercise 1: Archers keep their distance
    def step_away(self, engine: Engine, entity: Actor) -> bool:
        player   = engine.player
        game_map = engine.game_map
        if max(abs(player.x - entity.x), abs(player.y - entity.y)) > 1:
            return False

        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                x = entity.x + dx
                y = entity.y + dy
                if max(abs(player.x - x), abs(player.y - y)) < 2:
                    continue

                if not game_map.is_walkable(x, y) or game_map.get_blocking_entity_at(x, y):
                    continue

                MovementAction(dx, dy).perform(engine, entity)
                return True

        return False


# Part-7. Exercise 3: Flee behavior
class CowardEnemy(BaseAI):

    # Part-18. Exercise 3: The regenerating troll
    def __init__(self, previous_ai: BaseAI) -> None:
        super().__init__()
        self.previous_ai = previous_ai

    def perform(self, engine: Engine, entity: Actor) -> None:
        # Part-18. Exercise 3: The regenerating troll
        fighter  = entity.fighter
        adjacent = max(
                    abs(entity.x - engine.player.x),
                    abs(entity.y - engine.player.y)
                   ) <= 1

        if fighter.hp >= fighter.max_hp or (adjacent and not fighter.should_flee()):
            entity.ai = self.previous_ai
            entity.ai.perform(engine, entity)
            return

        # Otherwise, keep fleeing
        if not engine.game_map.visible[entity.x, entity.y]:
            return  # Out of player FOV; cannot act.

        target = engine.player
        current_distance = max(abs(target.x - entity.x), abs(target.y - entity.y))
        best_move: tuple[int, int] | None = None
        best_distance = current_distance

        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue

                dest_x = entity.x + dx
                dest_y = entity.y + dy

                if not engine.game_map.in_bounds(dest_x, dest_y):
                    continue

                if not engine.game_map.tiles["walkable"][dest_x, dest_y]:
                    continue

                if engine.game_map.get_blocking_entity_at(dest_x, dest_y):
                    continue

                distance = max(abs(target.x - dest_x), abs(target.y - dest_y))
                if distance > best_distance:
                    best_move = (dx, dy)
                    best_distance = distance

        if best_move:
            MovementAction(*best_move).perform(engine, entity)


class ConfusedEnemy(BaseAI):

    def __init__(
        self,
        entity: Actor,
        previous_ai: BaseAI | None,
        turns_remaining: int,
    ) -> None:
        super().__init__()
        self.entity = entity
        self.previous_ai = previous_ai
        self.turns_remaining = turns_remaining

    def perform(self, engine: Engine, entity: Actor) -> None:
        if self.turns_remaining <= 0:
            MessageLog.add_message(
                f"The {entity.name} is no longer confused."
            )
            entity.ai = self.previous_ai

        else:
            direction_x, direction_y = dice.rng.choice(
                [
                    (-1, -1), (0, -1), (1, -1),
                    (-1,  0),          (1,  0),
                    (-1,  1), (0,  1), (1,  1),
                ]
            )
            self.turns_remaining -= 1
            BumpAction(direction_x, direction_y).perform(engine, entity)
