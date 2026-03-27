"""NPCs, enemies, and companions."""

import random
from game.settings import *
from game.player import StatusEffect


class Entity:
    def __init__(self, x, y, name, symbol, color, entity_type="neutral"):
        self.x = x
        self.y = y
        self.name = name
        self.symbol = symbol
        self.color = color
        self.entity_type = entity_type  # "enemy", "npc", "companion", "boss"
        self.alive = True
        self.hp = 10
        self.max_hp = 10
        self.attack = 5
        self.defense = 2
        self.speed = 5
        self.xp_reward = 10
        self.gold_reward = 5
        self.loot_table = []
        self.status_effects = []
        self.behavior = "wander"
        self.dialog_id = None
        self.shop_inventory = None
        self.quest_id = None
        self.aggro_range = 6
        self.faction = None
        self.abilities = []

    def take_damage(self, amount):
        reduced = max(1, amount - self.defense // 3)
        self.hp -= reduced
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return reduced

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def add_status(self, name, duration, power=1):
        for eff in self.status_effects:
            if eff.name == name:
                eff.duration = max(eff.duration, duration)
                return
        self.status_effects.append(StatusEffect(name, duration, power))

    def tick_status_effects(self):
        messages = []
        remaining = []
        for eff in self.status_effects:
            if eff.name == STATUS_POISON:
                self.hp -= eff.power
                messages.append(f"{self.name} takes {eff.power} poison damage!")
            elif eff.name == STATUS_BURN:
                self.hp -= eff.power
                messages.append(f"{self.name} takes {eff.power} burn damage!")
            elif eff.name == STATUS_STUN:
                messages.append(f"{self.name} is stunned!")
            if eff.tick():
                remaining.append(eff)
        self.status_effects = remaining
        if self.hp <= 0:
            self.alive = False
        return messages

    def has_status(self, name):
        return any(e.name == name for e in self.status_effects)

    def get_ai_action(self, player_x, player_y, floor):
        if not self.alive or self.has_status(STATUS_STUN):
            return None, 0, 0

        dx = player_x - self.x
        dy = player_y - self.y
        dist = abs(dx) + abs(dy)

        if self.entity_type == "enemy":
            if dist <= self.aggro_range:
                if dist == 1:
                    return "attack", 0, 0
                move_x = (1 if dx > 0 else -1) if dx != 0 else 0
                move_y = (1 if dy > 0 else -1) if dy != 0 else 0
                if random.random() < 0.7:
                    if floor.is_walkable(self.x + move_x, self.y):
                        return "move", move_x, 0
                    elif floor.is_walkable(self.x, self.y + move_y):
                        return "move", 0, move_y
                else:
                    if floor.is_walkable(self.x, self.y + move_y):
                        return "move", 0, move_y
                    elif floor.is_walkable(self.x + move_x, self.y):
                        return "move", move_x, 0
            else:
                return self._wander(floor)
        elif self.behavior == "wander":
            return self._wander(floor)
        return None, 0, 0

    def _wander(self, floor):
        if random.random() < 0.3:
            dx, dy = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
            if floor.is_walkable(self.x + dx, self.y + dy):
                return "move", dx, dy
        return None, 0, 0

    def choose_ability(self, player):
        if not self.abilities:
            return None
        usable = [a for a in self.abilities if random.random() < a.get("chance", 0.3)]
        if usable:
            return random.choice(usable)
        return None


def create_enemy(name, depth=1):
    enemies = {
        "Slime": {
            "symbol": "s", "color": GREEN, "hp": 15, "atk": 4, "def": 1,
            "xp": 12, "gold": 5, "abilities": [
                {"name": "Dissolve", "damage": 6, "chance": 0.2},
            ],
        },
        "Goblin": {
            "symbol": "g", "color": (100, 180, 50), "hp": 20, "atk": 7, "def": 2,
            "xp": 18, "gold": 10, "abilities": [
                {"name": "Stab", "damage": 10, "chance": 0.3},
            ],
        },
        "Skeleton": {
            "symbol": "k", "color": WHITE, "hp": 25, "atk": 9, "def": 4,
            "xp": 25, "gold": 12, "abilities": [
                {"name": "Bone Throw", "damage": 8, "chance": 0.25},
            ],
        },
        "Bat": {
            "symbol": "b", "color": DARK_GRAY, "hp": 10, "atk": 5, "def": 1,
            "xp": 8, "gold": 3, "abilities": [],
        },
        "Spider": {
            "symbol": "a", "color": (80, 40, 20), "hp": 18, "atk": 6, "def": 2,
            "xp": 15, "gold": 7, "abilities": [
                {"name": "Web Shot", "damage": 3, "chance": 0.3, "status": STATUS_STUN, "duration": 1},
            ],
        },
        "Wolf": {
            "symbol": "w", "color": GRAY, "hp": 22, "atk": 10, "def": 3,
            "xp": 20, "gold": 8, "abilities": [
                {"name": "Lunge", "damage": 14, "chance": 0.25},
            ],
        },
        "Dark Mage": {
            "symbol": "M", "color": PURPLE, "hp": 30, "atk": 12, "def": 3,
            "xp": 35, "gold": 25, "abilities": [
                {"name": "Shadow Bolt", "damage": 16, "chance": 0.4},
                {"name": "Curse", "damage": 0, "chance": 0.2, "status": STATUS_WEAK, "duration": 3},
            ],
        },
        "Golem": {
            "symbol": "G", "color": BROWN, "hp": 50, "atk": 15, "def": 8,
            "xp": 45, "gold": 30, "abilities": [
                {"name": "Ground Slam", "damage": 20, "chance": 0.3},
            ],
        },
        "Fire Elemental": {
            "symbol": "F", "color": ORANGE, "hp": 35, "atk": 14, "def": 4,
            "xp": 40, "gold": 20, "abilities": [
                {"name": "Fireball", "damage": 18, "chance": 0.35, "status": STATUS_BURN, "duration": 3},
            ],
        },
        "Ice Wraith": {
            "symbol": "W", "color": CYAN, "hp": 28, "atk": 11, "def": 5,
            "xp": 30, "gold": 18, "abilities": [
                {"name": "Frost Breath", "damage": 12, "chance": 0.35, "status": STATUS_FREEZE, "duration": 2},
            ],
        },
        "Mimic": {
            "symbol": "$", "color": GOLD, "hp": 40, "atk": 16, "def": 6,
            "xp": 50, "gold": 50, "abilities": [
                {"name": "Chomp", "damage": 22, "chance": 0.3},
            ],
        },
        "Shadow Assassin": {
            "symbol": "S", "color": (40, 20, 60), "hp": 32, "atk": 18, "def": 4,
            "xp": 55, "gold": 35, "abilities": [
                {"name": "Shadow Strike", "damage": 25, "chance": 0.3},
                {"name": "Vanish", "damage": 0, "chance": 0.15},
            ],
        },
    }

    tier1 = ["Slime", "Bat", "Spider"]
    tier2 = ["Goblin", "Skeleton", "Wolf"]
    tier3 = ["Dark Mage", "Fire Elemental", "Ice Wraith"]
    tier4 = ["Golem", "Mimic", "Shadow Assassin"]

    if name not in enemies:
        if depth <= 2:
            name = random.choice(tier1)
        elif depth <= 4:
            name = random.choice(tier1 + tier2)
        elif depth <= 7:
            name = random.choice(tier2 + tier3)
        else:
            name = random.choice(tier3 + tier4)

    data = enemies[name]
    scale = 1 + (depth - 1) * 0.15
    e = Entity(0, 0, name, data["symbol"], data["color"], "enemy")
    e.hp = int(data["hp"] * scale)
    e.max_hp = e.hp
    e.attack = int(data["atk"] * scale)
    e.defense = int(data["def"] * scale)
    e.xp_reward = int(data["xp"] * scale)
    e.gold_reward = int(data["gold"] * scale)
    e.abilities = data.get("abilities", [])
    return e


def create_boss(depth):
    bosses = [
        {"name": "The Hollow King", "symbol": "K", "color": GOLD,
         "hp": 150, "atk": 25, "def": 10, "xp": 200, "gold": 100,
         "abilities": [
             {"name": "Royal Decree", "damage": 30, "chance": 0.3},
             {"name": "Summon Guards", "damage": 0, "chance": 0.2, "special": "summon"},
             {"name": "Crown's Wrath", "damage": 40, "chance": 0.15},
         ]},
        {"name": "Voidmother", "symbol": "V", "color": PURPLE,
         "hp": 120, "atk": 30, "def": 7, "xp": 220, "gold": 110,
         "abilities": [
             {"name": "Void Tendril", "damage": 25, "chance": 0.35, "status": STATUS_POISON, "duration": 4},
             {"name": "Reality Warp", "damage": 35, "chance": 0.2},
             {"name": "Dark Heal", "damage": -30, "chance": 0.15, "special": "heal"},
         ]},
        {"name": "The Iron Colossus", "symbol": "C", "color": LIGHT_GRAY,
         "hp": 250, "atk": 20, "def": 15, "xp": 250, "gold": 120,
         "abilities": [
             {"name": "Steel Fist", "damage": 35, "chance": 0.3},
             {"name": "Earthquake", "damage": 20, "chance": 0.25},
             {"name": "Armor Up", "damage": 0, "chance": 0.2, "special": "buff_def"},
         ]},
        {"name": "Ember Wyrm", "symbol": "D", "color": RED,
         "hp": 180, "atk": 28, "def": 8, "xp": 230, "gold": 130,
         "abilities": [
             {"name": "Fire Breath", "damage": 35, "chance": 0.3, "status": STATUS_BURN, "duration": 4},
             {"name": "Tail Sweep", "damage": 20, "chance": 0.3},
             {"name": "Inferno", "damage": 45, "chance": 0.1},
         ]},
    ]

    boss_data = bosses[depth % len(bosses)]
    scale = 1 + (depth - 1) * 0.2
    e = Entity(0, 0, boss_data["name"], boss_data["symbol"], boss_data["color"], "boss")
    e.hp = int(boss_data["hp"] * scale)
    e.max_hp = e.hp
    e.attack = int(boss_data["atk"] * scale)
    e.defense = int(boss_data["def"] * scale)
    e.xp_reward = int(boss_data["xp"] * scale)
    e.gold_reward = int(boss_data["gold"] * scale)
    e.abilities = boss_data["abilities"]
    e.aggro_range = 10
    return e


def create_npc(npc_type, x, y):
    npcs = {
        "Merchant": {
            "symbol": "M", "color": GOLD,
            "dialog_id": "merchant_generic",
            "shop": True,
        },
        "Elder": {
            "symbol": "E", "color": WHITE,
            "dialog_id": "elder_intro",
            "quest": "main_quest_1",
        },
        "Blacksmith": {
            "symbol": "B", "color": ORANGE,
            "dialog_id": "blacksmith_generic",
            "shop": True,
        },
        "Healer": {
            "symbol": "H", "color": PINK,
            "dialog_id": "healer_generic",
        },
        "Mysterious Stranger": {
            "symbol": "?", "color": PURPLE,
            "dialog_id": "stranger_hint",
        },
        "Guard": {
            "symbol": "G", "color": LIGHT_GRAY,
            "dialog_id": "guard_generic",
        },
        "Scholar": {
            "symbol": "S", "color": CYAN,
            "dialog_id": "scholar_lore",
        },
        "Tavern Keeper": {
            "symbol": "T", "color": BROWN,
            "dialog_id": "tavern_keeper",
            "shop": True,
        },
    }

    data = npcs.get(npc_type, npcs["Merchant"])
    e = Entity(x, y, npc_type, data["symbol"], data["color"], "npc")
    e.dialog_id = data["dialog_id"]
    e.behavior = "stationary"

    if data.get("shop"):
        e.shop_inventory = generate_shop_inventory(npc_type)
    if data.get("quest"):
        e.quest_id = data["quest"]

    return e


def create_companion(comp_type):
    companions = {
        "Fox Spirit": {
            "symbol": "f", "color": ORANGE, "hp": 40, "atk": 8, "def": 3,
            "ability": "Scout ahead (reveals map)",
        },
        "Stone Golem": {
            "symbol": "g", "color": GRAY, "hp": 80, "atk": 12, "def": 8,
            "ability": "Tank hits (absorbs damage)",
        },
        "Fairy": {
            "symbol": "i", "color": PINK, "hp": 25, "atk": 4, "def": 1,
            "ability": "Heal (restores HP each turn)",
        },
        "Shadow Cat": {
            "symbol": "c", "color": DARK_GRAY, "hp": 35, "atk": 14, "def": 2,
            "ability": "Stealth strike (bonus crit damage)",
        },
    }

    data = companions.get(comp_type, companions["Fox Spirit"])
    e = Entity(0, 0, comp_type, data["symbol"], data["color"], "companion")
    e.hp = data["hp"]
    e.max_hp = data["hp"]
    e.attack = data["atk"]
    e.defense = data["def"]
    e.abilities = [{"name": data["ability"], "type": "passive"}]
    e.behavior = "follow"
    return e


def generate_shop_inventory(shop_type):
    from game.inventory import generate_item
    items = []
    if shop_type == "Merchant":
        for _ in range(6):
            items.append(generate_item(random.choice(["potion", "food", "scroll", "misc"]), 1))
    elif shop_type == "Blacksmith":
        for _ in range(4):
            items.append(generate_item(random.choice(["weapon", "armor"]), random.randint(1, 3)))
    elif shop_type == "Tavern Keeper":
        for _ in range(5):
            items.append(generate_item("food", 1))
    return items


def populate_floor(floor, depth):
    walkable = []
    for y in range(2, floor.height - 2):
        for x in range(2, floor.width - 2):
            if floor.is_walkable(x, y) and (x, y) != floor.spawn_point:
                if floor.stairs_down and (x, y) == floor.stairs_down:
                    continue
                walkable.append((x, y))

    random.shuffle(walkable)
    idx = 0

    if floor.biome == BIOME_VILLAGE:
        npc_types = ["Merchant", "Elder", "Blacksmith", "Healer",
                     "Guard", "Scholar", "Tavern Keeper", "Mysterious Stranger"]
        for npc_type in npc_types:
            if idx < len(walkable):
                x, y = walkable[idx]
                idx += 1
                npc = create_npc(npc_type, x, y)
                floor.entities.append(npc)
        return

    num_enemies = min(len(walkable) // 8, random.randint(5 + depth, 10 + depth * 2))
    for _ in range(num_enemies):
        if idx >= len(walkable):
            break
        x, y = walkable[idx]
        idx += 1
        enemy = create_enemy("random", depth)
        enemy.x = x
        enemy.y = y
        floor.entities.append(enemy)

    if depth > 0 and depth % 3 == 0:
        if idx < len(walkable):
            x, y = walkable[idx]
            idx += 1
            boss = create_boss(depth)
            boss.x = x
            boss.y = y
            floor.entities.append(boss)

    if random.random() < 0.3 and idx < len(walkable):
        x, y = walkable[idx]
        idx += 1
        npc = create_npc(random.choice(["Merchant", "Mysterious Stranger", "Healer"]), x, y)
        floor.entities.append(npc)

    from game.inventory import generate_item
    num_items = random.randint(2, 5 + depth)
    for _ in range(num_items):
        if idx >= len(walkable):
            break
        x, y = walkable[idx]
        idx += 1
        item = generate_item("random", depth)
        item["x"] = x
        item["y"] = y
        floor.items_on_ground.append(item)
