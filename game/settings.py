"""Game constants and configuration."""

# Window
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "Chronicles of the Shattered Realm"

# Tiles
TILE_SIZE = 32
MAP_WIDTH = 80
MAP_HEIGHT = 60
CHUNK_SIZE = 16

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (220, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 220)
YELLOW = (240, 220, 50)
ORANGE = (240, 150, 30)
PURPLE = (160, 50, 200)
CYAN = (50, 200, 220)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
BROWN = (139, 90, 43)
DARK_GREEN = (34, 100, 34)
DARK_BLUE = (20, 40, 100)
GOLD = (255, 215, 0)
PINK = (255, 105, 180)
TEAL = (0, 128, 128)

# UI Colors
UI_BG = (20, 15, 30)
UI_PANEL = (35, 28, 50)
UI_BORDER = (80, 60, 120)
UI_HIGHLIGHT = (120, 90, 180)
UI_TEXT = (220, 215, 230)
UI_TEXT_DIM = (140, 130, 160)
UI_HEALTH = (200, 50, 50)
UI_MANA = (50, 100, 220)
UI_XP = (50, 200, 100)
UI_HUNGER = (200, 150, 50)

# Tile types
TILE_FLOOR = 0
TILE_WALL = 1
TILE_WATER = 2
TILE_GRASS = 3
TILE_SAND = 4
TILE_STONE_FLOOR = 5
TILE_DOOR = 6
TILE_STAIRS_DOWN = 7
TILE_STAIRS_UP = 8
TILE_TREE = 9
TILE_LAVA = 10
TILE_ICE = 11
TILE_BRIDGE = 12
TILE_CHEST = 13
TILE_SHRINE = 14

TILE_COLORS = {
    TILE_FLOOR: (60, 50, 40),
    TILE_WALL: (100, 90, 80),
    TILE_WATER: (30, 60, 140),
    TILE_GRASS: (40, 100, 40),
    TILE_SAND: (180, 160, 100),
    TILE_STONE_FLOOR: (80, 80, 90),
    TILE_DOOR: (120, 80, 40),
    TILE_STAIRS_DOWN: (200, 200, 50),
    TILE_STAIRS_UP: (50, 200, 200),
    TILE_TREE: (20, 70, 20),
    TILE_LAVA: (200, 60, 20),
    TILE_ICE: (170, 210, 240),
    TILE_BRIDGE: (100, 70, 30),
    TILE_CHEST: (200, 180, 50),
    TILE_SHRINE: (180, 140, 220),
}

TILE_WALKABLE = {
    TILE_FLOOR, TILE_GRASS, TILE_SAND, TILE_STONE_FLOOR,
    TILE_DOOR, TILE_STAIRS_DOWN, TILE_STAIRS_UP, TILE_BRIDGE,
    TILE_CHEST, TILE_SHRINE, TILE_ICE,
}

TILE_SYMBOLS = {
    TILE_FLOOR: '.',
    TILE_WALL: '#',
    TILE_WATER: '~',
    TILE_GRASS: '"',
    TILE_SAND: ':',
    TILE_STONE_FLOOR: '.',
    TILE_DOOR: '+',
    TILE_STAIRS_DOWN: '>',
    TILE_STAIRS_UP: '<',
    TILE_TREE: 'T',
    TILE_LAVA: '&',
    TILE_ICE: '=',
    TILE_BRIDGE: '=',
    TILE_CHEST: '$',
    TILE_SHRINE: '*',
}

# Character classes
CLASSES = {
    "Wanderer": {
        "description": "A jack-of-all-trades drifter with balanced stats.",
        "hp": 100, "mp": 50, "str": 10, "dex": 10, "int": 10, "lck": 10,
        "color": ORANGE,
        "starting_cards": ["Strike", "Defend", "Quick Step"],
    },
    "Arcanist": {
        "description": "A scholar of forbidden magic with devastating spells.",
        "hp": 70, "mp": 100, "str": 6, "dex": 8, "int": 16, "lck": 8,
        "color": PURPLE,
        "starting_cards": ["Arcane Bolt", "Mana Shield", "Meditate"],
    },
    "Blade Dancer": {
        "description": "A swift warrior who fights with grace and precision.",
        "hp": 85, "mp": 40, "str": 12, "dex": 16, "int": 6, "lck": 10,
        "color": CYAN,
        "starting_cards": ["Slash", "Parry", "Dash Strike"],
    },
    "Shadow Walker": {
        "description": "A stealthy rogue who strikes from the darkness.",
        "hp": 80, "mp": 60, "str": 8, "dex": 14, "int": 8, "lck": 14,
        "color": DARK_GRAY,
        "starting_cards": ["Backstab", "Smoke Bomb", "Poison Blade"],
    },
    "Iron Guardian": {
        "description": "An armored sentinel who shields allies and crushes foes.",
        "hp": 140, "mp": 30, "str": 14, "dex": 6, "int": 6, "lck": 8,
        "color": LIGHT_GRAY,
        "starting_cards": ["Shield Bash", "Fortify", "Heavy Strike"],
    },
}

# Biomes
BIOME_FOREST = "Whispering Woods"
BIOME_DESERT = "Scorched Wastes"
BIOME_CAVE = "Crystal Depths"
BIOME_RUINS = "Ancient Ruins"
BIOME_SWAMP = "Murky Fens"
BIOME_TUNDRA = "Frozen Reach"
BIOME_VOLCANO = "Ember Peaks"
BIOME_VILLAGE = "Haven Village"

# Day/night cycle
DAY_LENGTH = 600  # ticks per full day
DAWN = 0
MORNING = 75
NOON = 150
AFTERNOON = 225
DUSK = 300
EVENING = 375
NIGHT = 450
MIDNIGHT = 525

# Hunger
MAX_HUNGER = 100
HUNGER_RATE = 0.15
HUNGER_DAMAGE_THRESHOLD = 20
HUNGER_DAMAGE = 1

# Experience
XP_TABLE = [0, 100, 250, 500, 800, 1200, 1700, 2400, 3200, 4200,
            5400, 6800, 8500, 10500, 13000, 16000, 19500, 24000, 29000, 35000]

# Status effects
STATUS_POISON = "Poison"
STATUS_BURN = "Burn"
STATUS_FREEZE = "Freeze"
STATUS_STUN = "Stun"
STATUS_REGEN = "Regen"
STATUS_SHIELD = "Shield"
STATUS_STRENGTH_UP = "Strength Up"
STATUS_WEAK = "Weak"
STATUS_BLIND = "Blind"
STATUS_HASTE = "Haste"

STATUS_COLORS = {
    STATUS_POISON: GREEN,
    STATUS_BURN: ORANGE,
    STATUS_FREEZE: CYAN,
    STATUS_STUN: YELLOW,
    STATUS_REGEN: PINK,
    STATUS_SHIELD: LIGHT_GRAY,
    STATUS_STRENGTH_UP: RED,
    STATUS_WEAK: GRAY,
    STATUS_BLIND: DARK_GRAY,
    STATUS_HASTE: TEAL,
}

# Reputation factions
FACTIONS = ["Merchants Guild", "Shadow Syndicate", "Arcane Order",
            "Iron Legion", "Forest Wardens", "Nomad Tribes"]
