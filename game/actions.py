from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from game.animations import Animations, Flash
from game.data import colors, config
from game.data.keys import key_label
from game.entities.entity import Actor, Item, StairsDirection
from game.exceptions import Impossible
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.data.colors import Color
    from game.engine import Engine
    from game.entities.entity import Entity


class Action(ABC):

    @abstractmethod
    def perform(self, engine: Engine, entity: Entity) -> None:
        ...


class EscapeAction(Action):

    def perform(self, engine: Engine, entity: Entity) -> None:
        raise SystemExit()


# Part-1. Exercise 3: Add a wait action
class WaitAction(Action):

    def perform(self, engine: Engine, entity: Entity) -> None:
        pass  # Do nothing; time still passes


class ActionWithDirection(Action, ABC):
    """Base for actions that have a dx/dy direction."""

    def __init__(self, dx: int, dy: int) -> None:
        self.dx = dx
        self.dy = dy


class MovementAction(ActionWithDirection):

    def perform(self, engine: Engine, entity: Entity) -> None:
        dest_x = entity.x + self.dx
        dest_y = entity.y + self.dy

        if not engine.game_map.in_bounds(dest_x, dest_y):
            return  # Destination is outside the map

        if not engine.game_map.tiles["walkable"][dest_x, dest_y]:
            return  # Destination is blocked by a tile

        if engine.game_map.get_blocking_entity_at(dest_x, dest_y):
            return  # Blocked by an entity; cannot move here

        entity.move(self.dx, self.dy)

        if isinstance(entity, Actor):
            for item in engine.game_map.get_items_at(entity.x, entity.y):
                if item.consumable is not None:
                    item.consumable.on_contact(engine=engine, consumer=entity)


class MeleeAction(ActionWithDirection):

    def perform(self, engine: Engine, entity: Entity) -> None:
        dest_x = entity.x + self.dx
        dest_y = entity.y + self.dy
        target = engine.game_map.get_blocking_entity_at(dest_x, dest_y)

        if not target:
            return

        # Part-7. Exercise 1: Feedback for non-combat blockers
        if not isinstance(target, Actor):
            if entity is engine.player:
                MessageLog.add_message(f"The {target.name} blocks your way.", colors.BLOCKED)
            return

        # Both attacker and defender must be Actors to fight
        if not isinstance(entity, Actor):
            return

        entity.fighter.melee_attack(target)

        if entity is engine.player:
            color = colors.PLAYER_ATTACK_FLASH
        else:
            color = colors.ENEMY_ATTACK_FLASH

        Animations.add(
            Flash(
                x     = target.x,
                y     = target.y,
                color = color,
            ),
            engine.game_map,
        )


class BumpAction(ActionWithDirection):
    """Move if the tile is free; attack if an entity is blocking it."""

    def perform(self, engine: Engine, entity: Entity) -> None:
        dest_x = entity.x + self.dx
        dest_y = entity.y + self.dy

        if engine.game_map.get_blocking_entity_at(dest_x, dest_y):
            MeleeAction(self.dx, self.dy).perform(engine, entity)

        else:
            MovementAction(self.dx, self.dy).perform(engine, entity)


class ItemAction(Action):

    def __init__(self, item: Item, target_pos: tuple[int, int] | None = None) -> None:
        super().__init__()
        self.item = item
        self.target_pos = target_pos

    def perform(self, engine: Engine, entity: Entity) -> None:
        assert isinstance(entity, Actor)
        assert self.item.consumable is not None
        self.item.consumable.activate(self, engine, entity)


class PickupAction(Action):

    def perform(self, engine: Engine, entity: Entity) -> None:
        assert isinstance(entity, Actor)
        inventory = entity.inventory

        for item in engine.game_map.items:
            if entity.x == item.x and entity.y == item.y:
                if not inventory.add_item(item, game_map=engine.game_map):
                    raise Impossible("Your inventory is full.")

                MessageLog.add_message(f"You picked up the {item.name}!")

                # Part-10. Exercise 3: Persistent item keys
                if item.key is not None:
                    # Part-10. Exercise 4: Item hotkey constants and key_label
                    MessageLog.add_message(f"Press {key_label(item.key)} to use it.")

                if item.on_pickup is not None:
                    item.on_pickup(engine)
                return

        raise Impossible("There is nothing here to pick up.")


class DropItem(ItemAction):

    def perform(self, engine: Engine, entity: Entity) -> None:
        assert isinstance(entity, Actor)
        if entity.equipment.item_is_equipped(self.item):
            entity.equipment.toggle_equip(self.item)

        if not entity.inventory.drop_item(self.item, engine.game_map):
            raise Impossible("You don't have that.")

        MessageLog.add_message(f"You dropped the {self.item.name}.")


class EquipAction(ItemAction):

    def perform(self, engine: Engine, entity: Entity) -> None:
        assert isinstance(entity, Actor)
        entity.equipment.toggle_equip(self.item)


class TargetRequest:
    """Asks the player to pick a target before an item can be used."""

    def __init__(self, item: Item, prompt: str) -> None:
        self.item   = item
        self.prompt = prompt


class AreaTargetRequest(TargetRequest):
    """Asks the player to pick the center of an area before an item can be used."""

    def __init__(self, item: Item, prompt: str, radius: int, color: Color) -> None:
        super().__init__(item, prompt)
        self.radius = radius
        self.color  = color


class TakeStairsAction(Action):

    def perform(self, engine: Engine, entity: Entity) -> None:
        assert isinstance(entity, Actor)
        stairs = engine.game_map.get_stairs_at_location(entity.x, entity.y)
        if stairs is None:
            raise Impossible("There are no stairs here.")

        if stairs.direction == StairsDirection.DOWN:
            # Part-17. Exercise 2: XP from exploration
            if not engine.game_map.descent_xp_awarded:
                xp_reward = config.DESCENT_XP_PER_FLOOR * engine.game_world.current_floor
                entity.level.add_xp(xp_reward)
                engine.game_map.descent_xp_awarded = True
                MessageLog.add_message(
                    f"You descend deeper into the dungeon. You gain {xp_reward} XP.",
                    colors.DESCEND,
                )

            engine.game_world.descend_floor()
            MessageLog.add_message("You descend the staircase.", colors.DESCEND)

            # Part-19. Exercise 1: Final floor warning
            if engine.game_world.current_floor == config.FINAL_FLOOR:
                MessageLog.add_message(
                    "A smell of grilled meat fills the air. Grakh is waiting.",
                    colors.FINAL_FLOOR_WARNING,
                )
            return

        if stairs.direction == StairsDirection.UP and engine.game_world.current_floor > 1:
            engine.game_world.ascend_floor()
            MessageLog.add_message("You ascend the staircase.", colors.ASCEND)
            return

        raise Impossible("There are no stairs here.")
