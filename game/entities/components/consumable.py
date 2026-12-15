from __future__ import annotations

from typing import TYPE_CHECKING

import tcod.constants
import tcod.map

from game import dice
from game.actions import (
    AreaTargetRequest,
    ItemAction,
    TargetRequest,
)
from game.animations import Animations, Explosion, Flash, Projectile
from game.data import colors, config, sprites
from game.entities.components.ai import ConfusedEnemy
from game.entities.components.base_component import ItemComponent
from game.entities.components.inventory import Inventory
from game.exceptions import Impossible
from game.message_log import MessageLog

if TYPE_CHECKING:
    import numpy as np

    from game.actions import Action
    from game.engine import Engine
    from game.entities.entity import Actor


# Part-26. Exercise 1: Light beyond the radius
def light_up(engine: Engine, x: int, y: int) -> None:
    """Mark as explored every tile that a light at (x, y) reaches."""
    game_map = engine.game_map
    lit = tcod.map.compute_fov(
        game_map.tiles["transparent"],
        (x, y),
        radius    = config.SPELL_LIGHT_RADIUS,
        algorithm = tcod.constants.FOV_SHADOW,
    )
    game_map.explored |= lit

    # Part-4. Exercise 4: Fading memory
    if engine.fading_memory:
        game_map.memory[lit] = engine.memory_duration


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
            consumer.fighter.take_damage(self.trap_damage, source=self.entity)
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

        if target is None:
            raise Impossible("No enemy in sight to strike.")

        self.consume()
        Animations.add(
            Projectile(
                start     = (consumer.x, consumer.y),
                end       = (target.x, target.y),
                color     = colors.LIGHTNING_BOLT,
                trail     = True,
                on_finish = lambda: self.flash(engine, target, consumer),
            ),
            engine.game_map,
        )

    def flash(self, engine: Engine, target: Actor, consumer: Actor) -> None:
        light_up(engine, target.x, target.y)  # Part-26. Exercise 1: Light beyond the radius
        Animations.add(
            Flash(
                x         = target.x,
                y         = target.y,
                color     = colors.LIGHTNING_FLASH,
                on_finish = lambda: self.strike(target, consumer),
            ),
            engine.game_map,
        )

    def strike(self, target: Actor, consumer: Actor) -> None:
        if not target.is_alive:
            return

        MessageLog.add_message(
            f"A lightning bolt strikes the {target.name} for {self.damage:.1f} damage!",
            colors.PLAYER_ATTACK,
        )
        target.fighter.take_damage(self.damage, source=consumer)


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

        self.consume()
        Animations.add(
            Projectile(
                start     = (consumer.x, consumer.y),
                end       = (target.x, target.y),
                color     = colors.CONFUSION_PROJECTILE,
                char      = sprites.CONFUSION,
                on_finish = lambda: self.flash(engine, target),
            ),
            engine.game_map,
        )

    def flash(self, engine: Engine, target: Actor) -> None:
        Animations.add(
            Flash(
                x         = target.x,
                y         = target.y,
                color     = colors.CONFUSION_FLASH,
                on_finish = lambda: self.confuse(target),
            ),
            engine.game_map,
        )

    def confuse(self, target: Actor) -> None:
        if not target.is_alive:
            return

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


class FireballDamageConsumable(Consumable):

    def __init__(self, damage: float, radius: int) -> None:
        self.damage = damage
        self.radius = radius

    def get_action(self, _consumer: Actor, _engine: Engine) -> AreaTargetRequest:
        return AreaTargetRequest(
            item   = self.entity,
            prompt = "Select a target location.",
            radius = self.radius,
            color  = colors.FIREBALL_AOE,
        )

    def activate(self, action: ItemAction, engine: Engine, consumer: Actor) -> None:
        if action.target_pos is None:
            raise Impossible("You need to select a target")

        target_pos = action.target_pos

        if not engine.game_map.visible[target_pos]:
            raise Impossible("You cannot target an area you cannot see.")

        x, y = target_pos
        weights = engine.game_map.get_aoe_weights_in_radius(x, y, self.radius)
        if not any(weights[actor.x, actor.y] > 0.0 for actor in engine.game_map.actors):
            raise Impossible("There are no targets in the radius.")

        self.consume()
        Animations.add(
            Projectile(
                start     = (consumer.x, consumer.y),
                end       = (x, y),
                color     = colors.FIREBALL_PROJECTILE,
                char      = sprites.FIREBALL,
                on_finish = lambda: self.explode(engine, target_pos, consumer),
            ),
            engine.game_map,
        )

    def explode(self, engine: Engine, center: tuple[int, int], consumer: Actor) -> None:
        light_up(engine, *center)  # Part-26. Exercise 1: Light beyond the radius
        weights = engine.game_map.get_aoe_weights_in_radius(*center, self.radius)
        Animations.add(
            Explosion(
                weights   = weights,
                color     = colors.FIREBALL_EXPLOSION,
                on_finish = lambda: self.burn(engine, weights, consumer),
            ),
            engine.game_map,
        )

    def burn(self, engine: Engine, weights: np.ndarray, consumer: Actor) -> None:
        for actor in list(engine.game_map.actors):
            weight = float(weights[actor.x, actor.y])
            if weight > 0.0:
                damage = self.damage * weight
                MessageLog.add_message(
                    f"The {actor.name} is engulfed in a fiery explosion,"
                    f" taking {damage:.1f} damage!",
                    colors.PLAYER_ATTACK,
                )
                actor.fighter.take_damage(damage, source=consumer)


# Part-11. Exercise 1: Scroll of mapping
class MappingConsumable(Consumable):

    def activate(self, _action: ItemAction, engine: Engine, _consumer: Actor) -> None:
        engine.game_map.revealed |= engine.game_map.mapped_tiles
        engine.game_map.explored |= engine.game_map.mapped_tiles

        MessageLog.add_message(
            "The scroll reveals the layout of this floor!",
            colors.STATUS_EFFECT_APPLIED,
        )
        self.consume()


# Part-11. Exercise 2: Drain scroll
class DrainConsumable(Consumable):

    def __init__(self, damage: float) -> None:
        self.damage = damage

    def get_action(self, _consumer: Actor, _engine: Engine) -> TargetRequest:
        return TargetRequest(
            item   = self.entity,
            prompt = "Select a target to drain.",
        )

    def activate(self, action: ItemAction, engine: Engine, consumer: Actor) -> None:
        if action.target_pos is None:
            raise Impossible("You need to select a target")

        if not engine.game_map.visible[action.target_pos]:
            raise Impossible("You cannot target an area you cannot see.")

        target = engine.game_map.get_actor_at(*action.target_pos)

        if not target or target is consumer or target.ai is None:
            raise Impossible("You must select an enemy to target.")

        amount_drained = min(self.damage, target.fighter.hp)

        MessageLog.add_message(
            f"You drain {amount_drained:.1f} HP from the {target.name}!",
            colors.PLAYER_ATTACK,
        )
        target.fighter.take_damage(amount_drained, source=consumer)

        amount_recovered = consumer.fighter.heal(amount_drained)
        MessageLog.add_message(
            f"You recover {amount_recovered:.1f} HP!",
            colors.HEALTH_RECOVERED,
        )
        self.consume()


# Part-11. Exercise 3: Teleport scroll
class TeleportConsumable(Consumable):

    def get_action(self, _consumer: Actor, _engine: Engine) -> TargetRequest:
        return TargetRequest(
            item   = self.entity,
            prompt = "Select a destination.",
        )

    def activate(self, action: ItemAction, engine: Engine, consumer: Actor) -> None:
        if action.target_pos is None:
            raise Impossible("You need to select a target")

        x, y = action.target_pos
        game_map = engine.game_map

        if not game_map.in_bounds(x, y):
            raise Impossible("You cannot teleport out of the map.")

        if (x, y) == (consumer.x, consumer.y):
            raise Impossible("You are already there.")

        if not game_map.explored[x, y]:
            raise Impossible("You cannot teleport to a place you have not explored.")

        if not game_map.tiles["walkable"][x, y]:
            raise Impossible("You cannot teleport into a wall.")

        if game_map.get_blocking_entity_at(x, y) is not None:
            raise Impossible("You cannot teleport onto another actor.")

        consumer.place(x, y, game_map)
        for item in engine.game_map.get_items_at(consumer.x, consumer.y):
            if item.consumable is not None:
                item.consumable.on_contact(engine=engine, consumer=consumer)
        MessageLog.add_message("You teleport!", colors.STATUS_EFFECT_APPLIED)
        self.consume()
