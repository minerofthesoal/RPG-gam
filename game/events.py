"""Random event system for world exploration."""

import random
from game.settings import *


EVENT_POOL = [
    # === Positive Events ===
    {
        "id": "found_treasure",
        "title": "Hidden Treasure!",
        "text": "You stumble upon a hidden cache of\ngold coins buried beneath a loose stone!",
        "type": "positive",
        "choices": [
            {"text": "Take the gold!", "effect": "gold", "value": (20, 50)},
        ],
    },
    {
        "id": "healing_spring",
        "title": "Healing Spring",
        "text": "You discover a spring of crystal-clear water\nthat glows with a soft, warm light.\nDrinking from it fills you with vitality.",
        "type": "positive",
        "choices": [
            {"text": "Drink deeply.", "effect": "heal", "value": (30, 60)},
            {"text": "Fill a bottle.", "effect": "item", "value": "Health Potion"},
        ],
    },
    {
        "id": "wandering_merchant",
        "title": "Wandering Peddler",
        "text": "A cheerful peddler waves you down.\n'Special deal, just for you! Half price\non this fine potion!'",
        "type": "positive",
        "choices": [
            {"text": "Buy the potion. (15 gold)", "effect": "buy_item", "value": "Greater Health Potion", "cost": 15},
            {"text": "No thanks.", "effect": None},
        ],
    },
    {
        "id": "ancient_altar",
        "title": "Ancient Altar",
        "text": "An altar to a forgotten god stands before you.\nIncense still burns, filling the air with\na calming fragrance.",
        "type": "positive",
        "choices": [
            {"text": "Pray for strength.", "effect": "buff_str", "value": 2},
            {"text": "Pray for wisdom.", "effect": "buff_int", "value": 2},
            {"text": "Pray for luck.", "effect": "buff_lck", "value": 2},
            {"text": "Leave it alone.", "effect": None},
        ],
    },
    {
        "id": "fairy_ring",
        "title": "Fairy Ring",
        "text": "A circle of glowing mushrooms pulses\nwith magical energy. Stepping inside\nmakes you feel lighter.",
        "type": "positive",
        "choices": [
            {"text": "Step inside the ring.", "effect": "full_restore"},
            {"text": "Observe from afar.", "effect": "xp", "value": 15},
        ],
    },
    {
        "id": "lost_adventurer",
        "title": "Lost Adventurer",
        "text": "A wounded adventurer stumbles toward you.\n'Please... help me... I can reward you...'",
        "type": "positive",
        "choices": [
            {"text": "Help them.", "effect": "reputation", "value": ("Merchants Guild", 5),
             "bonus": ("gold", (30, 60))},
            {"text": "Take their stuff.", "effect": "item_random", "reputation_loss": ("Merchants Guild", -3)},
            {"text": "Ignore them.", "effect": None},
        ],
    },
    {
        "id": "starfall",
        "title": "Starfall",
        "text": "A shooting star crashes nearby!\nIts remains glow with otherworldly energy.",
        "type": "positive",
        "choices": [
            {"text": "Collect the star fragment.", "effect": "item", "value": "Crystal Shard"},
            {"text": "Absorb its energy.", "effect": "xp", "value": (30, 60)},
        ],
    },

    # === Negative Events ===
    {
        "id": "trap",
        "title": "It's a Trap!",
        "text": "The ground gives way beneath you!\nYou fall into a spike pit!",
        "type": "negative",
        "choices": [
            {"text": "Brace for impact!", "effect": "damage", "value": (10, 25)},
        ],
        "dex_check": 12,
        "success_text": "Your quick reflexes save you!\nYou leap to safety just in time.",
    },
    {
        "id": "poison_gas",
        "title": "Poison Gas!",
        "text": "A noxious cloud of green gas erupts\nfrom a crack in the ground!",
        "type": "negative",
        "choices": [
            {"text": "Hold your breath and run!", "effect": "status", "value": (STATUS_POISON, 3, 2)},
        ],
        "dex_check": 10,
        "success_text": "You dodge the gas cloud!",
    },
    {
        "id": "cursed_chest",
        "title": "Cursed Chest",
        "text": "You open a treasure chest... but a dark\nenergy bursts forth! The chest was cursed!",
        "type": "negative",
        "choices": [
            {"text": "Endure the curse.", "effect": "damage", "value": (15, 30),
             "bonus": ("gold", (20, 40))},
        ],
    },
    {
        "id": "thief",
        "title": "Pickpocket!",
        "text": "A swift shadow brushes past you.\nYou check your pockets... some gold is missing!",
        "type": "negative",
        "choices": [
            {"text": "Chase them!", "effect": "gold_loss", "value": (10, 25),
             "dex_check": 14, "success": "gold", "success_value": (15, 30)},
            {"text": "Let them go.", "effect": "gold_loss", "value": (10, 25)},
        ],
    },

    # === Neutral/Choice Events ===
    {
        "id": "mysterious_portal",
        "title": "Mysterious Portal",
        "text": "A shimmering portal hovers in the air.\nThrough it, you glimpse another world.\nDo you dare to step through?",
        "type": "neutral",
        "choices": [
            {"text": "Step through!", "effect": "teleport_deeper"},
            {"text": "Too risky.", "effect": None},
        ],
    },
    {
        "id": "gambling_imp",
        "title": "Gambling Imp",
        "text": "A tiny imp appears with a deck of cards.\n'Care for a wager? 30 gold says you\ncan't beat me in a game of chance!'",
        "type": "neutral",
        "choices": [
            {"text": "Accept the wager! (30 gold)", "effect": "gamble", "cost": 30, "win_mult": 3},
            {"text": "Double or nothing! (60 gold)", "effect": "gamble", "cost": 60, "win_mult": 3},
            {"text": "No gambling for me.", "effect": None},
        ],
    },
    {
        "id": "shrine_of_sacrifice",
        "title": "Shrine of Sacrifice",
        "text": "A dark shrine demands an offering.\n'Give of yourself, and receive power\nbeyond mortal comprehension.'",
        "type": "neutral",
        "choices": [
            {"text": "Sacrifice HP. (-20 Max HP, +5 STR)", "effect": "sacrifice_hp", "value": (20, 5)},
            {"text": "Sacrifice MP. (-15 Max MP, +5 INT)", "effect": "sacrifice_mp", "value": (15, 5)},
            {"text": "Refuse.", "effect": None},
        ],
    },
    {
        "id": "abandoned_camp",
        "title": "Abandoned Camp",
        "text": "You find an abandoned campsite.\nThe fire is still warm. Whoever was here\nleft in a hurry. Their supplies remain.",
        "type": "neutral",
        "choices": [
            {"text": "Search the camp.", "effect": "item_random"},
            {"text": "Rest by the fire.", "effect": "rest", "value": (20, 30)},
            {"text": "Move on.", "effect": None},
        ],
    },
    {
        "id": "strange_fruit",
        "title": "Strange Fruit",
        "text": "A tree bearing luminous fruit stands alone.\nThe fruit pulses with an inner glow.\nIt could be beneficial... or dangerous.",
        "type": "neutral",
        "choices": [
            {"text": "Eat the fruit.", "effect": "random_fruit"},
            {"text": "Take it for later.", "effect": "item", "value": "Mystery Mushroom"},
            {"text": "Leave it.", "effect": None},
        ],
    },
    {
        "id": "echo_chamber",
        "title": "Echo Chamber",
        "text": "You enter a cavern that echoes with whispers.\nThe voices seem to speak of hidden knowledge.",
        "type": "neutral",
        "choices": [
            {"text": "Listen carefully.", "effect": "xp", "value": (20, 40)},
            {"text": "Shout into the void.", "effect": "attract_enemies"},
            {"text": "Leave quietly.", "effect": None},
        ],
    },
    {
        "id": "companion_encounter",
        "title": "A Friendly Face",
        "text": "A small creature approaches you cautiously.\nIt seems lost and afraid. It looks at you\nwith hopeful eyes.",
        "type": "neutral",
        "choices": [
            {"text": "Take it as a companion.", "effect": "companion",
             "value": None},  # Random companion
            {"text": "Feed it and send it on its way.", "effect": "xp", "value": 10},
            {"text": "Shoo it away.", "effect": None},
        ],
    },
]


class EventSystem:
    def __init__(self):
        self.active = False
        self.current_event = None
        self.selected_choice = 0
        self.result_text = None
        self.results = []
        self.event_cooldown = 0
        self.events_seen = set()

    def check_for_event(self, player, floor, steps_taken):
        if self.event_cooldown > 0:
            self.event_cooldown -= 1
            return False

        chance = 0.03 + (steps_taken % 30) * 0.002
        if floor.biome == BIOME_RUINS:
            chance += 0.02
        if random.random() > chance:
            return False

        available = [e for e in EVENT_POOL if e["id"] not in self.events_seen or random.random() < 0.3]
        if not available:
            available = EVENT_POOL[:]

        event = random.choice(available)
        self.trigger_event(event)
        return True

    def trigger_event(self, event):
        self.active = True
        self.current_event = event.copy()
        self.selected_choice = 0
        self.result_text = None
        self.results = []
        self.events_seen.add(event["id"])
        self.event_cooldown = random.randint(15, 30)

    def select_up(self):
        self.selected_choice = max(0, self.selected_choice - 1)

    def select_down(self):
        if self.current_event:
            choices = self.current_event.get("choices", [])
            self.selected_choice = min(len(choices) - 1, self.selected_choice + 1)

    def resolve_choice(self, player):
        if not self.active or not self.current_event:
            return []

        if self.result_text:
            self.close()
            return self.results

        choices = self.current_event.get("choices", [])
        if not choices:
            self.close()
            return []

        choice = choices[self.selected_choice]
        effect = choice.get("effect")
        self.results = []

        dex_check = choice.get("dex_check") or self.current_event.get("dex_check")
        if dex_check and player.dexterity >= dex_check:
            self.result_text = self.current_event.get("success_text", "You avoided the danger!")
            if choice.get("success"):
                self._apply_effect(choice["success"], choice.get("success_value"), player)
            return self.results

        if effect is None:
            self.close()
            return []

        self._apply_effect(effect, choice.get("value"), player, choice)
        cost = choice.get("cost", 0)
        if cost > 0:
            if player.gold >= cost:
                player.gold -= cost
            else:
                self.result_text = "You don't have enough gold!"
                self.results = []
                return self.results

        if choice.get("bonus"):
            bonus_type, bonus_val = choice["bonus"]
            self._apply_effect(bonus_type, bonus_val, player)

        if choice.get("reputation_loss"):
            faction, amount = choice["reputation_loss"]
            player.reputation[faction] = player.reputation.get(faction, 0) + amount

        return self.results

    def _apply_effect(self, effect, value, player, choice=None):
        if effect == "gold":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            self.result_text = f"You found {amount} gold!"
            self.results.append(("gold", amount))

        elif effect == "heal":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            self.result_text = f"Healed {amount} HP!"
            self.results.append(("heal", amount))

        elif effect == "damage":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            self.result_text = f"You took {amount} damage!"
            self.results.append(("damage", amount))

        elif effect == "xp":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            self.result_text = f"Gained {amount} XP!"
            self.results.append(("xp", amount))

        elif effect == "item":
            self.result_text = f"Obtained {value}!"
            self.results.append(("item", value))

        elif effect == "item_random":
            self.result_text = "Found some supplies!"
            self.results.append(("item_random", None))

        elif effect == "buy_item":
            self.result_text = f"Purchased {value}!"
            self.results.append(("item", value))

        elif effect == "gold_loss":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            amount = min(amount, player.gold)
            self.result_text = f"Lost {amount} gold!"
            self.results.append(("gold", -amount))

        elif effect == "status":
            status, dur, pwr = value
            self.result_text = f"Afflicted with {status}!"
            self.results.append(("status", status, dur, pwr))

        elif effect == "full_restore":
            self.result_text = "Fully restored!"
            self.results.append(("full_restore", None))

        elif effect == "buff_str":
            self.result_text = f"Strength increased by {value}!"
            self.results.append(("buff_stat", "strength", value))

        elif effect == "buff_int":
            self.result_text = f"Intelligence increased by {value}!"
            self.results.append(("buff_stat", "intelligence", value))

        elif effect == "buff_lck":
            self.result_text = f"Luck increased by {value}!"
            self.results.append(("buff_stat", "luck", value))

        elif effect == "gamble":
            cost = choice.get("cost", 30) if choice else 30
            win_mult = choice.get("win_mult", 2) if choice else 2
            if random.random() < 0.4 + player.luck * 0.02:
                winnings = cost * win_mult
                self.result_text = f"You won {winnings} gold!"
                self.results.append(("gold", winnings))
            else:
                self.result_text = f"You lost {cost} gold!"

        elif effect == "sacrifice_hp":
            hp_loss, str_gain = value
            self.result_text = f"Sacrificed {hp_loss} Max HP, gained {str_gain} STR!"
            self.results.append(("sacrifice_hp", hp_loss, str_gain))

        elif effect == "sacrifice_mp":
            mp_loss, int_gain = value
            self.result_text = f"Sacrificed {mp_loss} Max MP, gained {int_gain} INT!"
            self.results.append(("sacrifice_mp", mp_loss, int_gain))

        elif effect == "rest":
            amount = random.randint(*value) if isinstance(value, tuple) else value
            self.result_text = f"Rested and healed {amount} HP!"
            self.results.append(("heal", amount))

        elif effect == "teleport_deeper":
            self.result_text = "The portal whisks you deeper!"
            self.results.append(("teleport_deeper", None))

        elif effect == "companion":
            self.result_text = "You gained a companion!"
            self.results.append(("companion", None))

        elif effect == "random_fruit":
            outcomes = [
                ("heal", 50, "The fruit heals you!"),
                ("damage", 20, "The fruit was poisonous!"),
                ("buff_stat", ("strength", 1), "You feel stronger!"),
                ("buff_stat", ("luck", 2), "You feel luckier!"),
                ("full_restore", None, "You feel amazing!"),
            ]
            outcome = random.choice(outcomes)
            self.result_text = outcome[2]
            self.results.append((outcome[0], outcome[1]))

        elif effect == "attract_enemies":
            self.result_text = "Your shout attracts nearby monsters!"
            self.results.append(("attract_enemies", None))

        elif effect == "reputation":
            faction, amount = value
            self.result_text = f"Reputation with {faction} increased!"
            self.results.append(("reputation", faction, amount))

        if not self.result_text:
            self.result_text = "Nothing happened."

    def close(self):
        self.active = False
        self.current_event = None
        self.result_text = None

    def get_display_info(self):
        if not self.active:
            return None
        return {
            "title": self.current_event["title"],
            "text": self.current_event["text"] if not self.result_text else self.result_text,
            "choices": self.current_event.get("choices") if not self.result_text else [{"text": "Continue"}],
            "selected": self.selected_choice if not self.result_text else 0,
            "type": self.current_event["type"],
            "showing_result": self.result_text is not None,
        }
