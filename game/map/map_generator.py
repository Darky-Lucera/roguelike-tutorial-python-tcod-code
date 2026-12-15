from __future__ import annotations

import random
from collections.abc import Iterator

import tcod

from game.data import config
from game.entities import factories
from game.entities.components.ai import (
    HostileEnemy,  # Part-18. Exercise 4: A guardian that holds its post
)
from game.entities.entity import (
    Actor,  # Part-18. Exercise 4: A guardian that holds its post
    Entity,
    Item,
)
from game.map import tile_types
from game.map.game_map import GameMap


class RectangularRoom:

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.x1 = x
        self.y1 = y
        self.x2 = x + width
        self.y2 = y + height

    @property
    def center(self) -> tuple[int, int]:
        return (
            (self.x1 + self.x2) // 2,
            (self.y1 + self.y2) // 2,
        )

    # Part-11. Exercise 1: Scroll of mapping
    @property
    def outer(self) -> tuple[slice, slice]:
        """The room's bounding box including surrounding walls as numpy slices."""
        return slice(self.x1, self.x2 + 1), slice(self.y1, self.y2 + 1)

    @property
    def inner(self) -> tuple[slice, slice]:
        """The interior of the room as numpy slices."""
        return (
            slice(self.x1 + 1, self.x2),
            slice(self.y1 + 1, self.y2),
        )

    def intersects(self, other: RectangularRoom) -> bool:
        """True if this room overlaps another. Sharing just the outer wall does not count."""
        return (
            self.x1 < other.x2
            and self.x2 > other.x1
            and self.y1 < other.y2
            and self.y2 > other.y1
        )

    # Part-3. Exercise 2: Connect to the nearest room
    def squared_center_distance(self, other_room: RectangularRoom) -> int:
        dx = self.center[0] - other_room.center[0]
        dy = self.center[1] - other_room.center[1]
        return dx * dx + dy * dy

    # Part-3. Exercise 2: Connect to the nearest room
    def squared_distance(self, other_room: RectangularRoom) -> int:
        dx = max(
            other_room.x1 - self.x2,
            self.x1 - other_room.x2,
            0,
        )
        dy = max(
            other_room.y1 - self.y2,
            self.y1 - other_room.y2,
            0,
        )
        return dx * dx + dy * dy

    def roughly_center(self, rng: random.Random) -> tuple[int, int]:
        # Part-3. Exercise 3: Connect rooms using rough centers
        return (
            rng.randint(self.x1 + 2, self.x2 - 2),
            rng.randint(self.y1 + 2, self.y2 - 2),
        )


def tunnel_between(
    rng: random.Random,
    start: tuple[int, int],
    end: tuple[int, int],
) -> Iterator[tuple[int, int]]:
    """Yield the (x, y) coordinates of an L-shaped tunnel."""
    x1, y1 = start
    x2, y2 = end

    if rng.random() < 0.5:
        corner_x, corner_y = x2, y1  # Horizontal first, then vertical
    else:
        corner_x, corner_y = x1, y2  # Vertical first, then horizontal

    for x, y in tcod.los.bresenham((x1, y1), (corner_x, corner_y)).tolist():
        yield x, y

    for x, y in tcod.los.bresenham((corner_x, corner_y), (x2, y2)).tolist():
        yield x, y


def get_value_for_floor(
    values_by_floor: list[tuple[int, int]],
    floor: int,
) -> int:
    """Return the value of the last entry at or below the given floor."""
    current_value = 0
    for floor_minimum, value in values_by_floor:
        if floor_minimum > floor:
            break

        current_value = value

    return current_value


def get_entities_at_random[T](
    rng: random.Random,
    weighted_chances_by_floor: dict[T, list[tuple[int, int]]],
    number_of_entities: int,
    floor: int,
) -> list[T]:
    """Pick random entities using the weights for the given floor."""
    entity_weighted_chances: dict[T, int] = {}
    for entity, values in weighted_chances_by_floor.items():
        weight = get_value_for_floor(values, floor)
        if weight > 0:
            entity_weighted_chances[entity] = weight

    if not entity_weighted_chances:
        return []

    entities = list(entity_weighted_chances.keys())
    weights  = list(entity_weighted_chances.values())

    return rng.choices(entities, weights=weights, k=number_of_entities)


def place_entities(
    rng: random.Random,
    room: RectangularRoom,
    dungeon: GameMap,
    current_floor: int,
) -> None:
    number_of_monsters = rng.randint(
        get_value_for_floor(config.MIN_MONSTERS_BY_FLOOR, current_floor),
        get_value_for_floor(config.MAX_MONSTERS_BY_FLOOR, current_floor),
    )
    number_of_items = rng.randint(
        get_value_for_floor(config.MIN_ITEMS_BY_FLOOR, current_floor),
        get_value_for_floor(config.MAX_ITEMS_BY_FLOOR, current_floor),
    )

    monsters = get_entities_at_random(
        rng,
        factories.monster_chances,
        number_of_monsters,
        current_floor,
    )
    items = get_entities_at_random(
        rng,
        factories.item_chances,
        number_of_items,
        current_floor,
    )

    for entity in monsters + items:
        x = rng.randint(room.x1 + 1, room.x2 - 1)
        y = rng.randint(room.y1 + 1, room.y2 - 1)

        if not any(e.x == x and e.y == y for e in dungeon.entities):
            entity.spawn(dungeon, x, y)


def open_diagonal_gaps(dungeon: GameMap) -> None:
    """Dig one wall wherever two floor tiles touch only at a corner."""
    walkable = dungeon.tiles["walkable"]

    for x in range(dungeon.width - 1):
        for y in range(dungeon.height - 1):
            top_left     = walkable[x, y]
            top_right    = walkable[x + 1, y]
            bottom_left  = walkable[x, y + 1]
            bottom_right = walkable[x + 1, y + 1]

            # Dig only in the right column: the loop will not check the left one again
            if top_left and bottom_right and not top_right and not bottom_left:
                dungeon.tiles[x + 1, y] = tile_types.floor
                dungeon.mapped_tiles[x:x+3, y-1:y+2] = True  # Part-11. Exercise 1: Scroll of mapping
            elif top_right and bottom_left and not top_left and not bottom_right:
                dungeon.tiles[x + 1, y + 1] = tile_types.floor
                dungeon.mapped_tiles[x:x+3, y:y+3] = True  # Part-11. Exercise 1: Scroll of mapping


def place_stairs_guardian(
    rng: random.Random,
    dungeon: GameMap,
    current_floor: int,
    free: list[tuple[int, int]],
    stair_pos: tuple[int, int],
) -> None:
    # Part-18. Exercise 1: Stairs guardian
    if stair_pos in free:
        free.remove(stair_pos)

    monsters_available = [
        monster
        for monster, table in factories.monster_chances.items()
        if get_value_for_floor(table, current_floor) > 0
    ]
    if not monsters_available:
        return  # the spawn tables allow no monster on this floor

    near_stairs = [
        (x, y)
        for x, y in free
        if max(abs(x - stair_pos[0]), abs(y - stair_pos[1])) <= 2
    ]
    if near_stairs:
        guardian_pos = rng.choice(near_stairs)
    elif free:
        guardian_pos = min(
            free,
            key=lambda tile: max(abs(tile[0] - stair_pos[0]), abs(tile[1] - stair_pos[1])),
        )
    else:
        return  # the room is full: there is no tile to stand on

    guardian = max(monsters_available, key=lambda monster: monster.level.xp_given)

    # Part-18. Exercise 4: A guardian that holds its post
    # guardian is a shared template from factories.py: changing it would affect
    # every monster of this type spawned later, so set home on the clone instead
    guardian_clone = guardian.spawn(dungeon, *guardian_pos)
    # confirm spawn() gave us an Actor, so the type checker accepts .ai below
    assert isinstance(guardian_clone, Actor)
    if isinstance(guardian_clone.ai, HostileEnemy):
        guardian_clone.ai.home = guardian_pos


def generate_final_floor(
    map_width: int,
    map_height: int,
    player: Entity,
) -> GameMap:
    """Generate the boss floor: one room with the up stairs and the boss."""
    dungeon = GameMap(map_width, map_height)

    room = RectangularRoom(
        x      = (map_width  - config.BOSS_ROOM_WIDTH)  // 2,
        y      = (map_height - config.BOSS_ROOM_HEIGHT) // 2,
        width  = config.BOSS_ROOM_WIDTH,
        height = config.BOSS_ROOM_HEIGHT,
    )
    dungeon.tiles[room.inner] = tile_types.floor
    dungeon.mapped_tiles[room.outer] = True  # Part-11. Exercise 1: Scroll of mapping

    _, center_y = room.center
    start = (room.x1 + 2, center_y)
    player.place(*start, dungeon)
    dungeon.upstairs_location = start
    factories.up_stairs.spawn(dungeon, *start)

    factories.grakh.spawn(dungeon, room.x2 - 2, center_y)

    return dungeon


def free_positions(room: RectangularRoom, dungeon: GameMap) -> list[tuple[int, int]]:
    """Every tile inside the room not occupied by an entity."""
    return [
        (x, y)
        for x in range(room.x1 + 1, room.x2)
        for y in range(room.y1 + 1, room.y2)
        if not any(entity.x == x and entity.y == y for entity in dungeon.entities)
    ]


def generate_dungeon(
    room_min_size: int,
    room_max_size: int,
    map_width: int,
    map_height: int,
    player: Entity,
    seed: int,
    current_floor: int,
    equipment: list[Item],
) -> GameMap:
    """Generate a new dungeon map and place the player."""
    rng = random.Random(seed)

    dungeon = GameMap(map_width, map_height)

    rooms: list[RectangularRoom] = []

    max_rooms = get_value_for_floor(config.MAX_ROOMS_BY_FLOOR, current_floor)
    max_room_attempts = max_rooms * 2
    for _ in range(max_room_attempts):
        room_width  = rng.randint(room_min_size, room_max_size)
        room_height = rng.randint(room_min_size, room_max_size)

        x = rng.randint(0, dungeon.width  - room_width  - 1)
        y = rng.randint(0, dungeon.height - room_height - 1)

        new_room = RectangularRoom(x, y, room_width, room_height)

        # Skip this room if it overlaps with any existing room
        if any(new_room.intersects(other) for other in rooms):
            continue

        # Dig out the interior
        dungeon.tiles[new_room.inner] = tile_types.floor
        dungeon.mapped_tiles[new_room.outer] = True  # Part-11. Exercise 1: Scroll of mapping

        if not rooms:
            # First room: place the player here
            player.place(*new_room.center, dungeon)
            if current_floor > 1:
                dungeon.upstairs_location = new_room.center
                factories.up_stairs.spawn(dungeon, *new_room.center)

        else:
            # Part-3. Exercise 2: Connect to the nearest room
            nearest_room = rooms[0]
            nearest_distance = new_room.squared_distance(nearest_room)

            for room in rooms[1:]:
                distance = new_room.squared_distance(room)
                if distance < nearest_distance:
                    nearest_room = room
                    nearest_distance = distance

            # All subsequent rooms: dig a tunnel to another room
            for x, y in tunnel_between(
                rng,
                nearest_room.roughly_center(rng),
                new_room.roughly_center(rng),
            ):
                dungeon.tiles[x, y] = tile_types.floor
                dungeon.mapped_tiles[x-1:x+2, y-1:y+2] = True  # Part-11. Exercise 1: Scroll of mapping

            place_entities(rng, new_room, dungeon, current_floor)

        rooms.append(new_room)
        if len(rooms) >= max_rooms:
            break

    open_diagonal_gaps(dungeon)

    last_room = rooms[-1]
    free = free_positions(room=last_room, dungeon=dungeon)

    stair_pos = rng.choice(free) if free else last_room.center
    dungeon.downstairs_location = stair_pos
    factories.down_stairs.spawn(dungeon, *stair_pos)
    place_stairs_guardian(rng, dungeon, current_floor, free, stair_pos)  # Part-18. Exercise 1: Stairs guardian

    # Guaranteed equipment: the starting room on floor 1, a random room deeper down
    for item_template in equipment:
        # Part-23. Exercise 1: Place guaranteed equipment away from the arrival room
        room = rooms[0] if current_floor == 1 else rng.choice(rooms[1:] or rooms)
        free = free_positions(room, dungeon)
        if free:
            item_template.spawn(dungeon, *rng.choice(free))

    # Part-17. Exercise 2: XP from exploration
    dungeon.explorable_tiles = int(dungeon.tiles["walkable"].sum())

    return dungeon
