from __future__ import annotations

from typing import TYPE_CHECKING

from game import dice
from game.actions import (
    ItemAction,
    TargetRequest,
)
from game.data import colors
from game.entities.components.ai import ConfusedEnemy
from game.entities.components.base_component import ItemComponent
from game.entities.components.inventory import Inventory
from game.exceptions import Impossible
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.actions import Action
    from game.engine import Engine
    from game.entities.entity import Actor


class Consumable(ItemComponent):
    auto_activate: bool = False

    def on_contact(self, engine: Engine, consumer: Actor) -> None:
        if self.auto_activate:
            ItemAction(item=self.entity).perform(engine, consumer)

    def get_action(self, _consumer: Actor, _engine: Engine) -> Action | TargetRequest | None:
        """Return the action this consumable produces when used."""
        return ItemAction(item=self.entity)

    def activate(self, _action: ItemAction, _engine: Engine, _consumer: Actor) -> None:
        """Apply this consumable's effect. Must be overridden."""
        raise NotImplementedError()

    def consume(self) -> None:
        """Remove the item from the holder's inventory."""
        entity = self.entity
        inventory = entity.owner
        if isinstance(inventory, Inventory) and entity in inventory.items:
            inventory.items.remove(entity)
            entity.owner = None


class HealingConsumable(Consumable):

    def __init__(self, fraction: float) -> None:
        self.fraction = fraction

    def activate(self, _action: ItemAction, _engine: Engine, consumer: Actor) -> None:
        fighter = consumer.fighter
        amount_recovered = fighter.heal(fighter.max_hp * self.fraction)

        if amount_recovered > 0:
            MessageLog.add_message(
                f"You consume the {self.entity.name}, and recover {amount_recovered:.1f} HP!",
                colors.HEALTH_RECOVERED,
            )
            self.consume()

        else:
            raise Impossible("Your health is already full.")


class TreasureConsumable(Consumable):
    auto_activate = True

    # Part-9. Exercise 1: Chests with surprises
    def __init__(
        self,
        min_value: int,
        max_value: int,
        trap_chance: float,
        trap_damage: float,
    ) -> None:
        self.min_value   = min_value
        self.max_value   = max_value
        self.trap_chance = trap_chance
        self.trap_damage = trap_damage

    def on_contact(self, engine: Engine, consumer: Actor) -> None:
        if consumer is engine.player:
            super().on_contact(engine, consumer)

    # Part-9. Exercise 1: Chests with surprises
    def activate(self, _action: ItemAction, engine: Engine, consumer: Actor) -> None:
        engine.game_map.entities.remove(self.entity)
        self.entity.owner = None

        if dice.rng.random() < self.trap_chance:
            MessageLog.add_message(
                f"The {self.entity.name} explodes, dealing {self.trap_damage:.1f} damage!",
                colors.ENEMY_ATTACK,
            )
            consumer.fighter.take_damage(self.trap_damage)
            return

        value = dice.rng.randint(self.min_value, self.max_value)
        consumer.inventory.gold += value
        MessageLog.add_message(
            f"You found {value} gold!",
            colors.GOLD,
        )


# Part-10. Exercise 2: Backpack growing scroll
class BackpackConsumable(Consumable):

    def __init__(self, amount: int) -> None:
        self.amount = amount

    def activate(self, _action: ItemAction, _engine: Engine, consumer: Actor) -> None:
        inventory = consumer.inventory
        if inventory.capacity >= inventory.max_capacity:
            raise Impossible("Your backpack cannot grow any more.")

        actual = min(self.amount, consumer.inventory.max_capacity - consumer.inventory.capacity)
        consumer.inventory.capacity += actual

        MessageLog.add_message(
            f"Your backpack grows by {actual} slots.",
            colors.BACKPACK_SCROLL,
        )
        self.consume()


class LightningDamageConsumable(Consumable):

    def __init__(self, damage: float) -> None:
        self.damage = damage

    def activate(self, _action: ItemAction, engine: Engine, consumer: Actor) -> None:
        target = None
        closest_distance = float("inf")

        for actor in engine.game_map.actors:
            if actor is not consumer and engine.game_map.visible[actor.x, actor.y]:
                distance = consumer.distance(actor.x, actor.y)
                if distance <= closest_distance:
                    target = actor
                    closest_distance = distance

        if target:
            MessageLog.add_message(
                f"A lightning bolt strikes the {target.name} for {self.damage:.1f} damage!",
                colors.PLAYER_ATTACK,
            )
            target.fighter.take_damage(self.damage)
            self.consume()

        else:
            raise Impossible("No enemy in sight to strike.")


class ConfusionConsumable(Consumable):

    def __init__(self, number_of_turns: int) -> None:
        self.number_of_turns = number_of_turns

    def get_action(self, _consumer: Actor, _engine: Engine) -> TargetRequest:
        return TargetRequest(
            item   = self.entity,
            prompt = "Select an enemy.",
        )

    def activate(self, action: ItemAction, engine: Engine, consumer: Actor) -> None:
        if action.target_pos is None:
            raise Impossible("You need to select a target")

        if not engine.game_map.visible[action.target_pos]:
            raise Impossible("You cannot target an area you cannot see.")

        target = engine.game_map.get_actor_at(*action.target_pos)

        if not target:
            raise Impossible("You must select an enemy to target.")

        if target is consumer:
            raise Impossible("You cannot confuse yourself!")

        MessageLog.add_message(
            f"The eyes of the {target.name} look vacant, as it starts to stumble around!",
            colors.STATUS_EFFECT_APPLIED,
        )
        if isinstance(target.ai, ConfusedEnemy):
            target.ai.turns_remaining = self.number_of_turns
        else:
            target.ai = ConfusedEnemy(
                entity          = target,
                previous_ai     = target.ai,
                turns_remaining = self.number_of_turns,
            )
        self.consume()
