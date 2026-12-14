from __future__ import annotations

from typing import TYPE_CHECKING

from game.actions import ItemAction
from game.data import colors
from game.entities.components.base_component import ItemComponent
from game.entities.components.inventory import Inventory
from game.exceptions import Impossible
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.engine import Engine
    from game.entities.entity import Actor


class Consumable(ItemComponent):
    auto_activate: bool = False

    def on_contact(self, engine: Engine, consumer: Actor) -> None:
        if self.auto_activate:
            ItemAction(item=self.entity).perform(engine, consumer)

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

    def __init__(self, value: int) -> None:
        self.value = value

    def on_contact(self, engine: Engine, consumer: Actor) -> None:
        if consumer is engine.player:
            super().on_contact(engine, consumer)

    def activate(self, _action: ItemAction, engine: Engine, consumer: Actor) -> None:
        consumer.inventory.gold += self.value
        MessageLog.add_message(
            f"You found {self.value} gold!",
            colors.GOLD,
        )
        engine.game_map.entities.remove(self.entity)
        self.entity.owner = None
