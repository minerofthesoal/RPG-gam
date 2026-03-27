"""UI rendering for menus, HUD, combat, dialogs, and overlays."""

import pygame
from game.settings import *


class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font_small = None
        self.font_med = None
        self.font_large = None
        self.font_title = None
        self._init_fonts()

    def _init_fonts(self):
        pygame.font.init()
        self.font_small = pygame.font.Font(None, 18)
        self.font_med = pygame.font.Font(None, 24)
        self.font_large = pygame.font.Font(None, 32)
        self.font_title = pygame.font.Font(None, 52)

    def draw_text(self, text, x, y, color=UI_TEXT, font=None, center=False):
        if font is None:
            font = self.font_med
        surf = font.render(text, True, color)
        rect = surf.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(surf, rect)
        return rect

    def draw_text_wrapped(self, text, x, y, max_width, color=UI_TEXT, font=None, line_spacing=4):
        if font is None:
            font = self.font_med
        lines = text.split('\n')
        cy = y
        for line in lines:
            words = line.split(' ')
            current_line = ""
            for word in words:
                test = current_line + word + " "
                if font.size(test)[0] > max_width and current_line:
                    surf = font.render(current_line.strip(), True, color)
                    self.screen.blit(surf, (x, cy))
                    cy += font.get_height() + line_spacing
                    current_line = word + " "
                else:
                    current_line = test
            if current_line.strip():
                surf = font.render(current_line.strip(), True, color)
                self.screen.blit(surf, (x, cy))
                cy += font.get_height() + line_spacing
        return cy

    def draw_panel(self, x, y, w, h, color=UI_PANEL, border_color=UI_BORDER, alpha=230):
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((*color, alpha))
        self.screen.blit(panel, (x, y))
        pygame.draw.rect(self.screen, border_color, (x, y, w, h), 2, border_radius=4)

    def draw_bar(self, x, y, w, h, current, maximum, color, bg_color=DARK_GRAY, show_text=True):
        pygame.draw.rect(self.screen, bg_color, (x, y, w, h), border_radius=3)
        if maximum > 0:
            ratio = min(1.0, current / maximum)
            fill_w = int(w * ratio)
            if fill_w > 0:
                pygame.draw.rect(self.screen, color, (x, y, fill_w, h), border_radius=3)
        pygame.draw.rect(self.screen, UI_BORDER, (x, y, w, h), 1, border_radius=3)
        if show_text:
            text = f"{current}/{maximum}"
            self.draw_text(text, x + w // 2, y + h // 2, WHITE, self.font_small, center=True)

    def draw_hud(self, player, world):
        panel_h = 80
        panel_y = SCREEN_HEIGHT - panel_h
        self.draw_panel(0, panel_y, SCREEN_WIDTH, panel_h)

        # Player info
        self.draw_text(f"{player.name} - Lv.{player.level} {player.char_class}",
                       10, panel_y + 5, player.color, self.font_small)

        # HP bar
        self.draw_text("HP", 10, panel_y + 22, UI_HEALTH, self.font_small)
        self.draw_bar(30, panel_y + 22, 160, 14, player.hp, player.max_hp, UI_HEALTH)

        # MP bar
        self.draw_text("MP", 10, panel_y + 40, UI_MANA, self.font_small)
        self.draw_bar(30, panel_y + 40, 160, 14, player.mp, player.max_mp, UI_MANA)

        # XP bar
        self.draw_text("XP", 10, panel_y + 58, UI_XP, self.font_small)
        xp_need = player.xp_to_next_level()
        xp_in_level = player.xp - (XP_TABLE[player.level - 1] if player.level > 1 else 0)
        xp_range = XP_TABLE[player.level] - (XP_TABLE[player.level - 1] if player.level > 1 else 0) if player.level < len(XP_TABLE) else 1
        self.draw_bar(30, panel_y + 58, 160, 14, xp_in_level, xp_range, UI_XP)

        # Hunger
        self.draw_text("Hunger", 200, panel_y + 22, UI_HUNGER, self.font_small)
        hunger_color = UI_HUNGER if player.hunger > 30 else RED
        self.draw_bar(252, panel_y + 22, 100, 14, player.hunger, MAX_HUNGER, hunger_color)

        # Gold
        self.draw_text(f"Gold: {player.gold}", 200, panel_y + 40, GOLD, self.font_small)

        # Floor / Biome
        floor = world.current_floor()
        self.draw_text(f"Floor {world.current_depth} - {floor.biome}",
                       200, panel_y + 58, UI_TEXT_DIM, self.font_small)

        # Time & Weather
        time_str = f"{world.get_time_of_day()} - Day {world.day_count}"
        if world.weather != "clear":
            time_str += f" ({world.weather})"
        self.draw_text(time_str, 400, panel_y + 5, UI_TEXT_DIM, self.font_small)

        # Status effects
        sx = 400
        for eff in player.status_effects:
            color = STATUS_COLORS.get(eff.name, WHITE)
            self.draw_text(f"{eff.name}({eff.duration})", sx, panel_y + 22, color, self.font_small)
            sx += self.font_small.size(f"{eff.name}({eff.duration})")[0] + 8

        # Controls hint
        self.draw_text("WASD:Move  E:Interact  I:Inv  C:Craft  K:Skills  Q:Quests  Esc:Menu",
                       400, panel_y + 58, UI_TEXT_DIM, self.font_small)

    def draw_combat_screen(self, combat_info):
        self.screen.fill(UI_BG)
        phase = combat_info["phase"]

        # Enemy section
        self.draw_panel(20, 20, SCREEN_WIDTH - 40, 120)
        self.draw_text(combat_info["enemy_name"], SCREEN_WIDTH // 2, 35,
                       RED if phase != "reward" else GOLD, self.font_large, center=True)
        self.draw_bar(SCREEN_WIDTH // 2 - 150, 60, 300, 20,
                      combat_info["enemy_hp"], combat_info["enemy_max_hp"], RED)

        # Enemy status
        sx = SCREEN_WIDTH // 2 - 100
        for status_name, dur in combat_info["enemy_status"]:
            color = STATUS_COLORS.get(status_name, WHITE)
            self.draw_text(f"{status_name}({dur})", sx, 90, color, self.font_small)
            sx += 80

        # Player section
        self.draw_panel(20, 160, 300, 100)
        self.draw_text(f"HP", 30, 170, UI_HEALTH, self.font_small)
        self.draw_bar(50, 170, 200, 16, combat_info["player_hp"],
                      combat_info["player_max_hp"], UI_HEALTH)
        self.draw_text(f"MP", 30, 192, UI_MANA, self.font_small)
        self.draw_bar(50, 192, 200, 16, combat_info["player_mp"],
                      combat_info["player_max_mp"], UI_MANA)
        self.draw_text(f"Actions: {combat_info['player_actions']}  |  Turn: {combat_info['turn']}",
                       30, 215, UI_TEXT, self.font_small)

        sx = 30
        for status_name, dur in combat_info["player_status"]:
            color = STATUS_COLORS.get(status_name, WHITE)
            self.draw_text(f"{status_name}({dur})", sx, 240, color, self.font_small)
            sx += 80

        # Cards in hand
        if phase == "player_turn":
            self.draw_panel(20, 280, SCREEN_WIDTH - 40, 120)
            self.draw_text("Hand:", 30, 285, UI_TEXT_DIM, self.font_small)

            hand = combat_info["hand"]
            selected = combat_info["selected_card"]
            card_w = min(140, (SCREEN_WIDTH - 60) // max(len(hand), 1))
            start_x = 30
            for i, card in enumerate(hand):
                cx = start_x + i * card_w
                is_selected = i == selected
                border = GOLD if is_selected else UI_BORDER
                bg = (50, 40, 70) if is_selected else UI_PANEL
                self.draw_panel(cx, 300, card_w - 4, 90, bg, border)
                card_color = card.get("color", WHITE)
                self.draw_text(card["name"], cx + 4, 304, card_color, self.font_small)
                self.draw_text(f"Cost: {card.get('cost', 0)}", cx + 4, 320, UI_TEXT_DIM, self.font_small)

                desc = card.get("description", "")
                self.draw_text_wrapped(desc, cx + 4, 336, card_w - 12, UI_TEXT, self.font_small)

            self.draw_text("A/D:Select Card  Space:Play  F:Attack  G:Defend  R:Item  X:Flee  Enter:End Turn",
                           30, 405, UI_TEXT_DIM, self.font_small)

        # Card reward screen
        elif phase == "reward":
            self.draw_panel(20, 280, SCREEN_WIDTH - 40, 200)
            self.draw_text("Choose a Card Reward!", SCREEN_WIDTH // 2, 290,
                           GOLD, self.font_large, center=True)

            cards = combat_info["reward_cards"]
            selected = combat_info["reward_selected"]
            card_w = 200
            total_w = len(cards) * card_w + (len(cards) - 1) * 10
            start_x = (SCREEN_WIDTH - total_w) // 2

            for i, card in enumerate(cards):
                cx = start_x + i * (card_w + 10)
                is_sel = i == selected
                border = GOLD if is_sel else UI_BORDER
                self.draw_panel(cx, 320, card_w, 120, UI_PANEL, border)
                card_color = card.get("color", WHITE)
                rarity = card.get("rarity", "common")
                self.draw_text(card["name"], cx + 10, 325, card_color, self.font_med)
                self.draw_text(f"[{rarity}]  Cost: {card.get('cost', 0)}",
                               cx + 10, 348, RARITY_COLORS.get(rarity, WHITE), self.font_small)
                self.draw_text_wrapped(card.get("description", ""), cx + 10, 368,
                                       card_w - 20, UI_TEXT, self.font_small)

            self.draw_text("A/D:Select  Space:Choose  S:Skip",
                           SCREEN_WIDTH // 2, 460, UI_TEXT_DIM, self.font_small, center=True)

        # Combat log
        self.draw_panel(340, 160, SCREEN_WIDTH - 360, 100)
        messages = combat_info["messages"]
        my = 165
        for msg in messages[-4:]:
            color = UI_TEXT
            if "damage" in msg.lower():
                color = RED
            elif "heal" in msg.lower() or "block" in msg.lower():
                color = GREEN
            elif "LEVEL UP" in msg or "BOSS" in msg:
                color = GOLD
            self.draw_text(msg, 350, my, color, self.font_small)
            my += 18

    def draw_dialog(self, dialog_info):
        if not dialog_info:
            return

        dw, dh = 700, 220
        dx = (SCREEN_WIDTH - dw) // 2
        dy = SCREEN_HEIGHT - dh - 90

        self.draw_panel(dx, dy, dw, dh)

        # Portrait
        portrait_color = dialog_info["portrait_color"]
        pygame.draw.circle(self.screen, portrait_color, (dx + 40, dy + 40), 25)
        pygame.draw.circle(self.screen, UI_BORDER, (dx + 40, dy + 40), 25, 2)

        # Speaker name
        self.draw_text(dialog_info["speaker"], dx + 75, dy + 10, GOLD, self.font_med)

        # Page indicator
        self.draw_text(f"({dialog_info['page']}/{dialog_info['total_pages']})",
                       dx + dw - 60, dy + 10, UI_TEXT_DIM, self.font_small)

        # Text
        self.draw_text_wrapped(dialog_info["text"], dx + 20, dy + 65, dw - 40, UI_TEXT, self.font_med)

        # Choices
        choices = dialog_info.get("choices")
        if choices:
            cy = dy + 130
            for i, choice in enumerate(choices):
                is_sel = i == dialog_info["selected"]
                color = GOLD if is_sel else UI_TEXT_DIM
                prefix = "> " if is_sel else "  "
                self.draw_text(f"{prefix}{choice['text']}", dx + 30, cy, color, self.font_med)
                cy += 24
        else:
            self.draw_text("[Space to continue]", dx + dw // 2, dy + dh - 25,
                           UI_TEXT_DIM, self.font_small, center=True)

    def draw_event(self, event_info):
        if not event_info:
            return

        ew, eh = 600, 300
        ex = (SCREEN_WIDTH - ew) // 2
        ey = (SCREEN_HEIGHT - eh) // 2

        type_colors = {"positive": GREEN, "negative": RED, "neutral": YELLOW}
        border = type_colors.get(event_info["type"], UI_BORDER)

        self.draw_panel(ex, ey, ew, eh, UI_PANEL, border)
        self.draw_text(event_info["title"], ex + ew // 2, ey + 15, border, self.font_large, center=True)

        self.draw_text_wrapped(event_info["text"], ex + 30, ey + 55, ew - 60, UI_TEXT, self.font_med)

        choices = event_info.get("choices", [])
        cy = ey + 180
        for i, choice in enumerate(choices):
            is_sel = i == event_info["selected"]
            color = GOLD if is_sel else UI_TEXT_DIM
            prefix = "> " if is_sel else "  "
            self.draw_text(f"{prefix}{choice['text']}", ex + 40, cy, color, self.font_med)
            cy += 26

    def draw_inventory(self, player, selected_index=0, mode="view"):
        self.screen.fill(UI_BG)
        self.draw_text("Inventory", SCREEN_WIDTH // 2, 15, GOLD, self.font_large, center=True)

        # Equipment panel
        self.draw_panel(20, 50, 280, 250)
        self.draw_text("Equipment", 30, 55, UI_TEXT, self.font_med)
        ey = 80
        for slot, item in player.equipment.items():
            name = item["name"] if item else "-- empty --"
            color = UI_TEXT if item else UI_TEXT_DIM
            if item:
                rarity = item.get("rarity", "common")
                color = RARITY_COLORS.get(rarity, UI_TEXT)
            self.draw_text(f"{slot.title()}: {name}", 30, ey, color, self.font_small)
            ey += 22

        # Stats
        ey += 10
        self.draw_text(f"ATK: {player.get_attack_power()}  DEF: {player.get_defense()}  "
                       f"MAG: {player.get_magic_power()}", 30, ey, UI_TEXT, self.font_small)

        # Inventory list
        self.draw_panel(320, 50, SCREEN_WIDTH - 340, SCREEN_HEIGHT - 120)
        self.draw_text(f"Items ({len(player.inventory)}/{player.max_inventory})",
                       330, 55, UI_TEXT, self.font_med)

        iy = 80
        for i, item in enumerate(player.inventory):
            is_sel = i == selected_index
            color = GOLD if is_sel else UI_TEXT
            rarity = item.get("rarity", "common")
            if not is_sel:
                color = RARITY_COLORS.get(rarity, UI_TEXT)
            prefix = "> " if is_sel else "  "
            self.draw_text(f"{prefix}{item['name']}", 330, iy, color, self.font_small)
            iy += 20
            if iy > SCREEN_HEIGHT - 150:
                break

        # Selected item details
        if player.inventory and 0 <= selected_index < len(player.inventory):
            item = player.inventory[selected_index]
            self.draw_panel(20, 320, 280, 200)
            self.draw_text(item["name"], 30, 325, GOLD, self.font_med)
            desc = item.get("description", "No description.")
            self.draw_text_wrapped(desc, 30, 355, 260, UI_TEXT, self.font_small)
            self.draw_text(f"Value: {item.get('price', 0)} gold", 30, 450, GOLD, self.font_small)
            if item.get("type") == "equipment":
                self.draw_text(f"ATK +{item.get('attack', 0)}  DEF +{item.get('defense', 0)}  "
                               f"MAG +{item.get('magic', 0)}", 30, 470, UI_TEXT, self.font_small)

        if mode == "view":
            self.draw_text("W/S:Navigate  E:Use/Equip  D:Drop  Esc:Close",
                           SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                           self.font_small, center=True)
        elif mode == "shop":
            self.draw_text("W/S:Navigate  E:Buy  Esc:Close",
                           SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                           self.font_small, center=True)

    def draw_shop(self, shop_items, player_gold, selected_index=0):
        self.screen.fill(UI_BG)
        self.draw_text("Shop", SCREEN_WIDTH // 2, 15, GOLD, self.font_large, center=True)
        self.draw_text(f"Your Gold: {player_gold}", SCREEN_WIDTH // 2, 45,
                       GOLD, self.font_med, center=True)

        self.draw_panel(40, 70, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 140)
        iy = 80
        for i, item in enumerate(shop_items):
            is_sel = i == selected_index
            can_afford = player_gold >= item.get("price", 0)
            if is_sel:
                color = GOLD
            elif can_afford:
                color = RARITY_COLORS.get(item.get("rarity", "common"), UI_TEXT)
            else:
                color = UI_TEXT_DIM

            prefix = "> " if is_sel else "  "
            price = item.get("price", 0)
            self.draw_text(f"{prefix}{item['name']} - {price}g", 60, iy, color, self.font_med)

            if is_sel:
                desc = item.get("description", "")
                self.draw_text(f"    {desc}", 60, iy + 22, UI_TEXT_DIM, self.font_small)
                iy += 24

            iy += 28
            if iy > SCREEN_HEIGHT - 160:
                break

        self.draw_text("W/S:Navigate  E:Buy  Esc:Close",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                       self.font_small, center=True)

    def draw_skill_tree(self, skill_data, skill_points, selected_tree=0, selected_skill=0):
        self.screen.fill(UI_BG)
        self.draw_text("Skill Trees", SCREEN_WIDTH // 2, 15, GOLD, self.font_large, center=True)
        self.draw_text(f"Skill Points: {skill_points}", SCREEN_WIDTH // 2, 45,
                       CYAN, self.font_med, center=True)

        tree_names = list(skill_data.keys())
        tab_w = SCREEN_WIDTH // len(tree_names)
        for i, name in enumerate(tree_names):
            is_sel = i == selected_tree
            color = skill_data[name]["color"] if is_sel else UI_TEXT_DIM
            self.draw_text(name, tab_w * i + tab_w // 2, 75, color, self.font_med, center=True)
            if is_sel:
                pygame.draw.line(self.screen, color,
                                 (tab_w * i + 10, 95), (tab_w * (i + 1) - 10, 95), 2)

        if tree_names:
            tree = skill_data[tree_names[selected_tree]]
            skills = tree["skills"]
            sy = 110
            for i, skill in enumerate(skills):
                is_sel = i == selected_skill
                if skill["unlocked"]:
                    color = GREEN
                    prefix = "[*] "
                elif skill["available"]:
                    color = GOLD if is_sel else WHITE
                    prefix = "[ ] "
                else:
                    color = DARK_GRAY
                    prefix = "[X] "

                if is_sel:
                    self.draw_panel(40, sy - 2, SCREEN_WIDTH - 80, 50, (40, 35, 55))

                self.draw_text(f"{prefix}{skill['name']} (Cost: {skill['cost']})",
                               60, sy, color, self.font_med)
                self.draw_text(skill["description"], 80, sy + 24, UI_TEXT_DIM, self.font_small)
                if skill["requires"]:
                    self.draw_text(f"Requires: {', '.join(skill['requires'])}",
                                   80, sy + 40, UI_TEXT_DIM, self.font_small)
                sy += 60

        self.draw_text("A/D:Tree  W/S:Skill  Space:Unlock  Esc:Close",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                       self.font_small, center=True)

    def draw_quest_log(self, active_quests, completed_quests, selected=0, player=None, world=None):
        self.screen.fill(UI_BG)
        self.draw_text("Quest Log", SCREEN_WIDTH // 2, 15, GOLD, self.font_large, center=True)

        self.draw_panel(20, 50, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 120)

        if not active_quests and not completed_quests:
            self.draw_text("No quests yet. Talk to NPCs to find quests!",
                           SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, UI_TEXT_DIM,
                           self.font_med, center=True)
            return

        qy = 60
        self.draw_text("Active Quests:", 30, qy, YELLOW, self.font_med)
        qy += 28

        all_quests = [(q, False) for q in active_quests] + [(qid, True) for qid in completed_quests]
        for i, (quest_or_id, is_complete) in enumerate(all_quests):
            if i == len(active_quests):
                qy += 10
                self.draw_text("Completed:", 30, qy, GREEN, self.font_med)
                qy += 28

            is_sel = i == selected
            if is_complete:
                color = DARK_GRAY
                name = quest_or_id if isinstance(quest_or_id, str) else quest_or_id
                self.draw_text(f"  [Done] {name}", 40, qy, color, self.font_small)
            else:
                color = GOLD if is_sel else UI_TEXT
                q_type_color = {"main": RED, "side": BLUE, "bounty": ORANGE}.get(
                    quest_or_id.quest_type, WHITE)
                self.draw_text(f"  [{quest_or_id.quest_type.upper()}] {quest_or_id.title}",
                               40, qy, color, self.font_small)

                if is_sel and player and world:
                    qy += 20
                    self.draw_text_wrapped(quest_or_id.description, 60, qy, 500,
                                           UI_TEXT_DIM, self.font_small)
                    qy += 40
                    progress = quest_or_id.get_progress_text(player, world)
                    self.draw_text_wrapped(progress, 60, qy, 500, CYAN, self.font_small)
                    qy += 20

            qy += 22
            if qy > SCREEN_HEIGHT - 140:
                break

        self.draw_text("W/S:Navigate  Esc:Close",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                       self.font_small, center=True)

    def draw_crafting(self, recipes, player_inventory, selected=0):
        self.screen.fill(UI_BG)
        self.draw_text("Crafting", SCREEN_WIDTH // 2, 15, GOLD, self.font_large, center=True)

        self.draw_panel(20, 50, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 120)

        if not recipes:
            self.draw_text("No recipes known yet!", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                           UI_TEXT_DIM, self.font_med, center=True)
            return

        ry = 60
        for i, (name, recipe) in enumerate(recipes.items()):
            is_sel = i == selected
            from game.inventory import can_craft
            craftable = can_craft(name, player_inventory)
            color = GOLD if is_sel else (GREEN if craftable else UI_TEXT_DIM)

            prefix = "> " if is_sel else "  "
            self.draw_text(f"{prefix}{name}", 40, ry, color, self.font_med)

            if is_sel:
                ry += 24
                self.draw_text("Ingredients:", 60, ry, UI_TEXT_DIM, self.font_small)
                ry += 18
                for ingredient, count in recipe["ingredients"].items():
                    owned = sum(1 for item in player_inventory if item.get("name") == ingredient)
                    ing_color = GREEN if owned >= count else RED
                    self.draw_text(f"  {ingredient}: {owned}/{count}", 70, ry, ing_color, self.font_small)
                    ry += 18
                ry += 4

            ry += 26
            if ry > SCREEN_HEIGHT - 140:
                break

        self.draw_text("W/S:Navigate  Space:Craft  Esc:Close",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                       self.font_small, center=True)

    def draw_chapter_intro(self, chapter):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))

        self.draw_text(chapter["title"], SCREEN_WIDTH // 2, 100, GOLD, self.font_title, center=True)

        self.draw_text_wrapped(chapter["intro_text"],
                               SCREEN_WIDTH // 2 - 300, 180, 600, UI_TEXT, self.font_med)

        self.draw_text("[Press any key to continue]",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60, UI_TEXT_DIM,
                       self.font_small, center=True)

    def draw_game_over(self, player):
        self.screen.fill((10, 5, 15))
        self.draw_text("You Have Fallen", SCREEN_WIDTH // 2, 150, RED, self.font_title, center=True)
        self.draw_text(f"{player.name} - Level {player.level} {player.char_class}",
                       SCREEN_WIDTH // 2, 220, UI_TEXT, self.font_large, center=True)

        stats = [
            f"Monsters Slain: {player.monsters_killed}",
            f"Floors Explored: {player.floors_explored}",
            f"Items Found: {player.items_found}",
            f"Damage Dealt: {player.total_damage_dealt}",
            f"Cards Played: {player.cards_played}",
            f"Gold Collected: {player.gold}",
        ]
        sy = 280
        for stat in stats:
            self.draw_text(stat, SCREEN_WIDTH // 2, sy, UI_TEXT_DIM, self.font_med, center=True)
            sy += 28

        self.draw_text("[R] Restart  [Q] Quit",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60, GOLD, self.font_med, center=True)

    def draw_title_screen(self, menu_items, selected):
        self.screen.fill((10, 5, 20))

        # Title with glow effect
        self.draw_text("Chronicles of the", SCREEN_WIDTH // 2, 120,
                       UI_TEXT_DIM, self.font_large, center=True)
        self.draw_text("Shattered Realm", SCREEN_WIDTH // 2, 170,
                       GOLD, self.font_title, center=True)
        self.draw_text("A Roguelike RPG Adventure", SCREEN_WIDTH // 2, 230,
                       PURPLE, self.font_med, center=True)

        my = 320
        for i, item in enumerate(menu_items):
            is_sel = i == selected
            color = GOLD if is_sel else UI_TEXT_DIM
            prefix = "> " if is_sel else "  "
            self.draw_text(f"{prefix}{item}", SCREEN_WIDTH // 2, my, color,
                           self.font_large, center=True)
            my += 45

    def draw_class_select(self, classes, selected, appearance_mode=False, appearance_options=None):
        self.screen.fill(UI_BG)
        self.draw_text("Choose Your Class" if not appearance_mode else "Customize Appearance",
                       SCREEN_WIDTH // 2, 20, GOLD, self.font_large, center=True)

        if not appearance_mode:
            class_names = list(classes.keys())
            cx = 40
            for i, name in enumerate(class_names):
                is_sel = i == selected
                cls = classes[name]
                w = (SCREEN_WIDTH - 80) // len(class_names)
                border = GOLD if is_sel else UI_BORDER
                self.draw_panel(cx, 60, w - 10, SCREEN_HEIGHT - 130, UI_PANEL, border)

                self.draw_text(name, cx + w // 2 - 5, 70, cls["color"], self.font_med, center=True)
                self.draw_text_wrapped(cls["description"], cx + 10, 100, w - 30,
                                       UI_TEXT, self.font_small)

                sy = 170
                for stat, label in [("hp", "HP"), ("mp", "MP"), ("str", "STR"),
                                    ("dex", "DEX"), ("int", "INT"), ("lck", "LCK")]:
                    val = cls[stat]
                    bar_color = {
                        "hp": UI_HEALTH, "mp": UI_MANA, "str": RED,
                        "dex": GREEN, "int": PURPLE, "lck": GOLD
                    }[stat]
                    self.draw_text(f"{label}:", cx + 10, sy, UI_TEXT, self.font_small)
                    self.draw_bar(cx + 50, sy, w - 80, 12, val,
                                  max(cls[s] for s in ["hp", "mp", "str", "dex", "int", "lck"]),
                                  bar_color, show_text=False)
                    self.draw_text(str(val), cx + w - 30, sy, UI_TEXT, self.font_small)
                    sy += 22

                self.draw_text("Starting Cards:", cx + 10, sy + 10, UI_TEXT_DIM, self.font_small)
                sy += 28
                for card_name in cls["starting_cards"]:
                    self.draw_text(f"  - {card_name}", cx + 10, sy, CYAN, self.font_small)
                    sy += 18

                cx += w

            self.draw_text("A/D:Select  Space:Confirm",
                           SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30, UI_TEXT_DIM,
                           self.font_small, center=True)

    def draw_pause_menu(self, items, selected):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        pw, ph = 300, len(items) * 40 + 60
        px = (SCREEN_WIDTH - pw) // 2
        py = (SCREEN_HEIGHT - ph) // 2
        self.draw_panel(px, py, pw, ph)

        self.draw_text("Paused", px + pw // 2, py + 15, GOLD, self.font_large, center=True)

        my = py + 50
        for i, item in enumerate(items):
            is_sel = i == selected
            color = GOLD if is_sel else UI_TEXT_DIM
            prefix = "> " if is_sel else "  "
            self.draw_text(f"{prefix}{item}", px + pw // 2, my, color, self.font_med, center=True)
            my += 40


from game.inventory import RARITY_COLORS
