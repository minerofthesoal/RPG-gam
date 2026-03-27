"""Player character with stats, inventory, and progression."""

import random
from game.settings import *


class StatusEffect:
    def __init__(self, name, duration, power=1):
        self.name = name
        self.duration = duration
        self.power = power

    def tick(self):
        self.duration -= 1
        return self.duration > 0


class Player:
    def __init__(self, name="Hero", char_class="Wanderer"):
        self.name = name
        self.char_class = char_class
        cls = CLASSES[char_class]

        # Core stats
        self.max_hp = cls["hp"]
        self.hp = self.max_hp
        self.max_mp = cls["mp"]
        self.mp = self.max_mp
        self.strength = cls["str"]
        self.dexterity = cls["dex"]
        self.intelligence = cls["int"]
        self.luck = cls["lck"]
        self.color = cls["color"]

        # Position
        self.x = 0
        self.y = 0

        # Level & XP
        self.level = 1
        self.xp = 0
        self.skill_points = 0

        # Hunger
        self.hunger = MAX_HUNGER
        self.hunger_timer = 0.0

        # Inventory
        self.inventory = []
        self.max_inventory = 20
        self.equipment = {
            "weapon": None,
            "armor": None,
            "accessory": None,
            "helmet": None,
            "boots": None,
        }
        self.gold = 50

        # Cards / abilities
        self.deck = []
        self.hand = []
        self.discard = []
        self.max_hand_size = 5
        self.max_actions_per_turn = 3

        # Status effects
        self.status_effects = []

        # Skills unlocked
        self.skills = {}
        self.skill_tree_points = 0

        # Customization
        self.appearance = {
            "hair_color": random.choice([RED, BROWN, YELLOW, BLACK, WHITE, PURPLE]),
            "skin_tone": random.choice([(240, 200, 160), (200, 160, 120), (160, 120, 80), (120, 80, 50)]),
            "eye_color": random.choice([BLUE, GREEN, BROWN, PURPLE, RED]),
        }

        # Companions
        self.companion = None

        # Reputation
        self.reputation = {faction: 0 for faction in FACTIONS}

        # Stats tracking
        self.monsters_killed = 0
        self.floors_explored = 0
        self.items_found = 0
        self.deaths = 0
        self.total_damage_dealt = 0
        self.total_damage_taken = 0
        self.cards_played = 0

        # Quests
        self.active_quests = []
        self.completed_quests = []

        # Discovered recipes
        self.known_recipes = set()

        # Map awareness
        self.minimap_revealed = set()

    def xp_to_next_level(self):
        if self.level >= len(XP_TABLE):
            return XP_TABLE[-1] * 2
        return XP_TABLE[self.level] - self.xp

    def gain_xp(self, amount):
        self.xp += amount
        leveled = False
        while self.level < len(XP_TABLE) and self.xp >= XP_TABLE[self.level]:
            self.level += 1
            self.skill_points += 3
            self.skill_tree_points += 1
            self.max_hp += random.randint(5, 15)
            self.max_mp += random.randint(3, 8)
            self.hp = self.max_hp
            self.mp = self.max_mp
            stat = random.choice(["strength", "dexterity", "intelligence", "luck"])
            setattr(self, stat, getattr(self, stat) + 1)
            leveled = True
        return leveled

    def get_attack_power(self):
        base = self.strength * 2
        if self.equipment["weapon"]:
            base += self.equipment["weapon"].get("attack", 0)
        for eff in self.status_effects:
            if eff.name == STATUS_STRENGTH_UP:
                base = int(base * 1.5)
            elif eff.name == STATUS_WEAK:
                base = int(base * 0.6)
        return max(1, base)

    def get_defense(self):
        base = self.dexterity
        for slot in ["armor", "helmet", "boots"]:
            if self.equipment[slot]:
                base += self.equipment[slot].get("defense", 0)
        for eff in self.status_effects:
            if eff.name == STATUS_SHIELD:
                base += eff.power
        return base

    def get_magic_power(self):
        base = self.intelligence * 2
        if self.equipment["accessory"]:
            base += self.equipment["accessory"].get("magic", 0)
        return base

    def take_damage(self, amount):
        reduced = max(1, amount - self.get_defense() // 3)
        self.hp -= reduced
        self.total_damage_taken += reduced
        if self.hp <= 0:
            self.hp = 0
            self.deaths += 1
        return reduced

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def use_mp(self, cost):
        if self.mp >= cost:
            self.mp -= cost
            return True
        return False

    def restore_mp(self, amount):
        self.mp = min(self.max_mp, self.mp + amount)

    def update_hunger(self, dt=1):
        self.hunger_timer += HUNGER_RATE * dt
        if self.hunger_timer >= 1.0:
            self.hunger_timer = 0.0
            self.hunger = max(0, self.hunger - 1)
            if self.hunger <= HUNGER_DAMAGE_THRESHOLD:
                self.hp -= HUNGER_DAMAGE

    def eat(self, food_value):
        self.hunger = min(MAX_HUNGER, self.hunger + food_value)

    def tick_status_effects(self):
        messages = []
        remaining = []
        for eff in self.status_effects:
            if eff.name == STATUS_POISON:
                dmg = eff.power
                self.hp -= dmg
                messages.append(f"Poison deals {dmg} damage!")
            elif eff.name == STATUS_BURN:
                dmg = eff.power
                self.hp -= dmg
                messages.append(f"Burn deals {dmg} damage!")
            elif eff.name == STATUS_REGEN:
                heal = eff.power
                self.heal(heal)
                messages.append(f"Regen heals {heal} HP!")
            if eff.tick():
                remaining.append(eff)
            else:
                messages.append(f"{eff.name} wore off.")
        self.status_effects = remaining
        return messages

    def add_status(self, name, duration, power=1):
        for eff in self.status_effects:
            if eff.name == name:
                eff.duration = max(eff.duration, duration)
                eff.power = max(eff.power, power)
                return
        self.status_effects.append(StatusEffect(name, duration, power))

    def has_status(self, name):
        return any(e.name == name for e in self.status_effects)

    def add_item(self, item):
        if len(self.inventory) < self.max_inventory:
            self.inventory.append(item)
            self.items_found += 1
            return True
        return False

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False

    def equip_item(self, item):
        slot = item.get("slot")
        if slot and slot in self.equipment:
            old = self.equipment[slot]
            self.equipment[slot] = item
            if item in self.inventory:
                self.inventory.remove(item)
            if old:
                self.inventory.append(old)
            return old
        return None

    def draw_cards(self, count=None):
        if count is None:
            count = self.max_hand_size - len(self.hand)
        for _ in range(count):
            if not self.deck:
                if not self.discard:
                    break
                self.deck = self.discard[:]
                random.shuffle(self.deck)
                self.discard = []
            if self.deck:
                self.hand.append(self.deck.pop())

    def discard_hand(self):
        self.discard.extend(self.hand)
        self.hand = []

    def init_deck(self, card_db):
        cls = CLASSES[self.char_class]
        self.deck = []
        for card_name in cls["starting_cards"]:
            if card_name in card_db:
                self.deck.append(card_db[card_name].copy())
        self.deck.extend([card_db["Strike"].copy(), card_db["Defend"].copy()])
        random.shuffle(self.deck)

    def is_alive(self):
        return self.hp > 0

    def get_save_data(self):
        return {
            "name": self.name,
            "class": self.char_class,
            "level": self.level,
            "xp": self.xp,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "mp": self.mp,
            "max_mp": self.max_mp,
            "str": self.strength,
            "dex": self.dexterity,
            "int": self.intelligence,
            "lck": self.luck,
            "gold": self.gold,
            "hunger": self.hunger,
            "inventory": self.inventory,
            "equipment": self.equipment,
            "x": self.x,
            "y": self.y,
            "appearance": self.appearance,
            "reputation": self.reputation,
            "skills": self.skills,
            "monsters_killed": self.monsters_killed,
            "floors_explored": self.floors_explored,
            "completed_quests": self.completed_quests,
            "known_recipes": list(self.known_recipes),
        }

    def load_save_data(self, data):
        self.name = data["name"]
        self.char_class = data["class"]
        self.level = data["level"]
        self.xp = data["xp"]
        self.hp = data["hp"]
        self.max_hp = data["max_hp"]
        self.mp = data["mp"]
        self.max_mp = data["max_mp"]
        self.strength = data["str"]
        self.dexterity = data["dex"]
        self.intelligence = data["int"]
        self.luck = data["lck"]
        self.gold = data["gold"]
        self.hunger = data["hunger"]
        self.inventory = data["inventory"]
        self.equipment = data["equipment"]
        self.x = data["x"]
        self.y = data["y"]
        self.appearance = data.get("appearance", self.appearance)
        self.reputation = data.get("reputation", self.reputation)
        self.skills = data.get("skills", {})
        self.monsters_killed = data.get("monsters_killed", 0)
        self.floors_explored = data.get("floors_explored", 0)
        self.completed_quests = data.get("completed_quests", [])
        self.known_recipes = set(data.get("known_recipes", []))
