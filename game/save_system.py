"""Save and load game state."""

import json
import os
import time

SAVE_DIR = os.path.join(os.path.expanduser("~"), ".shattered_realm_saves")


def ensure_save_dir():
    os.makedirs(SAVE_DIR, exist_ok=True)


def get_save_slots():
    ensure_save_dir()
    saves = []
    for f in sorted(os.listdir(SAVE_DIR)):
        if f.endswith(".json"):
            path = os.path.join(SAVE_DIR, f)
            try:
                with open(path, "r") as fh:
                    data = json.load(fh)
                saves.append({
                    "filename": f,
                    "name": data.get("player", {}).get("name", "Unknown"),
                    "level": data.get("player", {}).get("level", 1),
                    "class": data.get("player", {}).get("class", "Unknown"),
                    "depth": data.get("world", {}).get("depth", 0),
                    "timestamp": data.get("timestamp", 0),
                })
            except (json.JSONDecodeError, KeyError):
                pass
    return saves


def save_game(player, world, story_manager, skill_system, slot_name=None):
    ensure_save_dir()
    if slot_name is None:
        slot_name = f"save_{player.name.lower().replace(' ', '_')}_{int(time.time())}"

    data = {
        "version": "1.0.0",
        "timestamp": time.time(),
        "player": player.get_save_data(),
        "world": {
            "seed": world.seed,
            "depth": world.current_depth,
            "day_tick": world.day_tick,
            "day_count": world.day_count,
            "weather": world.weather,
            "flags": list(world.story_flags),
        },
        "story": {
            "chapter": story_manager.current_chapter_index,
            "flags": list(story_manager.flags),
            "completed_quests": story_manager.completed_quests,
            "shown_intros": list(story_manager.shown_chapter_intros),
            "kill_tracker": story_manager.kill_tracker,
        },
        "skills": {
            "unlocked": skill_system.unlocked,
            "effects": {k: (v if not isinstance(v, bool) else int(v))
                        for k, v in skill_system.active_effects.items()},
        },
    }

    filepath = os.path.join(SAVE_DIR, f"{slot_name}.json")
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

    return filepath


def load_game(filename):
    filepath = os.path.join(SAVE_DIR, filename)
    if not os.path.exists(filepath):
        return None

    with open(filepath, "r") as f:
        data = json.load(f)

    return data


def delete_save(filename):
    filepath = os.path.join(SAVE_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
