from __future__ import annotations

from typing import TYPE_CHECKING

from game.data import colors, sprites
from game.entities.components.base_component import BaseComponent
from game.entities.render_order import RenderOrder

if TYPE_CHECKING:
    from game.entities.entity import Actor


class Fighter(BaseComponent):

    def __init__(self, hp: float, defense: float, attack: float) -> None:
        self.max_hp       = float(hp)
        self._hp: float   = float(hp)
        self.defense      = float(defense)
        self.attack       = float(attack)

    @property
    def hp(self) -> float:
        return self._hp

    @hp.setter
    def hp(self, value: float) -> None:
        self._hp = max(0.0, min(value, self.max_hp))
        if self._hp == 0:
            self.die()

    def die(self) -> None:
        # Differentiate the message: the player gets a second-person line, enemies the third-person one
        if self.entity.ai:
            death_message = f"The {self.entity.name} is dead!"
        else:
            death_message = "You died!"
        print(death_message)

        self.entity.char            = sprites.CORPSE
        self.entity.color           = colors.CORPSE
        self.entity.blocks_movement = False
        self.entity.ai              = None
        self.entity.render_order    = RenderOrder.CORPSE

    def melee_attack(self, target: Actor) -> None:
        damage = (self.attack * self.attack) / (self.attack + target.fighter.defense)
        attack_msg = f"{self.entity.name.capitalize()} attacks {target.name}"

        print(f"{attack_msg} for {damage:.1f} hit points.")
        target.fighter.hp -= damage
