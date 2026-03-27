"""Card-based combat system with deck building mechanics."""

import random
from game.settings import *

CARD_DATABASE = {
    # === Basic Cards ===
    "Strike": {
        "name": "Strike",
        "type": "attack",
        "cost": 1,
        "damage": 8,
        "description": "Deal 8 damage.",
        "rarity": "common",
        "color": RED,
    },
    "Defend": {
        "name": "Defend",
        "type": "defense",
        "cost": 1,
        "block": 6,
        "description": "Gain 6 block.",
        "rarity": "common",
        "color": BLUE,
    },
    "Quick Step": {
        "name": "Quick Step",
        "type": "skill",
        "cost": 0,
        "description": "Draw 1 card. Gain 3 block.",
        "rarity": "common",
        "color": CYAN,
        "block": 3,
        "draw": 1,
    },

    # === Wanderer Cards ===
    "Versatile Strike": {
        "name": "Versatile Strike",
        "type": "attack",
        "cost": 1,
        "damage": 6,
        "block": 4,
        "description": "Deal 6 damage and gain 4 block.",
        "rarity": "uncommon",
        "color": ORANGE,
    },
    "Adapt": {
        "name": "Adapt",
        "type": "skill",
        "cost": 1,
        "description": "Draw 2 cards. Gain 1 action.",
        "rarity": "rare",
        "color": ORANGE,
        "draw": 2,
        "extra_actions": 1,
    },

    # === Arcanist Cards ===
    "Arcane Bolt": {
        "name": "Arcane Bolt",
        "type": "attack",
        "cost": 1,
        "damage": 12,
        "mp_cost": 5,
        "description": "Deal 12 magic damage. Costs 5 MP.",
        "rarity": "common",
        "color": PURPLE,
    },
    "Mana Shield": {
        "name": "Mana Shield",
        "type": "defense",
        "cost": 1,
        "block": 10,
        "mp_cost": 8,
        "description": "Gain 10 block. Costs 8 MP.",
        "rarity": "common",
        "color": PURPLE,
    },
    "Meditate": {
        "name": "Meditate",
        "type": "skill",
        "cost": 1,
        "description": "Restore 10 MP. Draw 1 card.",
        "rarity": "common",
        "color": PURPLE,
        "mp_restore": 10,
        "draw": 1,
    },
    "Chain Lightning": {
        "name": "Chain Lightning",
        "type": "attack",
        "cost": 2,
        "damage": 20,
        "mp_cost": 12,
        "description": "Deal 20 damage. Hits all enemies.",
        "rarity": "rare",
        "color": CYAN,
        "aoe": True,
    },
    "Meteor": {
        "name": "Meteor",
        "type": "attack",
        "cost": 3,
        "damage": 40,
        "mp_cost": 25,
        "description": "Deal 40 massive damage!",
        "rarity": "epic",
        "color": ORANGE,
    },

    # === Blade Dancer Cards ===
    "Slash": {
        "name": "Slash",
        "type": "attack",
        "cost": 1,
        "damage": 10,
        "description": "Deal 10 damage.",
        "rarity": "common",
        "color": CYAN,
    },
    "Parry": {
        "name": "Parry",
        "type": "defense",
        "cost": 1,
        "block": 8,
        "counter": 4,
        "description": "Gain 8 block. Counter 4 damage.",
        "rarity": "common",
        "color": CYAN,
    },
    "Dash Strike": {
        "name": "Dash Strike",
        "type": "attack",
        "cost": 1,
        "damage": 7,
        "description": "Deal 7 damage. Draw 1 card.",
        "rarity": "common",
        "color": CYAN,
        "draw": 1,
    },
    "Whirlwind": {
        "name": "Whirlwind",
        "type": "attack",
        "cost": 2,
        "damage": 6,
        "hits": 3,
        "description": "Hit 3 times for 6 damage each.",
        "rarity": "rare",
        "color": CYAN,
    },
    "Perfect Cut": {
        "name": "Perfect Cut",
        "type": "attack",
        "cost": 2,
        "damage": 25,
        "description": "Deal 25 damage. Ignores defense.",
        "rarity": "epic",
        "color": GOLD,
        "piercing": True,
    },

    # === Shadow Walker Cards ===
    "Backstab": {
        "name": "Backstab",
        "type": "attack",
        "cost": 1,
        "damage": 15,
        "description": "Deal 15 damage (first turn only).",
        "rarity": "common",
        "color": DARK_GRAY,
        "first_turn_only": True,
    },
    "Smoke Bomb": {
        "name": "Smoke Bomb",
        "type": "skill",
        "cost": 1,
        "description": "Gain 8 block. Enemy loses next attack.",
        "rarity": "common",
        "color": GRAY,
        "block": 8,
        "debuff": STATUS_BLIND,
        "debuff_duration": 1,
    },
    "Poison Blade": {
        "name": "Poison Blade",
        "type": "attack",
        "cost": 1,
        "damage": 5,
        "description": "Deal 5 damage. Apply 3 poison.",
        "rarity": "common",
        "color": GREEN,
        "status": STATUS_POISON,
        "status_duration": 3,
        "status_power": 3,
    },
    "Shadow Step": {
        "name": "Shadow Step",
        "type": "skill",
        "cost": 0,
        "description": "Draw 2 cards.",
        "rarity": "rare",
        "color": DARK_GRAY,
        "draw": 2,
    },
    "Assassinate": {
        "name": "Assassinate",
        "type": "attack",
        "cost": 3,
        "damage": 50,
        "description": "Deal 50 damage if enemy HP < 30%.",
        "rarity": "epic",
        "color": RED,
        "execute_threshold": 0.3,
    },

    # === Iron Guardian Cards ===
    "Shield Bash": {
        "name": "Shield Bash",
        "type": "attack",
        "cost": 1,
        "damage": 6,
        "block": 6,
        "description": "Deal 6 damage. Gain 6 block.",
        "rarity": "common",
        "color": LIGHT_GRAY,
    },
    "Fortify": {
        "name": "Fortify",
        "type": "defense",
        "cost": 1,
        "block": 12,
        "description": "Gain 12 block.",
        "rarity": "common",
        "color": LIGHT_GRAY,
    },
    "Heavy Strike": {
        "name": "Heavy Strike",
        "type": "attack",
        "cost": 2,
        "damage": 18,
        "description": "Deal 18 heavy damage.",
        "rarity": "common",
        "color": LIGHT_GRAY,
    },
    "Iron Wall": {
        "name": "Iron Wall",
        "type": "defense",
        "cost": 2,
        "block": 20,
        "description": "Gain 20 block. Can't attack this turn.",
        "rarity": "rare",
        "color": GRAY,
        "exhaust_attacks": True,
    },
    "Juggernaut": {
        "name": "Juggernaut",
        "type": "attack",
        "cost": 3,
        "damage": 35,
        "description": "Deal 35 damage. Stun enemy 1 turn.",
        "rarity": "epic",
        "color": GOLD,
        "status": STATUS_STUN,
        "status_duration": 1,
    },

    # === Universal Rare/Epic Cards ===
    "Healing Light": {
        "name": "Healing Light",
        "type": "skill",
        "cost": 2,
        "description": "Heal 15 HP.",
        "rarity": "rare",
        "color": PINK,
        "heal": 15,
    },
    "Power Surge": {
        "name": "Power Surge",
        "type": "skill",
        "cost": 1,
        "description": "Gain Strength Up for 3 turns.",
        "rarity": "rare",
        "color": RED,
        "self_buff": STATUS_STRENGTH_UP,
        "buff_duration": 3,
    },
    "Time Warp": {
        "name": "Time Warp",
        "type": "skill",
        "cost": 2,
        "description": "Gain 2 extra actions this turn.",
        "rarity": "epic",
        "color": GOLD,
        "extra_actions": 2,
    },
    "Soul Drain": {
        "name": "Soul Drain",
        "type": "attack",
        "cost": 2,
        "damage": 15,
        "description": "Deal 15 damage. Heal for damage dealt.",
        "rarity": "epic",
        "color": PURPLE,
        "lifesteal": True,
    },
}


def get_card(name):
    if name in CARD_DATABASE:
        return CARD_DATABASE[name].copy()
    return None


def get_random_card_reward(player_class, depth=1):
    """Get 3 random cards as a reward for the player to choose from."""
    class_cards = {
        "Wanderer": ["Versatile Strike", "Adapt", "Quick Step"],
        "Arcanist": ["Arcane Bolt", "Mana Shield", "Meditate", "Chain Lightning", "Meteor"],
        "Blade Dancer": ["Slash", "Parry", "Dash Strike", "Whirlwind", "Perfect Cut"],
        "Shadow Walker": ["Backstab", "Smoke Bomb", "Poison Blade", "Shadow Step", "Assassinate"],
        "Iron Guardian": ["Shield Bash", "Fortify", "Heavy Strike", "Iron Wall", "Juggernaut"],
    }

    universal = ["Healing Light", "Power Surge", "Time Warp", "Soul Drain",
                 "Strike", "Defend", "Quick Step"]
    pool = class_cards.get(player_class, []) + universal

    cards = []
    available = pool[:]
    for _ in range(3):
        if not available:
            break
        name = random.choice(available)
        available.remove(name)
        card = get_card(name)
        if card:
            cards.append(card)
    return cards


def calculate_card_damage(card, player, enemy=None):
    """Calculate actual damage of a card considering player stats and enemy state."""
    base = card.get("damage", 0)

    if card.get("mp_cost", 0) > 0:
        base += player.get_magic_power() // 3
    else:
        base += player.get_attack_power() // 4

    if card.get("piercing"):
        return base

    if card.get("execute_threshold") and enemy:
        if enemy.hp / enemy.max_hp > card["execute_threshold"]:
            base = base // 3

    hits = card.get("hits", 1)
    crit_chance = 0.05 + player.luck * 0.01
    total = 0
    for _ in range(hits):
        hit_dmg = base
        if random.random() < crit_chance:
            hit_dmg = int(hit_dmg * 1.8)
        total += hit_dmg

    return total


def apply_card_effects(card, player, enemy=None):
    """Apply a card's effects and return a list of result messages."""
    messages = []

    if card.get("mp_cost", 0) > 0:
        if not player.use_mp(card["mp_cost"]):
            return ["Not enough MP!"], False

    if card.get("mp_restore"):
        player.restore_mp(card["mp_restore"])
        messages.append(f"Restored {card['mp_restore']} MP!")

    damage_dealt = 0
    if card.get("damage") and enemy:
        damage_dealt = calculate_card_damage(card, player, enemy)
        actual = enemy.take_damage(damage_dealt)
        messages.append(f"{card['name']} deals {actual} damage!")
        player.total_damage_dealt += actual

        if card.get("lifesteal"):
            player.heal(actual)
            messages.append(f"Healed {actual} HP from life steal!")

    block = card.get("block", 0)
    if block > 0:
        player.add_status(STATUS_SHIELD, 1, block)
        messages.append(f"Gained {block} block!")

    if card.get("heal"):
        player.heal(card["heal"])
        messages.append(f"Healed {card['heal']} HP!")

    if card.get("draw"):
        player.draw_cards(card["draw"])
        messages.append(f"Drew {card['draw']} card(s)!")

    if card.get("status") and enemy:
        dur = card.get("status_duration", 2)
        pwr = card.get("status_power", 1)
        enemy.add_status(card["status"], dur, pwr)
        messages.append(f"Applied {card['status']} to {enemy.name}!")

    if card.get("debuff") and enemy:
        enemy.add_status(card["debuff"], card.get("debuff_duration", 1))
        messages.append(f"Applied {card['debuff']} to {enemy.name}!")

    if card.get("self_buff"):
        dur = card.get("buff_duration", 3)
        player.add_status(card["self_buff"], dur)
        messages.append(f"Gained {card['self_buff']}!")

    if card.get("counter") and enemy:
        messages.append(f"Counter ready: will deal {card['counter']} on next hit!")

    player.cards_played += 1
    return messages, True
