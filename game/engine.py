"""Main game engine - ties all systems together."""

import pygame
import sys
import random
from game.settings import *
from game.world import World
from game.player import Player
from game.tilemap import TileRenderer
from game.ui import UI
from game.combat import CombatState
from game.cards import CARD_DATABASE
from game.entities import populate_floor, create_companion, create_enemy
from game.dialog import DialogSystem
from game.events import EventSystem
from game.story import StoryManager
from game.skills import SkillSystem, SKILL_TREES
from game.inventory import (
    generate_item, CRAFTING_RECIPES, can_craft, craft_item,
    RARITY_COLORS,
)
from game.save_system import save_game, load_game, get_save_slots


# Game states
STATE_TITLE = "title"
STATE_CLASS_SELECT = "class_select"
STATE_PLAYING = "playing"
STATE_COMBAT = "combat"
STATE_INVENTORY = "inventory"
STATE_SHOP = "shop"
STATE_SKILLS = "skills"
STATE_QUESTS = "quests"
STATE_CRAFTING = "crafting"
STATE_PAUSED = "paused"
STATE_DIALOG = "dialog"
STATE_EVENT = "event"
STATE_CHAPTER_INTRO = "chapter_intro"
STATE_GAME_OVER = "game_over"
STATE_LOAD = "load_game"


class Engine:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # Systems
        self.ui = UI(self.screen)
        self.tile_renderer = TileRenderer(self.screen)
        self.dialog_system = DialogSystem()
        self.event_system = EventSystem()
        self.story_manager = StoryManager()
        self.skill_system = SkillSystem()

        # State
        self.state = STATE_TITLE
        self.player = None
        self.world = None
        self.combat = None

        # Menu tracking
        self.menu_selection = 0
        self.inv_selection = 0
        self.shop_items = []
        self.skill_tree_sel = 0
        self.skill_sel = 0
        self.quest_sel = 0
        self.craft_sel = 0
        self.class_sel = 0
        self.load_sel = 0
        self.pause_sel = 0

        # Gameplay
        self.steps_taken = 0
        self.messages = []
        self.pending_chapter = None
        self.key_repeat_timer = {}

    # ── Main loop ──────────────────────────────────────────────

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            self._handle_events()
            self._update()
            self._render()
        pygame.quit()
        sys.exit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_key(event.key)

    # ── Update logic ───────────────────────────────────────────

    def _update(self):
        if self.state == STATE_PLAYING and self.player and self.world:
            self.story_manager.update(self.player, self.world)
            ch = self.story_manager.get_pending_intro()
            if ch:
                self.pending_chapter = ch
                self.state = STATE_CHAPTER_INTRO

    # ── Render ─────────────────────────────────────────────────

    def _render(self):
        if self.state == STATE_TITLE:
            items = ["New Game", "Load Game", "Quit"]
            self.ui.draw_title_screen(items, self.menu_selection)

        elif self.state == STATE_LOAD:
            self._render_load_screen()

        elif self.state == STATE_CLASS_SELECT:
            self.ui.draw_class_select(CLASSES, self.class_sel)

        elif self.state == STATE_PLAYING:
            self._render_world()

        elif self.state == STATE_COMBAT:
            if self.combat:
                self.ui.draw_combat_screen(self.combat.get_display_info())

        elif self.state == STATE_INVENTORY:
            self.ui.draw_inventory(self.player, self.inv_selection)

        elif self.state == STATE_SHOP:
            self.ui.draw_shop(self.shop_items, self.player.gold, self.inv_selection)

        elif self.state == STATE_SKILLS:
            data = self.skill_system.get_display_data(self.player.skill_tree_points)
            self.ui.draw_skill_tree(data, self.player.skill_tree_points,
                                     self.skill_tree_sel, self.skill_sel)

        elif self.state == STATE_QUESTS:
            self.ui.draw_quest_log(self.story_manager.active_quests,
                                    self.story_manager.completed_quests,
                                    self.quest_sel, self.player, self.world)

        elif self.state == STATE_CRAFTING:
            self.ui.draw_crafting(CRAFTING_RECIPES, self.player.inventory, self.craft_sel)

        elif self.state == STATE_PAUSED:
            self._render_world()
            items = ["Resume", "Save Game", "Quit to Title"]
            self.ui.draw_pause_menu(items, self.pause_sel)

        elif self.state == STATE_DIALOG:
            self._render_world()
            self.ui.draw_dialog(self.dialog_system.get_display_info())

        elif self.state == STATE_EVENT:
            self._render_world()
            self.ui.draw_event(self.event_system.get_display_info())

        elif self.state == STATE_CHAPTER_INTRO:
            self._render_world()
            if self.pending_chapter:
                self.ui.draw_chapter_intro(self.pending_chapter)

        elif self.state == STATE_GAME_OVER:
            self.ui.draw_game_over(self.player)

        pygame.display.flip()

    def _render_world(self):
        self.screen.fill(BLACK)
        floor = self.world.current_floor()
        ambient = self.world.get_ambient_light()
        self.tile_renderer.camera.update(self.player.x, self.player.y)
        self.tile_renderer.render_floor(floor, ambient)
        self.tile_renderer.render_items_on_ground(
            floor.items_on_ground, self.ui.font_small, floor)
        for entity in floor.entities:
            self.tile_renderer.render_entity(entity, self.ui.font_med, floor)
        self.tile_renderer.render_player(self.player, self.ui.font_med)
        self.tile_renderer.render_particles(self.ui.font_small)
        self.tile_renderer.render_minimap(floor, self.player, self.screen,
                                           SCREEN_WIDTH - 160, 10)
        self.ui.draw_hud(self.player, self.world)

    def _render_load_screen(self):
        self.screen.fill(UI_BG)
        self.ui.draw_text("Load Game", SCREEN_WIDTH // 2, 30, GOLD,
                           self.ui.font_large, center=True)
        saves = get_save_slots()
        if not saves:
            self.ui.draw_text("No saves found.", SCREEN_WIDTH // 2,
                               SCREEN_HEIGHT // 2, UI_TEXT_DIM,
                               self.ui.font_med, center=True)
        else:
            sy = 80
            for i, s in enumerate(saves):
                is_sel = i == self.load_sel
                color = GOLD if is_sel else UI_TEXT_DIM
                prefix = "> " if is_sel else "  "
                self.ui.draw_text(
                    f"{prefix}{s['name']} Lv.{s['level']} {s['class']} (Floor {s['depth']})",
                    60, sy, color, self.ui.font_med)
                sy += 30
        self.ui.draw_text("W/S:Select  Space:Load  Esc:Back",
                           SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30,
                           UI_TEXT_DIM, self.ui.font_small, center=True)

    # ── Key handling ───────────────────────────────────────────

    def _handle_key(self, key):
        if self.state == STATE_TITLE:
            self._key_title(key)
        elif self.state == STATE_LOAD:
            self._key_load(key)
        elif self.state == STATE_CLASS_SELECT:
            self._key_class_select(key)
        elif self.state == STATE_PLAYING:
            self._key_playing(key)
        elif self.state == STATE_COMBAT:
            self._key_combat(key)
        elif self.state == STATE_INVENTORY:
            self._key_inventory(key)
        elif self.state == STATE_SHOP:
            self._key_shop(key)
        elif self.state == STATE_SKILLS:
            self._key_skills(key)
        elif self.state == STATE_QUESTS:
            self._key_quests(key)
        elif self.state == STATE_CRAFTING:
            self._key_crafting(key)
        elif self.state == STATE_PAUSED:
            self._key_paused(key)
        elif self.state == STATE_DIALOG:
            self._key_dialog(key)
        elif self.state == STATE_EVENT:
            self._key_event(key)
        elif self.state == STATE_CHAPTER_INTRO:
            self.state = STATE_PLAYING
        elif self.state == STATE_GAME_OVER:
            self._key_game_over(key)

    def _key_title(self, key):
        if key in (pygame.K_w, pygame.K_UP):
            self.menu_selection = max(0, self.menu_selection - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.menu_selection = min(2, self.menu_selection + 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.menu_selection == 0:
                self.class_sel = 0
                self.state = STATE_CLASS_SELECT
            elif self.menu_selection == 1:
                self.load_sel = 0
                self.state = STATE_LOAD
            elif self.menu_selection == 2:
                self.running = False

    def _key_load(self, key):
        saves = get_save_slots()
        if key == pygame.K_ESCAPE:
            self.state = STATE_TITLE
        elif key in (pygame.K_w, pygame.K_UP):
            self.load_sel = max(0, self.load_sel - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.load_sel = min(len(saves) - 1, self.load_sel + 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and saves:
            data = load_game(saves[self.load_sel]["filename"])
            if data:
                self._load_from_data(data)

    def _key_class_select(self, key):
        class_names = list(CLASSES.keys())
        if key in (pygame.K_a, pygame.K_LEFT):
            self.class_sel = max(0, self.class_sel - 1)
        elif key in (pygame.K_d, pygame.K_RIGHT):
            self.class_sel = min(len(class_names) - 1, self.class_sel + 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self._start_new_game(class_names[self.class_sel])
        elif key == pygame.K_ESCAPE:
            self.state = STATE_TITLE

    def _key_playing(self, key):
        dx, dy = 0, 0
        if key in (pygame.K_w, pygame.K_UP):
            dy = -1
        elif key in (pygame.K_s, pygame.K_DOWN):
            dy = 1
        elif key in (pygame.K_a, pygame.K_LEFT):
            dx = -1
        elif key in (pygame.K_d, pygame.K_RIGHT):
            dx = 1
        elif key == pygame.K_e:
            self._interact()
            return
        elif key == pygame.K_i:
            self.inv_selection = 0
            self.state = STATE_INVENTORY
            return
        elif key == pygame.K_k:
            self.skill_tree_sel = 0
            self.skill_sel = 0
            self.state = STATE_SKILLS
            return
        elif key == pygame.K_q:
            self.quest_sel = 0
            self.state = STATE_QUESTS
            return
        elif key == pygame.K_c:
            self.craft_sel = 0
            self.state = STATE_CRAFTING
            return
        elif key == pygame.K_ESCAPE:
            self.pause_sel = 0
            self.state = STATE_PAUSED
            return
        elif key == pygame.K_PERIOD:
            # Wait a turn
            self._advance_turn()
            return
        else:
            return

        if dx != 0 or dy != 0:
            self._move_player(dx, dy)

    def _key_combat(self, key):
        if not self.combat:
            return
        action = None
        if key in (pygame.K_a, pygame.K_LEFT):
            action = "card_left"
        elif key in (pygame.K_d, pygame.K_RIGHT):
            action = "card_right"
        elif key == pygame.K_SPACE:
            action = "play_card"
        elif key == pygame.K_f:
            action = "attack"
        elif key == pygame.K_g:
            action = "defend"
        elif key == pygame.K_r:
            action = "use_item"
        elif key == pygame.K_x:
            action = "flee"
        elif key == pygame.K_RETURN:
            action = "end_turn"
        elif key == pygame.K_s and self.combat.get_display_info()["phase"] == "reward":
            action = "skip"

        if action:
            continues = self.combat.handle_action(action)
            if not continues:
                self._end_combat()

    def _key_inventory(self, key):
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_w, pygame.K_UP):
            self.inv_selection = max(0, self.inv_selection - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.inv_selection = min(len(self.player.inventory) - 1, self.inv_selection + 1)
        elif key == pygame.K_e:
            self._use_inventory_item()
        elif key == pygame.K_d:
            if self.player.inventory and self.inv_selection < len(self.player.inventory):
                self.player.inventory.pop(self.inv_selection)
                if self.inv_selection >= len(self.player.inventory) and self.inv_selection > 0:
                    self.inv_selection -= 1

    def _key_shop(self, key):
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_w, pygame.K_UP):
            self.inv_selection = max(0, self.inv_selection - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.inv_selection = min(len(self.shop_items) - 1, self.inv_selection + 1)
        elif key == pygame.K_e:
            self._buy_shop_item()

    def _key_skills(self, key):
        tree_names = list(SKILL_TREES.keys())
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_a, pygame.K_LEFT):
            self.skill_tree_sel = max(0, self.skill_tree_sel - 1)
            self.skill_sel = 0
        elif key in (pygame.K_d, pygame.K_RIGHT):
            self.skill_tree_sel = min(len(tree_names) - 1, self.skill_tree_sel + 1)
            self.skill_sel = 0
        elif key in (pygame.K_w, pygame.K_UP):
            self.skill_sel = max(0, self.skill_sel - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            tree = SKILL_TREES[tree_names[self.skill_tree_sel]]
            self.skill_sel = min(len(tree["skills"]) - 1, self.skill_sel + 1)
        elif key == pygame.K_SPACE:
            self._unlock_skill()

    def _key_quests(self, key):
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_w, pygame.K_UP):
            self.quest_sel = max(0, self.quest_sel - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            total = len(self.story_manager.active_quests) + len(self.story_manager.completed_quests)
            self.quest_sel = min(total - 1, self.quest_sel + 1)

    def _key_crafting(self, key):
        recipes = list(CRAFTING_RECIPES.keys())
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_w, pygame.K_UP):
            self.craft_sel = max(0, self.craft_sel - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.craft_sel = min(len(recipes) - 1, self.craft_sel + 1)
        elif key == pygame.K_SPACE:
            self._do_craft()

    def _key_paused(self, key):
        if key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING
        elif key in (pygame.K_w, pygame.K_UP):
            self.pause_sel = max(0, self.pause_sel - 1)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.pause_sel = min(2, self.pause_sel + 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.pause_sel == 0:
                self.state = STATE_PLAYING
            elif self.pause_sel == 1:
                save_game(self.player, self.world, self.story_manager, self.skill_system)
                self.messages.append("Game saved!")
                self.state = STATE_PLAYING
            elif self.pause_sel == 2:
                self.state = STATE_TITLE
                self.menu_selection = 0

    def _key_dialog(self, key):
        if key in (pygame.K_w, pygame.K_UP):
            self.dialog_system.select_up()
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.dialog_system.select_down()
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.dialog_system.advance()
            if not self.dialog_system.active:
                self._process_dialog_results()
                self.state = STATE_PLAYING

    def _key_event(self, key):
        if key in (pygame.K_w, pygame.K_UP):
            self.event_system.select_up()
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.event_system.select_down()
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            results = self.event_system.resolve_choice(self.player)
            if not self.event_system.active:
                self._process_event_results(results)
                self.state = STATE_PLAYING

    def _key_game_over(self, key):
        if key == pygame.K_r:
            self.class_sel = 0
            self.state = STATE_CLASS_SELECT
        elif key == pygame.K_q:
            self.state = STATE_TITLE
            self.menu_selection = 0

    # ── Game logic ─────────────────────────────────────────────

    def _start_new_game(self, char_class):
        self.player = Player("Hero", char_class)
        self.player.init_deck(CARD_DATABASE)
        self.world = World()
        self.story_manager = StoryManager()
        self.skill_system = SkillSystem()
        self.event_system = EventSystem()
        self.steps_taken = 0

        # Start in village
        self.world.current_depth = -1
        floor = self.world.current_floor()
        self.player.x, self.player.y = floor.spawn_point
        populate_floor(floor, 0)
        floor.compute_fov(self.player.x, self.player.y, 8)

        # Start initial quests
        self.story_manager.start_quest("monster_hunt")
        self.state = STATE_PLAYING

    def _move_player(self, dx, dy):
        nx = self.player.x + dx
        ny = self.player.y + dy
        floor = self.world.current_floor()

        # Check for entity collision
        for entity in floor.entities:
            if entity.x == nx and entity.y == ny and entity.alive:
                if entity.entity_type in ("enemy", "boss"):
                    self._start_combat(entity)
                    return
                elif entity.entity_type == "npc":
                    self._talk_to_npc(entity)
                    return

        if not floor.is_walkable(nx, ny):
            return

        self.player.x = nx
        self.player.y = ny
        self.steps_taken += 1

        # FOV
        floor.compute_fov(self.player.x, self.player.y, 8)

        # Pick up items
        self._check_ground_items(floor)

        # Special tiles
        self._check_special_tiles(floor)

        # Hunger
        self.player.update_hunger()

        # Advance time
        self.world.advance_time(1)

        # Entity AI
        self._tick_entities(floor)

        # Random events
        if self.event_system.check_for_event(self.player, floor, self.steps_taken):
            self.state = STATE_EVENT

        # Check death
        if not self.player.is_alive():
            self.state = STATE_GAME_OVER

    def _advance_turn(self):
        """Wait in place for one turn."""
        floor = self.world.current_floor()
        self.player.update_hunger()
        self.world.advance_time(1)
        self._tick_entities(floor)
        if not self.player.is_alive():
            self.state = STATE_GAME_OVER

    def _interact(self):
        floor = self.world.current_floor()
        # Check adjacent tiles for entities
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = self.player.x + dx, self.player.y + dy
            for entity in floor.entities:
                if entity.x == nx and entity.y == ny and entity.alive:
                    if entity.entity_type == "npc":
                        self._talk_to_npc(entity)
                        return

        # Check current tile for stairs
        tile = floor.tiles[self.player.y][self.player.x]
        if tile == TILE_STAIRS_DOWN:
            self._go_deeper()
        elif tile == TILE_STAIRS_UP:
            self._go_up()
        elif tile == TILE_CHEST:
            self._open_chest()
        elif tile == TILE_SHRINE:
            self._use_shrine()

    def _go_deeper(self):
        self.world.current_depth += 1
        floor = self.world.current_floor()
        if not floor.rooms:
            floor.generate()
        populate_floor(floor, max(1, self.world.current_depth))
        self.player.x, self.player.y = floor.spawn_point
        floor.compute_fov(self.player.x, self.player.y, 8)
        self.player.floors_explored += 1

    def _go_up(self):
        if self.world.current_depth > -1:
            self.world.current_depth -= 1
            floor = self.world.current_floor()
            if floor.stairs_down:
                self.player.x, self.player.y = floor.stairs_down
            else:
                self.player.x, self.player.y = floor.spawn_point
            floor.compute_fov(self.player.x, self.player.y, 8)

    def _open_chest(self):
        floor = self.world.current_floor()
        item = generate_item("random", max(1, self.world.current_depth))
        if self.player.add_item(item):
            self.tile_renderer.add_floating_text(
                f"Found {item['name']}!", self.player.x, self.player.y, GOLD)
        else:
            self.tile_renderer.add_floating_text("Inventory full!", self.player.x, self.player.y, RED)
            return
        floor.tiles[self.player.y][self.player.x] = TILE_STONE_FLOOR

    def _use_shrine(self):
        self.player.heal(self.player.max_hp // 3)
        self.player.restore_mp(self.player.max_mp // 3)
        self.tile_renderer.add_floating_text("Shrine heals you!", self.player.x, self.player.y, PINK)
        self.tile_renderer.add_particle(self.player.x, self.player.y, PINK, 10)
        floor = self.world.current_floor()
        floor.tiles[self.player.y][self.player.x] = TILE_STONE_FLOOR

    def _start_combat(self, enemy):
        self.player.discard_hand()
        random.shuffle(self.player.deck)
        self.combat = CombatState(self.player, enemy)
        self.state = STATE_COMBAT

    def _end_combat(self):
        if self.combat.victory:
            self.story_manager.record_kill(self.combat.enemy.name)
            floor = self.world.current_floor()
            if self.combat.enemy in floor.entities:
                floor.entities.remove(self.combat.enemy)
            self.tile_renderer.add_particle(
                self.combat.enemy.x, self.combat.enemy.y, self.combat.enemy.color, 15)
        elif not self.combat.fled and not self.player.is_alive():
            self.combat = None
            self.state = STATE_GAME_OVER
            return
        self.combat = None
        self.state = STATE_PLAYING

    def _talk_to_npc(self, entity):
        if entity.dialog_id:
            if self.dialog_system.start_dialog(entity.dialog_id, self.story_manager.flags):
                self.state = STATE_DIALOG

    def _tick_entities(self, floor):
        for entity in floor.entities:
            if not entity.alive or entity.entity_type == "npc":
                continue
            action, dx, dy = entity.get_ai_action(self.player.x, self.player.y, floor)
            if action == "move":
                blocked = any(e.x == entity.x + dx and e.y == entity.y + dy
                              and e.alive and e is not entity for e in floor.entities)
                if not blocked and not (entity.x + dx == self.player.x and entity.y + dy == self.player.y):
                    entity.x += dx
                    entity.y += dy
            elif action == "attack":
                self._start_combat(entity)

    def _check_ground_items(self, floor):
        for item in floor.items_on_ground[:]:
            if item.get("x") == self.player.x and item.get("y") == self.player.y:
                if self.player.add_item(item):
                    floor.items_on_ground.remove(item)
                    self.tile_renderer.add_floating_text(
                        f"Picked up {item['name']}", self.player.x, self.player.y, GOLD)

    def _check_special_tiles(self, floor):
        tile = floor.tiles[self.player.y][self.player.x]
        if tile == TILE_LAVA:
            self.player.hp -= 5
            self.tile_renderer.add_floating_text("-5 HP (lava)", self.player.x, self.player.y, RED)
        elif tile == TILE_ICE:
            # Slide on ice
            pass

    def _use_inventory_item(self):
        if not self.player.inventory or self.inv_selection >= len(self.player.inventory):
            return
        item = self.player.inventory[self.inv_selection]
        itype = item.get("type", "")

        if itype == "potion":
            self.player.inventory.pop(self.inv_selection)
            if item.get("subtype") == "heal":
                self.player.heal(item["value"])
            elif item.get("subtype") == "mana":
                self.player.restore_mp(item["value"])
            elif item.get("subtype") == "buff":
                status = item.get("status")
                if status:
                    self.player.add_status(status, item.get("duration", 5), item.get("power", 1))
            elif item.get("subtype") == "cure":
                cures = item.get("cures")
                if cures:
                    self.player.status_effects = [e for e in self.player.status_effects if e.name != cures]
        elif itype == "food":
            self.player.inventory.pop(self.inv_selection)
            self.player.eat(item.get("hunger", 20))
            if item.get("name") == "Mystery Mushroom":
                effect = random.choice(["heal", "damage", "buff"])
                if effect == "heal":
                    self.player.heal(30)
                elif effect == "damage":
                    self.player.hp -= 10
                elif effect == "buff":
                    self.player.add_status(STATUS_STRENGTH_UP, 10)
        elif itype == "equipment":
            self.player.equip_item(item)
        elif itype == "scroll":
            self.player.inventory.pop(self.inv_selection)
            self._use_scroll(item)

        if self.inv_selection >= len(self.player.inventory) and self.inv_selection > 0:
            self.inv_selection -= 1

    def _use_scroll(self, scroll):
        subtype = scroll.get("subtype", "")
        if subtype == "damage":
            # Damages nearest enemy (or saved for combat)
            self.tile_renderer.add_floating_text("Fireball!", self.player.x, self.player.y, ORANGE)
            floor = self.world.current_floor()
            for e in floor.entities:
                if e.entity_type in ("enemy", "boss") and e.alive:
                    dist = abs(e.x - self.player.x) + abs(e.y - self.player.y)
                    if dist <= 5:
                        e.take_damage(scroll.get("value", 30))
                        break
        elif subtype == "teleport":
            floor = self.world.current_floor()
            for _ in range(100):
                x = random.randint(1, floor.width - 2)
                y = random.randint(1, floor.height - 2)
                if floor.is_walkable(x, y):
                    self.player.x, self.player.y = x, y
                    floor.compute_fov(self.player.x, self.player.y, 8)
                    break
        elif subtype == "map":
            floor = self.world.current_floor()
            for y in range(floor.height):
                for x in range(floor.width):
                    floor.explored[y][x] = True

    def _buy_shop_item(self):
        if not self.shop_items or self.inv_selection >= len(self.shop_items):
            return
        item = self.shop_items[self.inv_selection]
        price = item.get("price", 0)
        if self.player.gold >= price:
            if self.player.add_item(item):
                self.player.gold -= price
                self.shop_items.pop(self.inv_selection)
                if self.inv_selection >= len(self.shop_items) and self.inv_selection > 0:
                    self.inv_selection -= 1

    def _do_craft(self):
        recipes = list(CRAFTING_RECIPES.keys())
        if self.craft_sel >= len(recipes):
            return
        recipe_name = recipes[self.craft_sel]
        result, new_inv = craft_item(recipe_name, self.player.inventory, max(1, self.world.current_depth))
        if result:
            self.player.inventory = new_inv
            self.player.add_item(result)

    def _unlock_skill(self):
        tree_names = list(SKILL_TREES.keys())
        if self.skill_tree_sel >= len(tree_names):
            return
        tree_name = tree_names[self.skill_tree_sel]
        skill_names = list(SKILL_TREES[tree_name]["skills"].keys())
        if self.skill_sel >= len(skill_names):
            return
        skill_name = skill_names[self.skill_sel]
        if self.skill_system.can_unlock(tree_name, skill_name, self.player.skill_tree_points):
            cost = self.skill_system.unlock(tree_name, skill_name)
            self.player.skill_tree_points -= cost
            self.skill_system.apply_passive_effects(self.player)

    def _process_dialog_results(self):
        results = self.dialog_system.get_and_clear_results()
        for result in results:
            if result[0] == "set_flag":
                self.story_manager.set_flag(result[1])
            elif result[0] == "give_item":
                self.player.add_item(result[1])
            elif result[0] == "start_quest":
                self.story_manager.start_quest(result[1])
            elif result[0] == "action":
                action = result[1]
                cost = result[2] if len(result) > 2 else 0
                if action == "open_shop":
                    # Find the NPC we were talking to and open shop
                    floor = self.world.current_floor()
                    for e in floor.entities:
                        if e.entity_type == "npc" and e.shop_inventory:
                            self.shop_items = e.shop_inventory
                            self.inv_selection = 0
                            self.state = STATE_SHOP
                            return
                elif action == "full_heal":
                    if self.player.gold >= cost:
                        self.player.gold -= cost
                        self.player.hp = self.player.max_hp
                        self.player.mp = self.player.max_mp
                elif action == "cure_status":
                    if self.player.gold >= cost:
                        self.player.gold -= cost
                        self.player.status_effects = []
                elif action == "rest":
                    if self.player.gold >= cost:
                        self.player.gold -= cost
                        self.player.hp = self.player.max_hp
                        self.player.mp = self.player.max_mp
                        self.player.hunger = MAX_HUNGER
                        self.world.advance_time(DAY_LENGTH // 2)

    def _process_event_results(self, results):
        for result in results:
            if not result or len(result) < 2:
                continue
            rtype = result[0]
            if rtype == "gold":
                self.player.gold = max(0, self.player.gold + result[1])
            elif rtype == "heal":
                val = result[1] if isinstance(result[1], int) else 20
                self.player.heal(val)
            elif rtype == "damage":
                val = result[1] if isinstance(result[1], int) else 10
                self.player.hp -= val
            elif rtype == "xp":
                val = result[1] if isinstance(result[1], int) else 10
                self.player.gain_xp(val)
            elif rtype == "item":
                from game.inventory import generate_item as gen
                if isinstance(result[1], str):
                    for pool in [POTION_TYPES_POOLS]:
                        pass
                    item = {"name": result[1], "type": "misc", "description": result[1], "price": 10}
                    self.player.add_item(item)
            elif rtype == "item_random":
                item = generate_item("random", max(1, self.world.current_depth))
                self.player.add_item(item)
            elif rtype == "status":
                if len(result) >= 4:
                    self.player.add_status(result[1], result[2], result[3])
            elif rtype == "full_restore":
                self.player.hp = self.player.max_hp
                self.player.mp = self.player.max_mp
                self.player.hunger = MAX_HUNGER
            elif rtype == "buff_stat":
                if isinstance(result[1], tuple):
                    stat, val = result[1]
                elif len(result) >= 3:
                    stat, val = result[1], result[2]
                else:
                    continue
                current = getattr(self.player, stat, 0)
                setattr(self.player, stat, current + val)
            elif rtype == "sacrifice_hp":
                if len(result) >= 3:
                    self.player.max_hp -= result[1]
                    self.player.hp = min(self.player.hp, self.player.max_hp)
                    self.player.strength += result[2]
            elif rtype == "sacrifice_mp":
                if len(result) >= 3:
                    self.player.max_mp -= result[1]
                    self.player.mp = min(self.player.mp, self.player.max_mp)
                    self.player.intelligence += result[2]
            elif rtype == "teleport_deeper":
                self._go_deeper()
            elif rtype == "companion":
                comp_types = ["Fox Spirit", "Stone Golem", "Fairy", "Shadow Cat"]
                comp = create_companion(random.choice(comp_types))
                self.player.companion = comp
            elif rtype == "reputation":
                if len(result) >= 3:
                    faction, amount = result[1], result[2]
                    self.player.reputation[faction] = self.player.reputation.get(faction, 0) + amount

        if not self.player.is_alive():
            self.state = STATE_GAME_OVER

    def _load_from_data(self, data):
        pdata = data["player"]
        self.player = Player(pdata["name"], pdata["class"])
        self.player.load_save_data(pdata)
        self.player.init_deck(CARD_DATABASE)

        wdata = data["world"]
        self.world = World(wdata["seed"])
        self.world.current_depth = wdata["depth"]
        self.world.day_tick = wdata["day_tick"]
        self.world.day_count = wdata["day_count"]
        self.world.weather = wdata.get("weather", "clear")
        self.world.story_flags = set(wdata.get("flags", []))

        floor = self.world.current_floor()
        populate_floor(floor, max(1, self.world.current_depth))
        self.player.x, self.player.y = floor.spawn_point
        floor.compute_fov(self.player.x, self.player.y, 8)

        sdata = data.get("story", {})
        self.story_manager = StoryManager()
        self.story_manager.current_chapter_index = sdata.get("chapter", 0)
        self.story_manager.flags = set(sdata.get("flags", []))
        self.story_manager.completed_quests = sdata.get("completed_quests", [])
        self.story_manager.shown_chapter_intros = set(sdata.get("shown_intros", []))
        self.story_manager.kill_tracker = sdata.get("kill_tracker", {})

        skdata = data.get("skills", {})
        self.skill_system = SkillSystem()
        self.skill_system.unlocked = skdata.get("unlocked", {})
        raw_effects = skdata.get("effects", {})
        self.skill_system.active_effects = {
            k: bool(v) if isinstance(v, int) and k in ("double_strike", "undying", "mana_drain") else v
            for k, v in raw_effects.items()
        }

        self.state = STATE_PLAYING


# Dummy ref to avoid unused import warning
POTION_TYPES_POOLS = None
