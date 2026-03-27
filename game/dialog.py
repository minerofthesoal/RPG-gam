"""Dialog and conversation system with branching choices."""

import random

DIALOGS = {
    # === Story Dialogs ===
    "elder_intro": {
        "speaker": "Village Elder",
        "portrait_color": (200, 200, 200),
        "pages": [
            {
                "text": "Ah, a traveler! You've arrived at a dire time.\nThe Shattered Realm grows darker each day.",
                "choices": None,
            },
            {
                "text": "Long ago, the Crystal of Eternity held our world together.\nBut it was shattered into five fragments, scattered across\nthe realms by the Void Empress.",
                "choices": None,
            },
            {
                "text": "Without the Crystal, reality itself unravels.\nMonsters pour from the rifts between worlds.\nWill you help us recover the fragments?",
                "choices": [
                    {"text": "I'll find the fragments!", "next": "elder_accept", "flag": "main_quest_accepted"},
                    {"text": "Tell me more first.", "next": "elder_lore"},
                    {"text": "That sounds dangerous...", "next": "elder_reluctant"},
                ],
            },
        ],
    },
    "elder_accept": {
        "speaker": "Village Elder",
        "portrait_color": (200, 200, 200),
        "pages": [
            {
                "text": "Brave soul! The first fragment lies deep within\nthe Whispering Woods, guarded by the Hollow King.\nTake this map -- it will guide your first steps.",
                "choices": None,
                "give_item": {"name": "Map Fragment", "type": "misc", "subtype": "quest",
                              "description": "Shows the way to the first fragment.", "price": 0},
                "set_flag": "has_map_fragment_1",
            },
            {
                "text": "Be wary of the shadows. They serve the Void Empress\nand will try to stop you at every turn.\nMay the light guide your path.",
                "choices": None,
                "start_quest": "find_first_fragment",
            },
        ],
    },
    "elder_lore": {
        "speaker": "Village Elder",
        "portrait_color": (200, 200, 200),
        "pages": [
            {
                "text": "The Crystal of Eternity was forged by the Ancients\nat the dawn of time. It maintains the barriers\nbetween the realms of existence.",
                "choices": None,
            },
            {
                "text": "The Void Empress seeks to merge all realms into\nthe Void -- a place of endless nothing.\nIf she succeeds, everything we know will cease to exist.",
                "choices": [
                    {"text": "I'll stop her!", "next": "elder_accept", "flag": "main_quest_accepted"},
                    {"text": "I need to think about it.", "next": None},
                ],
            },
        ],
    },
    "elder_reluctant": {
        "speaker": "Village Elder",
        "portrait_color": (200, 200, 200),
        "pages": [
            {
                "text": "I understand your hesitation. But consider this:\nif the Void Empress wins, there will be no safe\nplace left in any realm. Nowhere to run.",
                "choices": [
                    {"text": "You're right. I'll help.", "next": "elder_accept", "flag": "main_quest_accepted"},
                    {"text": "I'm not ready yet.", "next": None},
                ],
            },
        ],
    },

    # === NPC Dialogs ===
    "merchant_generic": {
        "speaker": "Traveling Merchant",
        "portrait_color": (255, 215, 0),
        "pages": [
            {
                "text": "Welcome, welcome! I have wares from across\nthe Shattered Realm. Take a look!\n[Press T to Trade]",
                "choices": [
                    {"text": "Show me your wares.", "action": "open_shop"},
                    {"text": "Any news from the road?", "next": "merchant_rumors"},
                    {"text": "Goodbye.", "next": None},
                ],
            },
        ],
    },
    "merchant_rumors": {
        "speaker": "Traveling Merchant",
        "portrait_color": (255, 215, 0),
        "pages": [
            {
                "text": None,  # Filled dynamically with random rumor
                "choices": [
                    {"text": "Interesting. Let me see your wares.", "action": "open_shop"},
                    {"text": "Thanks for the info.", "next": None},
                ],
            },
        ],
    },
    "blacksmith_generic": {
        "speaker": "Blacksmith",
        "portrait_color": (240, 150, 30),
        "pages": [
            {
                "text": "Need something forged or repaired?\nI work with the finest materials in the realm.",
                "choices": [
                    {"text": "Show me your weapons.", "action": "open_shop"},
                    {"text": "Can you upgrade my gear?", "next": "blacksmith_upgrade"},
                    {"text": "Maybe later.", "next": None},
                ],
            },
        ],
    },
    "blacksmith_upgrade": {
        "speaker": "Blacksmith",
        "portrait_color": (240, 150, 30),
        "pages": [
            {
                "text": "Upgrades cost gold and materials.\nBring me Crystal Shards and I can enhance\nyour equipment. 50 gold per upgrade.",
                "choices": [
                    {"text": "Upgrade my weapon.", "action": "upgrade_weapon"},
                    {"text": "Maybe later.", "next": None},
                ],
            },
        ],
    },
    "healer_generic": {
        "speaker": "Healer",
        "portrait_color": (255, 105, 180),
        "pages": [
            {
                "text": "You look weary, traveler. Let me tend\nto your wounds. Full healing for 30 gold.",
                "choices": [
                    {"text": "Heal me please. (30 gold)", "action": "full_heal", "cost": 30},
                    {"text": "Cure my ailments. (20 gold)", "action": "cure_status", "cost": 20},
                    {"text": "I'm fine, thanks.", "next": None},
                ],
            },
        ],
    },
    "stranger_hint": {
        "speaker": "Mysterious Stranger",
        "portrait_color": (160, 50, 200),
        "pages": [
            {
                "text": None,  # Dynamic hint
                "choices": [
                    {"text": "Thanks for the tip.", "next": None},
                    {"text": "Who are you?", "next": "stranger_identity"},
                ],
            },
        ],
    },
    "stranger_identity": {
        "speaker": "Mysterious Stranger",
        "portrait_color": (160, 50, 200),
        "pages": [
            {
                "text": "Who am I? Merely a shadow between worlds.\nI was once like you -- a seeker of fragments.\nBut the Void... it changes you.",
                "choices": [
                    {"text": "What happened to you?", "next": "stranger_backstory"},
                    {"text": "I should go.", "next": None},
                ],
            },
        ],
    },
    "stranger_backstory": {
        "speaker": "Mysterious Stranger",
        "portrait_color": (160, 50, 200),
        "pages": [
            {
                "text": "I found a fragment once. Held it in my hands.\nBut the Void Empress... she took it from me.\nTook part of my soul with it.\nDon't let her do the same to you.",
                "choices": None,
                "set_flag": "heard_stranger_story",
            },
        ],
    },
    "guard_generic": {
        "speaker": "Village Guard",
        "portrait_color": (192, 192, 192),
        "pages": [
            {
                "text": "Stay safe out there, traveler.\nThe roads aren't what they used to be.",
                "choices": [
                    {"text": "What's the situation?", "next": "guard_situation"},
                    {"text": "I can handle myself.", "next": None},
                ],
            },
        ],
    },
    "guard_situation": {
        "speaker": "Village Guard",
        "portrait_color": (192, 192, 192),
        "pages": [
            {
                "text": "Monsters have been pouring from the rifts.\nWe've lost contact with the outposts.\nIf you're heading out, be prepared for anything.",
                "choices": None,
            },
        ],
    },
    "scholar_lore": {
        "speaker": "Scholar",
        "portrait_color": (50, 200, 220),
        "pages": [
            {
                "text": "Ah, a fellow seeker of knowledge!\nI've been studying the Crystal fragments.\nEach one resonates with a different element.",
                "choices": [
                    {"text": "Tell me about the elements.", "next": "scholar_elements"},
                    {"text": "How do I find them?", "next": "scholar_locations"},
                    {"text": "Fascinating. Goodbye.", "next": None},
                ],
            },
        ],
    },
    "scholar_elements": {
        "speaker": "Scholar",
        "portrait_color": (50, 200, 220),
        "pages": [
            {
                "text": "The five fragments correspond to:\n  Fire - in the Ember Peaks\n  Ice - in the Frozen Reach\n  Earth - in the Crystal Depths\n  Shadow - in the Ancient Ruins\n  Life - hidden in the Whispering Woods",
                "choices": None,
                "set_flag": "knows_fragment_locations",
            },
        ],
    },
    "scholar_locations": {
        "speaker": "Scholar",
        "portrait_color": (50, 200, 220),
        "pages": [
            {
                "text": "Each fragment is guarded by a powerful boss.\nYou'll need to delve deep -- usually around\nfloor 3 of each region. Look for the stairs down.",
                "choices": None,
            },
        ],
    },
    "tavern_keeper": {
        "speaker": "Tavern Keeper",
        "portrait_color": (139, 90, 43),
        "pages": [
            {
                "text": "Pull up a chair! What'll it be?\nFood restores your hunger, and a warm meal\ndoes wonders for the spirit.",
                "choices": [
                    {"text": "I'd like to buy food.", "action": "open_shop"},
                    {"text": "Rest for the night. (20 gold)", "action": "rest", "cost": 20},
                    {"text": "Any rumors?", "next": "merchant_rumors"},
                    {"text": "Just passing through.", "next": None},
                ],
            },
        ],
    },

    # === Boss pre-fight dialogs ===
    "boss_hollow_king": {
        "speaker": "The Hollow King",
        "portrait_color": (255, 215, 0),
        "pages": [
            {
                "text": "You dare enter my domain?\nI was king of these woods long before\nthe Crystal shattered. This fragment is MINE.",
                "choices": [
                    {"text": "Hand it over peacefully.", "next": "hollow_king_refuse"},
                    {"text": "Then I'll take it by force!", "next": None, "flag": "fought_hollow_king"},
                ],
            },
        ],
    },
    "hollow_king_refuse": {
        "speaker": "The Hollow King",
        "portrait_color": (255, 215, 0),
        "pages": [
            {
                "text": "FOOL! The fragment's power sustains me!\nWithout it, I would crumble to dust.\nYou'll have to pry it from my cold, dead hands!",
                "choices": None,
                "flag": "fought_hollow_king",
            },
        ],
    },
}

RUMORS = [
    "I heard there's a hidden shrine in the Frozen Reach\nthat grants incredible power to those who pray there.",
    "They say the Shadow Syndicate has a secret entrance\nto the Crystal Depths. Look for a cracked wall.",
    "A merchant from the east told me about a legendary\nweapon sealed in the deepest floor of the Ember Peaks.",
    "The Void Empress's power grows stronger at night.\nBe extra careful when traveling after dark.",
    "I found a strange recipe: combine two Crystal Shards\nwith a Soul Gem and something amazing happens!",
    "There's an old hermit in the Murky Fens who knows\nthe location of every treasure chest in the realm.",
    "Watch out for Mimics! They disguise themselves as\ntreasure chests. If a chest attacks you, that's a Mimic.",
    "The Forest Wardens will reward you handsomely if\nyou clear out the monsters near their outposts.",
    "I've heard that eating Mystery Mushrooms can have\nunpredictable effects. Some good, some... not so good.",
    "The Ancient Ruins hold secrets of the old civilization.\nLook for hidden passages behind crumbling walls.",
]

HINTS = [
    "The fragments pulse with energy when you're close.\nFollow the light to find what you seek.",
    "Not all who wander the Shattered Realm are enemies.\nSome have been lost between worlds, like me.",
    "The Void Empress fears the united Crystal above all.\nGather all five fragments to challenge her.",
    "Each boss grows stronger the longer you wait.\nStrike swiftly, before the Void corrupts them further.",
    "There are cards of incredible power hidden in\nthe deepest dungeons. Seek them out.",
    "Your deck is your life. Choose your cards wisely\nafter each battle. Quality over quantity.",
    "The shrines scattered across the realm can grant\nblessings -- but some demand a price.",
]


class DialogSystem:
    """Manages dialog display and player choices."""

    def __init__(self):
        self.active = False
        self.current_dialog_id = None
        self.current_page = 0
        self.dialog_data = None
        self.selected_choice = 0
        self.results = []  # Actions/flags triggered
        self.story_flags = set()

    def start_dialog(self, dialog_id, story_flags=None):
        if dialog_id not in DIALOGS:
            return False

        self.active = True
        self.current_dialog_id = dialog_id
        self.current_page = 0
        self.dialog_data = DIALOGS[dialog_id]
        self.selected_choice = 0
        self.results = []

        if story_flags:
            self.story_flags = story_flags

        page = self.dialog_data["pages"][0]
        if page["text"] is None:
            if "rumor" in dialog_id or dialog_id == "merchant_rumors":
                page["text"] = random.choice(RUMORS)
            elif "hint" in dialog_id or dialog_id == "stranger_hint":
                page = self.dialog_data["pages"][0]
                page["text"] = random.choice(HINTS)

        return True

    def advance(self):
        if not self.active:
            return None

        page = self.dialog_data["pages"][self.current_page]

        if page.get("set_flag"):
            self.results.append(("set_flag", page["set_flag"]))
        if page.get("give_item"):
            self.results.append(("give_item", page["give_item"]))
        if page.get("start_quest"):
            self.results.append(("start_quest", page["start_quest"]))

        choices = page.get("choices")
        if choices:
            chosen = choices[self.selected_choice]
            if chosen.get("flag"):
                self.results.append(("set_flag", chosen["flag"]))
            if chosen.get("action"):
                self.results.append(("action", chosen["action"], chosen.get("cost", 0)))

            next_dialog = chosen.get("next")
            if next_dialog:
                return self.start_dialog(next_dialog, self.story_flags)
            else:
                self.close()
                return None
        else:
            self.current_page += 1
            if self.current_page >= len(self.dialog_data["pages"]):
                self.close()
                return None
            # Check dynamic text for next page
            next_page = self.dialog_data["pages"][self.current_page]
            if next_page["text"] is None:
                next_page["text"] = random.choice(RUMORS)
            self.selected_choice = 0
            return True

    def select_up(self):
        self.selected_choice = max(0, self.selected_choice - 1)

    def select_down(self):
        page = self.dialog_data["pages"][self.current_page]
        choices = page.get("choices", [])
        if choices:
            self.selected_choice = min(len(choices) - 1, self.selected_choice + 1)

    def close(self):
        self.active = False
        self.current_dialog_id = None
        self.dialog_data = None

    def get_display_info(self):
        if not self.active:
            return None

        page = self.dialog_data["pages"][self.current_page]
        return {
            "speaker": self.dialog_data["speaker"],
            "portrait_color": self.dialog_data["portrait_color"],
            "text": page["text"],
            "choices": page.get("choices"),
            "selected": self.selected_choice,
            "page": self.current_page + 1,
            "total_pages": len(self.dialog_data["pages"]),
        }

    def get_and_clear_results(self):
        results = self.results[:]
        self.results = []
        return results
