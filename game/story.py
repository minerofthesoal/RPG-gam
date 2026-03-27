"""Story progression and quest system."""

import random
from game.settings import *


class Quest:
    def __init__(self, quest_id, title, description, quest_type="main",
                 objectives=None, rewards=None):
        self.quest_id = quest_id
        self.title = title
        self.description = description
        self.quest_type = quest_type  # "main", "side", "bounty"
        self.objectives = objectives or []
        self.rewards = rewards or {}
        self.completed = False
        self.progress = {}

    def check_completion(self, player, world):
        for obj in self.objectives:
            key = obj["id"]
            if obj["type"] == "kill":
                current = self.progress.get(key, 0)
                if current < obj["count"]:
                    return False
            elif obj["type"] == "collect":
                count = sum(1 for i in player.inventory if i.get("name") == obj["item"])
                if count < obj["count"]:
                    return False
            elif obj["type"] == "reach_floor":
                if world.current_depth < obj["floor"]:
                    return False
            elif obj["type"] == "flag":
                if obj["flag"] not in world.story_flags:
                    return False
        return True

    def get_progress_text(self, player, world):
        lines = []
        for obj in self.objectives:
            key = obj["id"]
            if obj["type"] == "kill":
                current = self.progress.get(key, 0)
                lines.append(f"  Defeat {obj.get('target', 'enemies')}: {current}/{obj['count']}")
            elif obj["type"] == "collect":
                count = sum(1 for i in player.inventory if i.get("name") == obj["item"])
                lines.append(f"  Collect {obj['item']}: {count}/{obj['count']}")
            elif obj["type"] == "reach_floor":
                lines.append(f"  Reach floor {obj['floor']}: {'Done' if world.current_depth >= obj['floor'] else 'Not yet'}")
            elif obj["type"] == "flag":
                done = obj["flag"] in world.story_flags
                lines.append(f"  {obj.get('desc', obj['flag'])}: {'Done' if done else 'Not yet'}")
        return "\n".join(lines)


QUEST_DATABASE = {
    "find_first_fragment": Quest(
        "find_first_fragment",
        "The First Fragment",
        "Find the Crystal Fragment hidden deep\nin the Whispering Woods.",
        "main",
        objectives=[
            {"id": "reach", "type": "reach_floor", "floor": 3},
            {"id": "boss", "type": "flag", "flag": "defeated_hollow_king",
             "desc": "Defeat the Hollow King"},
        ],
        rewards={"xp": 200, "gold": 100, "item": "Crystal Shard"},
    ),
    "monster_hunt": Quest(
        "monster_hunt",
        "Monster Bounty",
        "The village needs help clearing monsters\nfrom the surrounding areas.",
        "bounty",
        objectives=[
            {"id": "kills", "type": "kill", "target": "any", "count": 10},
        ],
        rewards={"xp": 80, "gold": 60},
    ),
    "crystal_collector": Quest(
        "crystal_collector",
        "Crystal Collector",
        "Gather Crystal Shards for the Scholar's\nresearch into the Crystal of Eternity.",
        "side",
        objectives=[
            {"id": "crystals", "type": "collect", "item": "Crystal Shard", "count": 3},
        ],
        rewards={"xp": 120, "gold": 80, "item": "Soul Gem"},
    ),
    "explore_depths": Quest(
        "explore_depths",
        "Into the Depths",
        "Explore deeper into the dungeon to discover\nwhat lies below.",
        "side",
        objectives=[
            {"id": "depth", "type": "reach_floor", "floor": 5},
        ],
        rewards={"xp": 150, "gold": 100},
    ),
    "shadow_syndicate": Quest(
        "shadow_syndicate",
        "Shadow Dealings",
        "The Shadow Syndicate wants you to retrieve\na stolen artifact from the Crystal Depths.",
        "side",
        objectives=[
            {"id": "artifact", "type": "collect", "item": "Ancient Coin", "count": 3},
            {"id": "depth", "type": "reach_floor", "floor": 4},
        ],
        rewards={"xp": 180, "gold": 150, "reputation": ("Shadow Syndicate", 10)},
    ),
    "foragers_task": Quest(
        "foragers_task",
        "The Forager's Task",
        "Collect rare mushrooms and herbs from\nthe Murky Fens for the healer.",
        "side",
        objectives=[
            {"id": "shrooms", "type": "collect", "item": "Mystery Mushroom", "count": 3},
        ],
        rewards={"xp": 60, "gold": 40, "item": "Greater Health Potion"},
    ),
}

# Main story chapters
STORY_CHAPTERS = [
    {
        "id": "prologue",
        "title": "Prologue: The Shattering",
        "intro_text": (
            "You awaken in a strange land, with no memory\n"
            "of how you arrived. The sky above is fractured,\n"
            "cracks of void-darkness splitting the heavens.\n\n"
            "A village lies ahead. Perhaps someone there\n"
            "can explain what has happened to the world."
        ),
        "required_flags": set(),
        "completion_flag": "main_quest_accepted",
    },
    {
        "id": "chapter_1",
        "title": "Chapter 1: The First Fragment",
        "intro_text": (
            "Armed with knowledge from the Village Elder,\n"
            "you set out to find the first Crystal Fragment.\n"
            "The Whispering Woods await, dark and foreboding.\n\n"
            "The Hollow King guards the fragment jealously.\n"
            "You must grow stronger to face him."
        ),
        "required_flags": {"main_quest_accepted"},
        "completion_flag": "defeated_hollow_king",
    },
    {
        "id": "chapter_2",
        "title": "Chapter 2: Echoes of the Void",
        "intro_text": (
            "With one fragment recovered, you feel the\n"
            "Crystal's pull toward the next piece.\n"
            "But the Void Empress has taken notice.\n\n"
            "Her minions grow bolder, and the rifts\n"
            "between worlds grow wider..."
        ),
        "required_flags": {"defeated_hollow_king"},
        "completion_flag": "defeated_voidmother",
    },
    {
        "id": "chapter_3",
        "title": "Chapter 3: The Iron Fortress",
        "intro_text": (
            "Two fragments glow in your possession.\n"
            "The third lies within the Iron Fortress,\n"
            "guarded by the Iron Colossus -- a war machine\n"
            "from a forgotten age, reawakened by the Void."
        ),
        "required_flags": {"defeated_voidmother"},
        "completion_flag": "defeated_iron_colossus",
    },
    {
        "id": "chapter_4",
        "title": "Chapter 4: Dragon's Flame",
        "intro_text": (
            "Three fragments pulse with reunited energy.\n"
            "The fourth rests in the heart of the Ember Peaks,\n"
            "where the ancient Ember Wyrm slumbers.\n\n"
            "The mountain's fury may prove your greatest test."
        ),
        "required_flags": {"defeated_iron_colossus"},
        "completion_flag": "defeated_ember_wyrm",
    },
    {
        "id": "finale",
        "title": "Finale: The Void Empress",
        "intro_text": (
            "Four fragments burn with brilliant light.\n"
            "The fifth and final piece calls to you\n"
            "from the Void itself. The Empress awaits.\n\n"
            "This is it. The fate of all realms\n"
            "rests in your hands."
        ),
        "required_flags": {"defeated_ember_wyrm"},
        "completion_flag": "defeated_void_empress",
    },
]


class StoryManager:
    def __init__(self):
        self.current_chapter_index = 0
        self.flags = set()
        self.active_quests = []
        self.completed_quests = []
        self.shown_chapter_intros = set()
        self.kill_tracker = {}
        self.pending_intro = None

    def update(self, player, world):
        world.story_flags = self.flags

        for quest in self.active_quests[:]:
            if quest.check_completion(player, world):
                quest.completed = True
                self.completed_quests.append(quest.quest_id)
                self.active_quests.remove(quest)
                self._apply_rewards(quest, player)

        if self.current_chapter_index < len(STORY_CHAPTERS):
            chapter = STORY_CHAPTERS[self.current_chapter_index]
            if chapter["required_flags"].issubset(self.flags):
                if chapter["id"] not in self.shown_chapter_intros:
                    self.shown_chapter_intros.add(chapter["id"])
                    self.pending_intro = chapter
            if chapter["completion_flag"] in self.flags:
                self.current_chapter_index += 1

    def get_pending_intro(self):
        intro = self.pending_intro
        self.pending_intro = None
        return intro

    def record_kill(self, enemy_name):
        self.kill_tracker[enemy_name] = self.kill_tracker.get(enemy_name, 0) + 1
        self.kill_tracker["any"] = self.kill_tracker.get("any", 0) + 1
        for quest in self.active_quests:
            for obj in quest.objectives:
                if obj["type"] == "kill":
                    target = obj.get("target", "any")
                    if target == "any" or target == enemy_name:
                        quest.progress[obj["id"]] = quest.progress.get(obj["id"], 0) + 1

    def start_quest(self, quest_id):
        if quest_id in QUEST_DATABASE and quest_id not in self.completed_quests:
            if not any(q.quest_id == quest_id for q in self.active_quests):
                quest = Quest(
                    QUEST_DATABASE[quest_id].quest_id,
                    QUEST_DATABASE[quest_id].title,
                    QUEST_DATABASE[quest_id].description,
                    QUEST_DATABASE[quest_id].quest_type,
                    QUEST_DATABASE[quest_id].objectives[:],
                    QUEST_DATABASE[quest_id].rewards.copy(),
                )
                self.active_quests.append(quest)
                return quest
        return None

    def set_flag(self, flag):
        self.flags.add(flag)

    def has_flag(self, flag):
        return flag in self.flags

    def _apply_rewards(self, quest, player):
        rewards = quest.rewards
        if "xp" in rewards:
            player.gain_xp(rewards["xp"])
        if "gold" in rewards:
            player.gold += rewards["gold"]
        if "item" in rewards:
            from game.inventory import generate_item
            for ptype in [*POTION_TYPES_NAMES, "misc"]:
                pass
            item_name = rewards["item"]
            item = {"name": item_name, "type": "misc", "subtype": "quest",
                    "description": f"Quest reward: {item_name}", "price": 50}
            player.add_item(item)
        if "reputation" in rewards:
            faction, amount = rewards["reputation"]
            player.reputation[faction] = player.reputation.get(faction, 0) + amount

    def get_current_chapter(self):
        if self.current_chapter_index < len(STORY_CHAPTERS):
            return STORY_CHAPTERS[self.current_chapter_index]
        return {"title": "Epilogue: A New Dawn", "id": "epilogue"}

    def generate_bounty_quest(self, depth):
        targets = ["Slime", "Goblin", "Skeleton", "Wolf", "Spider", "Dark Mage"]
        target = random.choice(targets)
        count = random.randint(3, 8)
        quest = Quest(
            f"bounty_{target}_{random.randint(0,9999)}",
            f"Hunt: {target}s",
            f"Defeat {count} {target}s for a reward.",
            "bounty",
            objectives=[
                {"id": "kills", "type": "kill", "target": target, "count": count},
            ],
            rewards={"xp": count * 15, "gold": count * 10},
        )
        return quest


# Avoid circular import issue
POTION_TYPES_NAMES = ["potion"]
