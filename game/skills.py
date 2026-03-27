"""Skill tree system with unlockable abilities."""

from game.settings import *

SKILL_TREES = {
    "Combat": {
        "color": RED,
        "skills": {
            "Power Strike": {
                "description": "+20% melee damage",
                "cost": 1,
                "effect": ("damage_mult", 1.2),
                "requires": [],
            },
            "Critical Eye": {
                "description": "+10% critical hit chance",
                "cost": 1,
                "effect": ("crit_chance", 0.10),
                "requires": [],
            },
            "Berserker": {
                "description": "+30% damage when HP < 30%",
                "cost": 2,
                "effect": ("berserker", 1.3),
                "requires": ["Power Strike"],
            },
            "Double Strike": {
                "description": "Basic attacks hit twice",
                "cost": 2,
                "effect": ("double_strike", True),
                "requires": ["Power Strike"],
            },
            "Lethal Blow": {
                "description": "Crits deal 3x damage instead of 1.8x",
                "cost": 3,
                "effect": ("crit_mult", 3.0),
                "requires": ["Critical Eye", "Berserker"],
            },
        },
    },
    "Magic": {
        "color": PURPLE,
        "skills": {
            "Mana Flow": {
                "description": "+20% max MP",
                "cost": 1,
                "effect": ("mp_mult", 1.2),
                "requires": [],
            },
            "Spell Efficiency": {
                "description": "Spells cost 20% less MP",
                "cost": 1,
                "effect": ("mp_cost_mult", 0.8),
                "requires": [],
            },
            "Arcane Mastery": {
                "description": "+30% magic damage",
                "cost": 2,
                "effect": ("magic_mult", 1.3),
                "requires": ["Mana Flow"],
            },
            "Meditation": {
                "description": "Regenerate 2 MP per turn",
                "cost": 2,
                "effect": ("mp_regen", 2),
                "requires": ["Spell Efficiency"],
            },
            "Void Touch": {
                "description": "Magic attacks drain enemy MP",
                "cost": 3,
                "effect": ("mana_drain", True),
                "requires": ["Arcane Mastery", "Meditation"],
            },
        },
    },
    "Survival": {
        "color": GREEN,
        "skills": {
            "Tough Skin": {
                "description": "+15% max HP",
                "cost": 1,
                "effect": ("hp_mult", 1.15),
                "requires": [],
            },
            "Iron Stomach": {
                "description": "Hunger decreases 50% slower",
                "cost": 1,
                "effect": ("hunger_mult", 0.5),
                "requires": [],
            },
            "Quick Recovery": {
                "description": "Heal 3 HP per floor transition",
                "cost": 1,
                "effect": ("floor_heal", 3),
                "requires": [],
            },
            "Poison Resist": {
                "description": "50% chance to resist poison",
                "cost": 2,
                "effect": ("poison_resist", 0.5),
                "requires": ["Tough Skin"],
            },
            "Undying": {
                "description": "Survive a killing blow once per floor (1 HP)",
                "cost": 3,
                "effect": ("undying", True),
                "requires": ["Tough Skin", "Quick Recovery"],
            },
        },
    },
    "Luck": {
        "color": GOLD,
        "skills": {
            "Treasure Sense": {
                "description": "+25% gold from all sources",
                "cost": 1,
                "effect": ("gold_mult", 1.25),
                "requires": [],
            },
            "Lucky Find": {
                "description": "Higher chance for rare item drops",
                "cost": 1,
                "effect": ("rarity_boost", 0.1),
                "requires": [],
            },
            "Escape Artist": {
                "description": "+30% flee success rate",
                "cost": 1,
                "effect": ("flee_bonus", 0.3),
                "requires": [],
            },
            "Card Shark": {
                "description": "Draw 1 extra card per turn",
                "cost": 2,
                "effect": ("extra_draw", 1),
                "requires": ["Lucky Find"],
            },
            "Fortune's Favor": {
                "description": "10% chance to find double loot",
                "cost": 3,
                "effect": ("double_loot", 0.1),
                "requires": ["Treasure Sense", "Card Shark"],
            },
        },
    },
}


class SkillSystem:
    def __init__(self):
        self.unlocked = {}
        self.active_effects = {}

    def can_unlock(self, tree_name, skill_name, skill_points):
        if tree_name not in SKILL_TREES:
            return False
        tree = SKILL_TREES[tree_name]
        if skill_name not in tree["skills"]:
            return False

        skill = tree["skills"][skill_name]
        if skill_name in self.unlocked:
            return False
        if skill_points < skill["cost"]:
            return False

        for req in skill["requires"]:
            if req not in self.unlocked:
                return False

        return True

    def unlock(self, tree_name, skill_name):
        tree = SKILL_TREES[tree_name]
        skill = tree["skills"][skill_name]
        self.unlocked[skill_name] = {
            "tree": tree_name,
            "effect": skill["effect"],
        }
        effect_type, effect_val = skill["effect"]
        self.active_effects[effect_type] = effect_val
        return skill["cost"]

    def has_skill(self, skill_name):
        return skill_name in self.unlocked

    def get_effect(self, effect_type, default=None):
        return self.active_effects.get(effect_type, default)

    def apply_passive_effects(self, player):
        if self.get_effect("hp_mult"):
            player.max_hp = int(player.max_hp * self.get_effect("hp_mult"))
        if self.get_effect("mp_mult"):
            player.max_mp = int(player.max_mp * self.get_effect("mp_mult"))
        if self.get_effect("extra_draw"):
            player.max_hand_size += self.get_effect("extra_draw")

    def get_display_data(self, skill_points):
        data = {}
        for tree_name, tree in SKILL_TREES.items():
            skills = []
            for skill_name, skill in tree["skills"].items():
                skills.append({
                    "name": skill_name,
                    "description": skill["description"],
                    "cost": skill["cost"],
                    "unlocked": skill_name in self.unlocked,
                    "available": self.can_unlock(tree_name, skill_name, skill_points),
                    "requires": skill["requires"],
                })
            data[tree_name] = {
                "color": tree["color"],
                "skills": skills,
            }
        return data
