from __future__ import annotations

from typing import TYPE_CHECKING

from game import dice
from game.data import colors, config, sprites
from game.entities.components.base_component import ActorComponent
from game.entities.entity import Actor
from game.entities.render_order import RenderOrder
from game.map.game_map import GameMap
from game.message_log import MessageLog

if TYPE_CHECKING:
    from game.data.achievements import Achievement  # Part-20. Exercise 4: Achievements
    from game.entities.entity import Entity


class Fighter(ActorComponent):

    def __init__(
        self,
        hp: float,
        defense: float,
        strength: float,
        dexterity: float           = 0.0,
        # Part-7. Exercise 2: Combat effect: critical hits
        critical_chance: float     = config.DEFAULT_CRITICAL_CHANCE,
        critical_multiplier: float = config.DEFAULT_CRITICAL_MULTIPLIER,
        # Part-7. Exercise 3: Flee behavior
        flee_threshold: float      = 0.0,
        # Part-18. Exercise 2: New monster: Ghoul
        lifesteal: float           = 0.0,
        # Part-18. Exercise 3: The regenerating troll
        regeneration: float        = 0.0,
    ) -> None:
        self.max_hp              = float(hp)
        self._hp: float          = float(hp)
        self.base_defense        = float(defense)
        self.base_strength       = float(strength)
        self.base_dexterity      = float(dexterity)
        self.critical_chance     = float(critical_chance)
        self.critical_multiplier = float(critical_multiplier)
        self.flee_threshold      = float(flee_threshold)
        self.lifesteal           = float(lifesteal)     # Part-18. Exercise 2: New monster: Ghoul
        self.regeneration        = float(regeneration)  # Part-18. Exercise 3: The regenerating troll

    @property
    def hp(self) -> float:
        return self._hp

    @property
    def defense(self) -> float:
        return self.base_defense + self.entity.equipment.defense_bonus

    @property
    def attack(self) -> float:
        return self.base_strength + self.entity.equipment.attack_bonus

    @property
    def dexterity(self) -> float:
        return self.base_dexterity + self.entity.equipment.dexterity_bonus

    def die(self, source: Entity | None) -> None:
        leveled_up = False
        if self.entity.ai is None:
            death_message = "You died!"
            death_message_color = colors.PLAYER_DEATH
        else:
            death_message = f"The {self.entity.name} is dead!"
            death_message_color = colors.ENEMY_DEATH
            if isinstance(source, Actor) and source.ai is None and source.is_alive:
                leveled_up = source.level.add_xp(self.entity.level.xp_given)

        MessageLog.add_message(death_message, death_message_color)
        if leveled_up:
            MessageLog.add_message("You feel your experience grow!", colors.LEVEL_UP)

        self.entity.char            = sprites.CORPSE
        self.entity.color           = colors.CORPSE
        self.entity.blocks_movement = False
        self.entity.ai              = None
        self.entity.render_order    = RenderOrder.CORPSE

        self.drop_loot()

    def drop_loot(self) -> None:
        game_map = self.entity.owner
        assert isinstance(game_map, GameMap)

        for item in self.entity.drops:
            free_tiles = game_map.free_tiles_around(self.entity.x, self.entity.y)
            x, y = dice.rng.choice(free_tiles) if free_tiles else (self.entity.x, self.entity.y)
            item.spawn(game_map, x, y)
            MessageLog.add_message(f"The {item.name} falls to the ground.", colors.LOOT)

    # only heal and take_damage can write to self._hp
    def heal(self, amount: float) -> float:
        if self.hp == self.max_hp:
            return 0.0

        new_hp_value = self.hp + amount
        new_hp_value = min(new_hp_value, self.max_hp)

        recovered    = new_hp_value - self.hp
        self._hp     = new_hp_value

        return recovered

    # only heal and take_damage can write to self._hp
    def take_damage(self, amount: float, source: Entity) -> None:
        self._hp = max(0.0, min(self.hp - amount, self.max_hp))

        if self.hp == 0:
            # die() changes the glyph and color that record_kill() saves, so record the kill first
            unlocked: list[Achievement] = []  # Part-20. Exercise 4: Achievements
            if (
                isinstance(source, Actor)
                and source is not self.entity
                and source.run_stats is not None
            ):
                unlocked = source.run_stats.record_kill(self.entity)
            if self.entity.run_stats is not None:
                if source is self.entity:
                    self.entity.run_stats.killed_by = "your own hand"
                else:
                    self.entity.run_stats.killed_by = f"the {source.name}"
            self.die(source)

            # Part-20. Exercise 4: Achievements
            for achievement in unlocked:
                MessageLog.add_message(
                    f"Achievement unlocked: {achievement.title}!",
                    colors.ACHIEVEMENT,
                )

    # Part-18. Exercise 3: The regenerating troll
    def regenerate(self) -> None:
        self.heal(self.regeneration)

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
        target_hp = target.fighter.hp  # Part-18. Exercise 2: New monster: Ghoul
        target.fighter.take_damage(damage, source=self.entity)

        # Part-18. Exercise 2: New monster: Ghoul
        if self.lifesteal > 0:
            drained_life = min(damage, target_hp) * self.lifesteal
            self.heal(drained_life)

    def ranged_attack(self, target: Actor) -> None:
        damage = (self.dexterity * self.dexterity) / (self.dexterity + target.fighter.defense)

        is_player    = self.entity.ai is None and self.entity.is_alive
        attack_color = colors.PLAYER_ATTACK if is_player else colors.ENEMY_ATTACK
        MessageLog.add_message(
            f"{self.entity.name.capitalize()} shoots {target.name} for {damage:.1f} hit points.",
            attack_color,
        )
        target.fighter.take_damage(damage, source=self.entity)
