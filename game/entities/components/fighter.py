from __future__ import annotations

from typing import TYPE_CHECKING

from game import dice
from game.data import colors, config, sprites
from game.entities.components.base_component import ActorComponent
from game.entities.render_order import RenderOrder
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.entities.entity import Actor


class Fighter(ActorComponent):

    def __init__(
        self,
        hp: float,
        defense: float,
        attack: float,
        # Part-7. Exercise 2: Combat effect: critical hits
        critical_chance: float     = config.DEFAULT_CRITICAL_CHANCE,
        critical_multiplier: float = config.DEFAULT_CRITICAL_MULTIPLIER,
        # Part-7. Exercise 3: Flee behavior
        flee_threshold: float      = 0.0,
    ) -> None:
        self.max_hp              = float(hp)
        self._hp: float          = float(hp)
        self.defense             = float(defense)
        self.attack              = float(attack)
        self.critical_chance     = float(critical_chance)
        self.critical_multiplier = float(critical_multiplier)
        self.flee_threshold      = float(flee_threshold)

    @property
    def hp(self) -> float:
        return self._hp

    @hp.setter
    def hp(self, value: float) -> None:
        self._hp = max(0.0, min(value, self.max_hp))
        if self._hp == 0:
            self.die()

    def die(self) -> None:
        if self.entity.ai is None:
            death_message = "You died!"
            death_message_color = colors.PLAYER_DEATH

        else:
            death_message = f"The {self.entity.name} is dead!"
            death_message_color = colors.ENEMY_DEATH

        MessageLog.add_message(death_message, death_message_color)

        self.entity.char            = sprites.CORPSE
        self.entity.color           = colors.CORPSE
        self.entity.blocks_movement = False
        self.entity.ai              = None
        self.entity.render_order    = RenderOrder.CORPSE

    def heal(self, amount: float) -> float:
        if self.hp == self.max_hp:
            return 0.0

        new_hp_value = self._hp + amount
        new_hp_value = min(new_hp_value, self.max_hp)

        recovered = new_hp_value - self._hp
        self.hp = new_hp_value

        return recovered

    def take_damage(self, amount: float) -> None:
        self.hp -= amount

    # Part-7. Exercise 3: Flee behavior
    def should_flee(self) -> bool:
        return self.flee_threshold > 0.0 and self.hp / self.max_hp < self.flee_threshold

    def melee_attack(self, target: Actor) -> None:
        base_damage = (self.attack * self.attack) / (self.attack + target.fighter.defense)

        # Part-7. Exercise 2: Combat effect: critical hits
        if dice.rng.random() < self.critical_chance:
            damage = base_damage * self.critical_multiplier
            critical_hit = True
        else:
            damage = base_damage
            critical_hit = False

        attack_msg = f"{self.entity.name.capitalize()} attacks {target.name}"
        attack_color = colors.PLAYER_ATTACK if self.entity.ai is None else colors.ENEMY_ATTACK

        if critical_hit:
            MessageLog.add_message("Critical hit!", attack_color)

        MessageLog.add_message(f"{attack_msg} for {damage:.1f} hit points.", attack_color)
        target.fighter.take_damage(damage)
