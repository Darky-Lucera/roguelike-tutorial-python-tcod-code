from __future__ import annotations

from game.entities.components.base_component import ItemComponent
from game.entities.equipment_type import EquipmentType


class Equippable(ItemComponent):

    def __init__(
        self,
        equipment_type: EquipmentType,
        attack_bonus: float    = 0.0,
        defense_bonus: float   = 0.0,
        dexterity_bonus: float = 0.0,
        ranged: bool           = False,
    ) -> None:
        self.equipment_type  = equipment_type
        self.attack_bonus    = attack_bonus
        self.defense_bonus   = defense_bonus
        self.dexterity_bonus = dexterity_bonus
        self.ranged          = ranged
