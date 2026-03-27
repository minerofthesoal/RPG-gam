"""Item generation, inventory management, and equipment system."""

import random
from game.settings import *


ITEM_PREFIXES = {
    "weapon": ["Rusty", "Sharp", "Gleaming", "Enchanted", "Cursed", "Ancient",
               "Blessed", "Shadowy", "Infernal", "Frozen", "Legendary"],
    "armor": ["Tattered", "Sturdy", "Reinforced", "Enchanted", "Mythril",
              "Obsidian", "Celestial", "Dragonscale", "Phantom", "Radiant"],
}

WEAPON_TYPES = [
    ("Sword", 8, "weapon"), ("Dagger", 5, "weapon"), ("Axe", 10, "weapon"),
    ("Staff", 6, "weapon"), ("Bow", 7, "weapon"), ("Mace", 9, "weapon"),
    ("Spear", 8, "weapon"), ("Wand", 5, "weapon"), ("Scythe", 11, "weapon"),
    ("Katana", 9, "weapon"),
]

ARMOR_TYPES = [
    ("Leather Armor", 4, "armor"), ("Chain Mail", 6, "armor"),
    ("Plate Armor", 9, "armor"), ("Robes", 2, "armor"),
    ("Brigandine", 5, "armor"), ("Scale Mail", 7, "armor"),
]

HELMET_TYPES = [
    ("Cap", 1, "helmet"), ("Helm", 3, "helmet"),
    ("Crown", 2, "helmet"), ("Hood", 1, "helmet"),
]

BOOT_TYPES = [
    ("Sandals", 1, "boots"), ("Leather Boots", 2, "boots"),
    ("Greaves", 3, "boots"), ("Winged Boots", 2, "boots"),
]

ACCESSORY_TYPES = [
    ("Ring", 0, "accessory"), ("Amulet", 0, "accessory"),
    ("Charm", 0, "accessory"), ("Talisman", 0, "accessory"),
]

POTION_TYPES = [
    {"name": "Health Potion", "type": "potion", "subtype": "heal", "value": 30,
     "description": "Restores 30 HP.", "price": 25},
    {"name": "Greater Health Potion", "type": "potion", "subtype": "heal", "value": 60,
     "description": "Restores 60 HP.", "price": 50},
    {"name": "Mana Potion", "type": "potion", "subtype": "mana", "value": 25,
     "description": "Restores 25 MP.", "price": 30},
    {"name": "Greater Mana Potion", "type": "potion", "subtype": "mana", "value": 50,
     "description": "Restores 50 MP.", "price": 55},
    {"name": "Antidote", "type": "potion", "subtype": "cure", "value": 0,
     "description": "Cures poison.", "price": 20, "cures": STATUS_POISON},
    {"name": "Elixir of Strength", "type": "potion", "subtype": "buff", "value": 0,
     "description": "Increases strength for 10 turns.", "price": 40,
     "status": STATUS_STRENGTH_UP, "duration": 10},
    {"name": "Shield Potion", "type": "potion", "subtype": "buff", "value": 0,
     "description": "Grants a shield for 5 turns.", "price": 35,
     "status": STATUS_SHIELD, "duration": 5, "power": 10},
    {"name": "Speed Tonic", "type": "potion", "subtype": "buff", "value": 0,
     "description": "Grants haste for 8 turns.", "price": 35,
     "status": STATUS_HASTE, "duration": 8},
    {"name": "Regeneration Potion", "type": "potion", "subtype": "buff", "value": 0,
     "description": "Regenerates HP over 10 turns.", "price": 45,
     "status": STATUS_REGEN, "duration": 10, "power": 3},
]

FOOD_TYPES = [
    {"name": "Bread", "type": "food", "hunger": 20, "description": "Simple but filling.", "price": 8},
    {"name": "Apple", "type": "food", "hunger": 10, "description": "Crisp and refreshing.", "price": 5},
    {"name": "Meat Stew", "type": "food", "hunger": 40, "description": "Hearty and warming.", "price": 15},
    {"name": "Cheese Wheel", "type": "food", "hunger": 25, "description": "Aged to perfection.", "price": 12},
    {"name": "Dried Fish", "type": "food", "hunger": 20, "description": "Salty but nutritious.", "price": 10},
    {"name": "Royal Feast", "type": "food", "hunger": 80, "description": "Fit for a king!", "price": 50},
    {"name": "Mystery Mushroom", "type": "food", "hunger": 15, "description": "Could be anything...", "price": 5},
    {"name": "Elven Waybread", "type": "food", "hunger": 50, "description": "Light yet sustaining.", "price": 30},
]

SCROLL_TYPES = [
    {"name": "Scroll of Fireball", "type": "scroll", "subtype": "damage", "value": 40,
     "description": "Deals fire damage to an enemy.", "price": 45},
    {"name": "Scroll of Teleport", "type": "scroll", "subtype": "teleport", "value": 0,
     "description": "Teleports to a random location.", "price": 30},
    {"name": "Scroll of Mapping", "type": "scroll", "subtype": "map", "value": 0,
     "description": "Reveals the entire floor.", "price": 50},
    {"name": "Scroll of Enchantment", "type": "scroll", "subtype": "enchant", "value": 2,
     "description": "Enhances an equipped item.", "price": 60},
    {"name": "Scroll of Identify", "type": "scroll", "subtype": "identify", "value": 0,
     "description": "Identifies an unknown item.", "price": 15},
]

MISC_TYPES = [
    {"name": "Lockpick", "type": "misc", "subtype": "tool", "description": "Opens locked chests.", "price": 15},
    {"name": "Torch", "type": "misc", "subtype": "light", "description": "Increases vision range.", "price": 10},
    {"name": "Rope", "type": "misc", "subtype": "tool", "description": "Useful for climbing.", "price": 12},
    {"name": "Monster Tooth", "type": "misc", "subtype": "material",
     "description": "Crafting material.", "price": 8},
    {"name": "Crystal Shard", "type": "misc", "subtype": "material",
     "description": "Glows with inner light.", "price": 15},
    {"name": "Ancient Coin", "type": "misc", "subtype": "treasure",
     "description": "Worth a lot to collectors.", "price": 25},
    {"name": "Soul Gem", "type": "misc", "subtype": "material",
     "description": "Contains trapped essence.", "price": 35},
    {"name": "Map Fragment", "type": "misc", "subtype": "quest",
     "description": "Part of a larger map.", "price": 20},
]

RARITY_COLORS = {
    "common": WHITE,
    "uncommon": GREEN,
    "rare": BLUE,
    "epic": PURPLE,
    "legendary": GOLD,
}

RARITY_MULTIPLIER = {
    "common": 1.0,
    "uncommon": 1.3,
    "rare": 1.6,
    "epic": 2.0,
    "legendary": 2.5,
}


def get_rarity(depth):
    roll = random.random() + depth * 0.02
    if roll > 0.95:
        return "legendary"
    elif roll > 0.85:
        return "epic"
    elif roll > 0.65:
        return "rare"
    elif roll > 0.40:
        return "uncommon"
    return "common"


def generate_equipment(item_type, depth):
    rarity = get_rarity(depth)
    mult = RARITY_MULTIPLIER[rarity]

    if item_type == "weapon":
        base_name, base_val, slot = random.choice(WEAPON_TYPES)
        prefix = random.choice(ITEM_PREFIXES["weapon"][:3 + min(depth, 8)])
        attack_val = int((base_val + random.randint(0, depth * 2)) * mult)
        item = {
            "name": f"{prefix} {base_name}",
            "type": "equipment",
            "slot": slot,
            "attack": attack_val,
            "defense": 0,
            "magic": random.randint(0, 3) if "Staff" in base_name or "Wand" in base_name else 0,
            "rarity": rarity,
            "description": f"A {rarity} {base_name.lower()}. ATK +{attack_val}",
            "price": int(attack_val * 5 * mult),
        }
    elif item_type == "armor":
        base_name, base_val, slot = random.choice(ARMOR_TYPES)
        prefix = random.choice(ITEM_PREFIXES["armor"][:3 + min(depth, 8)])
        defense_val = int((base_val + random.randint(0, depth)) * mult)
        item = {
            "name": f"{prefix} {base_name}",
            "type": "equipment",
            "slot": slot,
            "attack": 0,
            "defense": defense_val,
            "magic": 0,
            "rarity": rarity,
            "description": f"A {rarity} armor piece. DEF +{defense_val}",
            "price": int(defense_val * 5 * mult),
        }
    elif item_type == "helmet":
        base_name, base_val, slot = random.choice(HELMET_TYPES)
        defense_val = int((base_val + random.randint(0, depth // 2)) * mult)
        item = {
            "name": f"{base_name}",
            "type": "equipment",
            "slot": slot,
            "attack": 0,
            "defense": defense_val,
            "magic": 0,
            "rarity": rarity,
            "description": f"A {rarity} headpiece. DEF +{defense_val}",
            "price": int(defense_val * 4 * mult),
        }
    elif item_type == "boots":
        base_name, base_val, slot = random.choice(BOOT_TYPES)
        defense_val = int((base_val + random.randint(0, depth // 2)) * mult)
        item = {
            "name": f"{base_name}",
            "type": "equipment",
            "slot": slot,
            "attack": 0,
            "defense": defense_val,
            "magic": 0,
            "rarity": rarity,
            "description": f"A {rarity} footwear. DEF +{defense_val}",
            "price": int(defense_val * 4 * mult),
        }
    else:
        base_name, _, slot = random.choice(ACCESSORY_TYPES)
        magic_val = int((random.randint(2, 6) + depth) * mult)
        item = {
            "name": f"{base_name} of Power",
            "type": "equipment",
            "slot": slot,
            "attack": 0,
            "defense": 0,
            "magic": magic_val,
            "rarity": rarity,
            "description": f"A {rarity} {base_name.lower()}. MAG +{magic_val}",
            "price": int(magic_val * 6 * mult),
        }

    if rarity in ("epic", "legendary") and random.random() < 0.5:
        effects = [
            ("Life Steal", "Heals 10% of damage dealt"),
            ("Thorns", "Reflects 5 damage to attackers"),
            ("Lucky", "+5% critical hit chance"),
            ("Swift", "+1 action per combat turn"),
            ("Vampiric", "Heals 3 HP per kill"),
        ]
        eff_name, eff_desc = random.choice(effects)
        item["special_effect"] = eff_name
        item["description"] += f" [{eff_name}: {eff_desc}]"

    return item


def generate_item(item_type, depth=1):
    if item_type == "random":
        item_type = random.choice(["potion", "food", "weapon", "armor",
                                    "scroll", "misc", "helmet", "boots", "accessory"])

    if item_type == "potion":
        item = random.choice(POTION_TYPES).copy()
    elif item_type == "food":
        item = random.choice(FOOD_TYPES).copy()
    elif item_type == "scroll":
        item = random.choice(SCROLL_TYPES).copy()
    elif item_type == "misc":
        item = random.choice(MISC_TYPES).copy()
    elif item_type in ("weapon", "armor", "helmet", "boots", "accessory"):
        item = generate_equipment(item_type, depth)
    else:
        item = random.choice(POTION_TYPES).copy()

    if "price" not in item:
        item["price"] = 10
    return item


CRAFTING_RECIPES = {
    "Health Potion": {
        "ingredients": {"Monster Tooth": 1, "Crystal Shard": 1},
        "result": "Health Potion",
        "result_type": "potion",
    },
    "Enchanted Blade": {
        "ingredients": {"Soul Gem": 1, "Crystal Shard": 2},
        "result_type": "weapon",
        "bonus_depth": 3,
    },
    "Shield Potion": {
        "ingredients": {"Crystal Shard": 2, "Monster Tooth": 1},
        "result": "Shield Potion",
        "result_type": "potion",
    },
    "Elven Waybread": {
        "ingredients": {"Bread": 2, "Crystal Shard": 1},
        "result": "Elven Waybread",
        "result_type": "food",
    },
    "Greater Health Potion": {
        "ingredients": {"Health Potion": 2, "Soul Gem": 1},
        "result": "Greater Health Potion",
        "result_type": "potion",
    },
}


def can_craft(recipe_name, inventory):
    if recipe_name not in CRAFTING_RECIPES:
        return False
    recipe = CRAFTING_RECIPES[recipe_name]
    for ingredient, count in recipe["ingredients"].items():
        owned = sum(1 for item in inventory if item.get("name") == ingredient)
        if owned < count:
            return False
    return True


def craft_item(recipe_name, inventory, depth=1):
    if not can_craft(recipe_name, inventory):
        return None, inventory

    recipe = CRAFTING_RECIPES[recipe_name]
    new_inv = inventory[:]

    for ingredient, count in recipe["ingredients"].items():
        removed = 0
        for item in new_inv[:]:
            if item.get("name") == ingredient and removed < count:
                new_inv.remove(item)
                removed += 1

    if recipe["result_type"] == "weapon":
        result = generate_equipment("weapon", depth + recipe.get("bonus_depth", 0))
    elif recipe["result_type"] == "armor":
        result = generate_equipment("armor", depth + recipe.get("bonus_depth", 0))
    else:
        result_name = recipe.get("result", recipe_name)
        if recipe["result_type"] == "potion":
            result = next((p.copy() for p in POTION_TYPES if p["name"] == result_name), None)
        elif recipe["result_type"] == "food":
            result = next((f.copy() for f in FOOD_TYPES if f["name"] == result_name), None)
        if result is None:
            result = generate_item(recipe["result_type"], depth)

    return result, new_inv
