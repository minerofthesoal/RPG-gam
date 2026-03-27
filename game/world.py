"""Procedural world generation with biomes, rooms, and corridors."""

import random
import math
from game.settings import *


class Room:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.center_x = x + w // 2
        self.center_y = y + h // 2
        self.connected = False
        self.tags = []

    def intersects(self, other, padding=1):
        return (self.x - padding < other.x + other.w and
                self.x + self.w + padding > other.x and
                self.y - padding < other.y + other.h and
                self.y + self.h + padding > other.y)


class Floor:
    """A single dungeon floor / overworld area."""

    def __init__(self, width, height, depth=0, biome=None):
        self.width = width
        self.height = height
        self.depth = depth
        self.biome = biome or random.choice([
            BIOME_FOREST, BIOME_DESERT, BIOME_CAVE,
            BIOME_RUINS, BIOME_SWAMP, BIOME_TUNDRA, BIOME_VOLCANO
        ])
        self.tiles = [[TILE_WALL] * width for _ in range(height)]
        self.explored = [[False] * width for _ in range(height)]
        self.visible = [[False] * width for _ in range(height)]
        self.rooms = []
        self.entities = []
        self.items_on_ground = []
        self.spawn_point = (width // 2, height // 2)
        self.stairs_down = None
        self.stairs_up = None
        self.special_tiles = {}

    def generate(self):
        if self.biome == BIOME_VILLAGE:
            self._generate_village()
        elif self.biome in (BIOME_CAVE, BIOME_RUINS, BIOME_VOLCANO):
            self._generate_dungeon()
        else:
            self._generate_overworld()

        self._place_special_tiles()
        return self

    def _generate_dungeon(self):
        max_rooms = random.randint(8, 15)
        min_size, max_size = 4, 10

        for _ in range(200):
            w = random.randint(min_size, max_size)
            h = random.randint(min_size, max_size)
            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)
            room = Room(x, y, w, h)

            if not any(room.intersects(r) for r in self.rooms):
                self._carve_room(room)
                if self.rooms:
                    self._connect_rooms(self.rooms[-1], room)
                self.rooms.append(room)
                if len(self.rooms) >= max_rooms:
                    break

        if self.rooms:
            self.spawn_point = (self.rooms[0].center_x, self.rooms[0].center_y)
            self.stairs_down = (self.rooms[-1].center_x, self.rooms[-1].center_y)
            self.tiles[self.stairs_down[1]][self.stairs_down[0]] = TILE_STAIRS_DOWN

            if self.depth > 0:
                self.stairs_up = (self.rooms[0].center_x, self.rooms[0].center_y + 1)
                if self._in_bounds(*self.stairs_up):
                    self.tiles[self.stairs_up[1]][self.stairs_up[0]] = TILE_STAIRS_UP

        base_floor = TILE_STONE_FLOOR if self.biome == BIOME_RUINS else TILE_FLOOR
        for y in range(self.height):
            for x in range(self.width):
                if self.tiles[y][x] == TILE_FLOOR:
                    self.tiles[y][x] = base_floor

        if self.biome == BIOME_VOLCANO:
            self._scatter_tile(TILE_LAVA, 0.03)

    def _generate_overworld(self):
        for y in range(self.height):
            for x in range(self.width):
                self.tiles[y][x] = TILE_GRASS

        for _ in range(random.randint(3, 6)):
            cx, cy = random.randint(5, self.width - 5), random.randint(5, self.height - 5)
            r = random.randint(3, 8)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r:
                        nx, ny = cx + dx, cy + dy
                        if self._in_bounds(nx, ny):
                            self.tiles[ny][nx] = TILE_TREE

        biome_tiles = {
            BIOME_DESERT: (TILE_SAND, 0.6),
            BIOME_SWAMP: (TILE_WATER, 0.2),
            BIOME_TUNDRA: (TILE_ICE, 0.3),
            BIOME_FOREST: (TILE_TREE, 0.15),
        }
        if self.biome in biome_tiles:
            tile_type, density = biome_tiles[self.biome]
            self._scatter_tile(tile_type, density)

        for _ in range(random.randint(1, 3)):
            self._generate_water_body()

        num_clearings = random.randint(4, 8)
        for _ in range(num_clearings):
            cx = random.randint(8, self.width - 8)
            cy = random.randint(8, self.height - 8)
            r = random.randint(3, 6)
            room = Room(cx - r, cy - r, r * 2, r * 2)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r:
                        nx, ny = cx + dx, cy + dy
                        if self._in_bounds(nx, ny):
                            self.tiles[ny][nx] = TILE_GRASS
            self.rooms.append(room)

        for y in range(self.height):
            self.tiles[y][0] = TILE_WALL
            self.tiles[y][self.width - 1] = TILE_WALL
        for x in range(self.width):
            self.tiles[0][x] = TILE_WALL
            self.tiles[self.height - 1][x] = TILE_WALL

        if self.rooms:
            self.spawn_point = (self.rooms[0].center_x, self.rooms[0].center_y)
            self.stairs_down = (self.rooms[-1].center_x, self.rooms[-1].center_y)
            self.tiles[self.stairs_down[1]][self.stairs_down[0]] = TILE_STAIRS_DOWN

    def _generate_village(self):
        for y in range(self.height):
            for x in range(self.width):
                self.tiles[y][x] = TILE_GRASS

        for y in range(self.height):
            self.tiles[y][0] = TILE_WALL
            self.tiles[y][self.width - 1] = TILE_WALL
        for x in range(self.width):
            self.tiles[0][x] = TILE_WALL
            self.tiles[self.height - 1][x] = TILE_WALL

        path_y = self.height // 2
        for x in range(1, self.width - 1):
            self.tiles[path_y][x] = TILE_SAND
            if self._in_bounds(x, path_y - 1):
                self.tiles[path_y - 1][x] = TILE_SAND

        for i in range(random.randint(4, 7)):
            side = 1 if i % 2 == 0 else -1
            bx = 5 + i * 9
            by = path_y + side * 5
            bw, bh = random.randint(5, 7), random.randint(4, 6)
            if bx + bw < self.width - 1 and 1 < by < self.height - bh - 1:
                room = Room(bx, by, bw, bh)
                for dy in range(bh):
                    for dx in range(bw):
                        nx, ny = bx + dx, by + dy
                        if dy == 0 or dy == bh - 1 or dx == 0 or dx == bw - 1:
                            self.tiles[ny][nx] = TILE_WALL
                        else:
                            self.tiles[ny][nx] = TILE_STONE_FLOOR
                door_x = bx + bw // 2
                door_y = by if side > 0 else by + bh - 1
                self.tiles[door_y][door_x] = TILE_DOOR
                room.tags.append("building")
                self.rooms.append(room)

        self.spawn_point = (self.width // 2, path_y)

    def _generate_water_body(self):
        cx = random.randint(10, self.width - 10)
        cy = random.randint(10, self.height - 10)
        rx = random.randint(3, 8)
        ry = random.randint(3, 6)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0:
                    nx, ny = cx + dx, cy + dy
                    if self._in_bounds(nx, ny):
                        self.tiles[ny][nx] = TILE_WATER

    def _carve_room(self, room):
        for y in range(room.y, room.y + room.h):
            for x in range(room.x, room.x + room.w):
                if self._in_bounds(x, y):
                    self.tiles[y][x] = TILE_FLOOR

    def _connect_rooms(self, r1, r2):
        x, y = r1.center_x, r1.center_y
        tx, ty = r2.center_x, r2.center_y

        if random.random() < 0.5:
            self._carve_h_tunnel(x, tx, y)
            self._carve_v_tunnel(y, ty, tx)
        else:
            self._carve_v_tunnel(y, ty, x)
            self._carve_h_tunnel(x, tx, ty)

    def _carve_h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if self._in_bounds(x, y):
                self.tiles[y][x] = TILE_FLOOR

    def _carve_v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if self._in_bounds(x, y):
                self.tiles[y][x] = TILE_FLOOR

    def _scatter_tile(self, tile_type, density):
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.tiles[y][x] in (TILE_GRASS, TILE_FLOOR) and random.random() < density:
                    self.tiles[y][x] = tile_type

    def _place_special_tiles(self):
        walkable = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.tiles[y][x] in TILE_WALKABLE and (x, y) != self.spawn_point:
                    walkable.append((x, y))

        if walkable:
            for _ in range(random.randint(1, 3)):
                pos = random.choice(walkable)
                self.tiles[pos[1]][pos[0]] = TILE_CHEST
                walkable.remove(pos)
                self.special_tiles[pos] = "chest"

            if len(walkable) > 2 and random.random() < 0.4:
                pos = random.choice(walkable)
                self.tiles[pos[1]][pos[0]] = TILE_SHRINE
                walkable.remove(pos)
                self.special_tiles[pos] = "shrine"

    def _in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, x, y):
        if not self._in_bounds(x, y):
            return False
        return self.tiles[y][x] in TILE_WALKABLE

    def compute_fov(self, px, py, radius=8):
        for y in range(self.height):
            for x in range(self.width):
                self.visible[y][x] = False

        for angle_i in range(360):
            angle = math.radians(angle_i)
            dx = math.cos(angle)
            dy = math.sin(angle)
            x, y = float(px), float(py)
            for _ in range(radius):
                ix, iy = int(round(x)), int(round(y))
                if not self._in_bounds(ix, iy):
                    break
                self.visible[iy][ix] = True
                self.explored[iy][ix] = True
                if self.tiles[iy][ix] == TILE_WALL:
                    break
                x += dx
                y += dy

    def get_neighbors(self, x, y, include_diagonal=False):
        dirs = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        if include_diagonal:
            dirs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        result = []
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if self._in_bounds(nx, ny):
                result.append((nx, ny))
        return result


class World:
    """Manages all floors and world state."""

    def __init__(self, seed=None):
        self.seed = seed or random.randint(0, 999999)
        random.seed(self.seed)
        self.floors = {}
        self.current_depth = 0
        self.day_tick = MORNING
        self.day_count = 1
        self.weather = "clear"
        self.story_flags = set()

    def get_floor(self, depth):
        if depth not in self.floors:
            if depth == 0:
                biome = random.choice([BIOME_FOREST, BIOME_DESERT, BIOME_SWAMP, BIOME_TUNDRA])
            elif depth == -1:
                biome = BIOME_VILLAGE
            else:
                biome = random.choice([BIOME_CAVE, BIOME_RUINS, BIOME_VOLCANO])
            floor = Floor(MAP_WIDTH, MAP_HEIGHT, depth, biome)
            floor.generate()
            self.floors[depth] = floor
        return self.floors[depth]

    def current_floor(self):
        return self.get_floor(self.current_depth)

    def advance_time(self, ticks=1):
        self.day_tick = (self.day_tick + ticks) % DAY_LENGTH
        if self.day_tick < ticks:
            self.day_count += 1
            if random.random() < 0.3:
                self.weather = random.choice(["clear", "rain", "fog", "storm", "snow"])

    def get_time_of_day(self):
        if self.day_tick < MORNING:
            return "Dawn"
        elif self.day_tick < NOON:
            return "Morning"
        elif self.day_tick < AFTERNOON:
            return "Noon"
        elif self.day_tick < DUSK:
            return "Afternoon"
        elif self.day_tick < EVENING:
            return "Dusk"
        elif self.day_tick < NIGHT:
            return "Evening"
        elif self.day_tick < MIDNIGHT:
            return "Night"
        else:
            return "Midnight"

    def is_night(self):
        return self.day_tick >= NIGHT or self.day_tick < DAWN + 30

    def get_ambient_light(self):
        if MORNING <= self.day_tick < DUSK:
            return 1.0
        elif DAWN <= self.day_tick < MORNING:
            return 0.4 + 0.6 * (self.day_tick - DAWN) / (MORNING - DAWN)
        elif DUSK <= self.day_tick < NIGHT:
            return 1.0 - 0.6 * (self.day_tick - DUSK) / (NIGHT - DUSK)
        else:
            return 0.3
