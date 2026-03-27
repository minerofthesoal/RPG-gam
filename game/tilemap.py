"""Tilemap rendering with camera, minimap, and visual effects."""

import pygame
import math
from game.settings import *


class Camera:
    def __init__(self, width, height):
        self.x = 0
        self.y = 0
        self.width = width
        self.height = height
        self.target_x = 0
        self.target_y = 0
        self.smooth = 0.15

    def update(self, target_x, target_y):
        self.target_x = target_x * TILE_SIZE - self.width // 2
        self.target_y = target_y * TILE_SIZE - self.height // 2
        self.x += (self.target_x - self.x) * self.smooth
        self.y += (self.target_y - self.y) * self.smooth

    def apply(self, x, y):
        return int(x * TILE_SIZE - self.x), int(y * TILE_SIZE - self.y)

    def apply_px(self, px, py):
        return int(px - self.x), int(py - self.y)

    def is_visible(self, x, y):
        sx, sy = self.apply(x, y)
        return (-TILE_SIZE <= sx <= self.width + TILE_SIZE and
                -TILE_SIZE <= sy <= self.height + TILE_SIZE)


class TileRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT - 160)
        self.tile_surfaces = {}
        self.particle_effects = []
        self.floating_texts = []
        self.animation_tick = 0
        self._build_tile_surfaces()

    def _build_tile_surfaces(self):
        for tile_type, color in TILE_COLORS.items():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
            surf.fill(color)

            if tile_type == TILE_WALL:
                darker = tuple(max(0, c - 30) for c in color)
                pygame.draw.rect(surf, darker, (0, 0, TILE_SIZE, TILE_SIZE), 2)
                pygame.draw.line(surf, darker, (0, TILE_SIZE // 2), (TILE_SIZE, TILE_SIZE // 2), 1)
                pygame.draw.line(surf, darker, (TILE_SIZE // 2, 0), (TILE_SIZE // 2, TILE_SIZE), 1)
            elif tile_type == TILE_GRASS:
                for i in range(4):
                    gx = 4 + i * 7
                    pygame.draw.line(surf, (30, 120, 30), (gx, TILE_SIZE - 2), (gx - 2, TILE_SIZE - 8), 1)
                    pygame.draw.line(surf, (30, 120, 30), (gx, TILE_SIZE - 2), (gx + 2, TILE_SIZE - 8), 1)
            elif tile_type == TILE_WATER:
                pygame.draw.line(surf, (50, 80, 170), (4, 10), (12, 8), 1)
                pygame.draw.line(surf, (50, 80, 170), (18, 20), (26, 18), 1)
            elif tile_type == TILE_TREE:
                pygame.draw.rect(surf, (80, 50, 20), (12, 20, 8, 12))
                pygame.draw.circle(surf, (20, 90, 20), (16, 14), 10)
                pygame.draw.circle(surf, (30, 110, 30), (16, 12), 7)
            elif tile_type == TILE_DOOR:
                pygame.draw.rect(surf, (100, 60, 20), (4, 2, 24, 28))
                pygame.draw.circle(surf, GOLD, (22, 16), 3)
            elif tile_type == TILE_STAIRS_DOWN:
                for i in range(4):
                    y_pos = 4 + i * 7
                    w = TILE_SIZE - 8 - i * 4
                    pygame.draw.rect(surf, (180, 180, 40), (4 + i * 2, y_pos, w, 5))
            elif tile_type == TILE_STAIRS_UP:
                for i in range(4):
                    y_pos = 4 + (3 - i) * 7
                    w = TILE_SIZE - 8 - i * 4
                    pygame.draw.rect(surf, (40, 180, 180), (4 + i * 2, y_pos, w, 5))
            elif tile_type == TILE_CHEST:
                pygame.draw.rect(surf, color, (4, 4, TILE_SIZE - 8, TILE_SIZE - 8))
                pygame.draw.rect(surf, (160, 140, 30), (6, 8, TILE_SIZE - 12, TILE_SIZE - 14))
                pygame.draw.rect(surf, GOLD, (13, 12, 6, 4))
            elif tile_type == TILE_SHRINE:
                pygame.draw.polygon(surf, color, [
                    (TILE_SIZE // 2, 2), (TILE_SIZE - 4, TILE_SIZE - 4), (4, TILE_SIZE - 4)])
                pygame.draw.circle(surf, WHITE, (TILE_SIZE // 2, TILE_SIZE // 2), 4)
            elif tile_type == TILE_LAVA:
                pygame.draw.circle(surf, (240, 100, 20), (10, 10), 6)
                pygame.draw.circle(surf, (240, 80, 20), (22, 22), 5)
            elif tile_type == TILE_ICE:
                lighter = tuple(min(255, c + 30) for c in color)
                pygame.draw.line(surf, lighter, (4, 4), (28, 28), 1)
                pygame.draw.line(surf, lighter, (28, 4), (4, 28), 1)

            self.tile_surfaces[tile_type] = surf

    def render_floor(self, floor, ambient=1.0):
        self.animation_tick += 1
        view_area = self.screen.get_clip()

        for y in range(floor.height):
            for x in range(floor.width):
                if not self.camera.is_visible(x, y):
                    continue

                sx, sy = self.camera.apply(x, y)

                if floor.visible[y][x]:
                    tile_type = floor.tiles[y][x]
                    surf = self.tile_surfaces.get(tile_type)
                    if surf:
                        if ambient < 1.0:
                            dark_surf = surf.copy()
                            darkness = pygame.Surface((TILE_SIZE, TILE_SIZE))
                            darkness.fill(BLACK)
                            darkness.set_alpha(int((1.0 - ambient) * 120))
                            dark_surf.blit(darkness, (0, 0))
                            self.screen.blit(dark_surf, (sx, sy))
                        else:
                            self.screen.blit(surf, (sx, sy))

                        # Water animation
                        if tile_type == TILE_WATER and self.animation_tick % 30 < 15:
                            wave_surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                            wave_y = 10 + int(math.sin(self.animation_tick * 0.1 + x) * 3)
                            pygame.draw.line(wave_surf, (70, 100, 190, 100),
                                             (2, wave_y), (TILE_SIZE - 2, wave_y), 1)
                            self.screen.blit(wave_surf, (sx, sy))

                        # Lava glow
                        if tile_type == TILE_LAVA and self.animation_tick % 20 < 10:
                            glow = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                            alpha = 40 + int(math.sin(self.animation_tick * 0.15) * 20)
                            glow.fill((255, 100, 0, alpha))
                            self.screen.blit(glow, (sx, sy))

                elif floor.explored[y][x]:
                    tile_type = floor.tiles[y][x]
                    surf = self.tile_surfaces.get(tile_type)
                    if surf:
                        fog_surf = surf.copy()
                        fog = pygame.Surface((TILE_SIZE, TILE_SIZE))
                        fog.fill(BLACK)
                        fog.set_alpha(160)
                        fog_surf.blit(fog, (0, 0))
                        self.screen.blit(fog_surf, (sx, sy))

    def render_entity(self, entity, font, floor):
        if not entity.alive:
            return
        if not floor.visible[entity.y][entity.x]:
            return

        sx, sy = self.camera.apply(entity.x, entity.y)

        color = entity.color
        if entity.entity_type == "boss":
            # Pulsing effect for bosses
            pulse = int(math.sin(self.animation_tick * 0.1) * 40)
            color = tuple(min(255, max(0, c + pulse)) for c in entity.color)

        # Entity body
        if entity.entity_type == "enemy" or entity.entity_type == "boss":
            pygame.draw.rect(self.screen, color,
                             (sx + 4, sy + 4, TILE_SIZE - 8, TILE_SIZE - 8), border_radius=4)
            pygame.draw.rect(self.screen, WHITE,
                             (sx + 4, sy + 4, TILE_SIZE - 8, TILE_SIZE - 8), 1, border_radius=4)
        elif entity.entity_type == "npc":
            pygame.draw.circle(self.screen, color, (sx + TILE_SIZE // 2, sy + TILE_SIZE // 2), 12)
            pygame.draw.circle(self.screen, WHITE, (sx + TILE_SIZE // 2, sy + TILE_SIZE // 2), 12, 1)
        elif entity.entity_type == "companion":
            pygame.draw.ellipse(self.screen, color,
                                (sx + 6, sy + 8, TILE_SIZE - 12, TILE_SIZE - 12))

        # Symbol
        text = font.render(entity.symbol, True, WHITE)
        text_rect = text.get_rect(center=(sx + TILE_SIZE // 2, sy + TILE_SIZE // 2))
        self.screen.blit(text, text_rect)

        # HP bar for enemies
        if entity.entity_type in ("enemy", "boss") and entity.hp < entity.max_hp:
            bar_w = TILE_SIZE - 4
            bar_h = 3
            hp_ratio = entity.hp / entity.max_hp
            pygame.draw.rect(self.screen, DARK_GRAY, (sx + 2, sy - 2, bar_w, bar_h))
            pygame.draw.rect(self.screen, RED, (sx + 2, sy - 2, int(bar_w * hp_ratio), bar_h))

    def render_player(self, player, font):
        sx, sy = self.camera.apply(player.x, player.y)

        # Player body
        pygame.draw.rect(self.screen, player.appearance["skin_tone"],
                         (sx + 6, sy + 4, TILE_SIZE - 12, TILE_SIZE - 8), border_radius=6)
        # Hair
        pygame.draw.rect(self.screen, player.appearance["hair_color"],
                         (sx + 6, sy + 2, TILE_SIZE - 12, 8), border_radius=3)
        # Eyes
        pygame.draw.circle(self.screen, player.appearance["eye_color"],
                           (sx + 11, sy + 10), 2)
        pygame.draw.circle(self.screen, player.appearance["eye_color"],
                           (sx + 21, sy + 10), 2)
        # Class color outline
        pygame.draw.rect(self.screen, player.color,
                         (sx + 4, sy + 2, TILE_SIZE - 8, TILE_SIZE - 4), 2, border_radius=6)

        # Direction indicator (always visible)
        pygame.draw.circle(self.screen, GOLD, (sx + TILE_SIZE // 2, sy + TILE_SIZE + 2), 2)

    def render_items_on_ground(self, items, font, floor):
        for item in items:
            x, y = item.get("x", 0), item.get("y", 0)
            if not floor.visible[y][x]:
                continue
            if not self.camera.is_visible(x, y):
                continue

            sx, sy = self.camera.apply(x, y)
            rarity = item.get("rarity", "common")
            color = RARITY_COLORS.get(rarity, YELLOW)

            # Small item marker
            pygame.draw.rect(self.screen, color,
                             (sx + 10, sy + 10, 12, 12), border_radius=3)
            pygame.draw.rect(self.screen, WHITE,
                             (sx + 10, sy + 10, 12, 12), 1, border_radius=3)

            # Item type symbol
            symbol = "?"
            itype = item.get("type", "")
            if itype == "potion":
                symbol = "!"
            elif itype == "food":
                symbol = "%"
            elif itype == "equipment":
                symbol = "/"
            elif itype == "scroll":
                symbol = "?"
            elif itype == "misc":
                symbol = "*"

            text = font.render(symbol, True, BLACK)
            self.screen.blit(text, (sx + 12, sy + 10))

    def render_minimap(self, floor, player, surface, x, y, size=150):
        minimap = pygame.Surface((size, size))
        minimap.fill(UI_BG)

        scale_x = size / floor.width
        scale_y = size / floor.height

        for my in range(floor.height):
            for mx in range(floor.width):
                if floor.explored[my][mx]:
                    tile = floor.tiles[my][mx]
                    color = TILE_COLORS.get(tile, DARK_GRAY)
                    if floor.visible[my][mx]:
                        px_x = int(mx * scale_x)
                        px_y = int(my * scale_y)
                        minimap.set_at((min(px_x, size - 1), min(px_y, size - 1)), color)

        # Player dot
        px = int(player.x * scale_x)
        py = int(player.y * scale_y)
        pygame.draw.circle(minimap, GOLD, (min(px, size - 1), min(py, size - 1)), 2)

        # Border
        pygame.draw.rect(minimap, UI_BORDER, (0, 0, size, size), 1)
        surface.blit(minimap, (x, y))

    def add_floating_text(self, text, x, y, color=WHITE, duration=45):
        sx, sy = self.camera.apply(x, y)
        self.floating_texts.append({
            "text": text, "x": sx, "y": sy,
            "color": color, "life": duration, "max_life": duration,
        })

    def add_particle(self, x, y, color, count=5):
        import random
        for _ in range(count):
            self.particle_effects.append({
                "x": x * TILE_SIZE + TILE_SIZE // 2,
                "y": y * TILE_SIZE + TILE_SIZE // 2,
                "dx": random.uniform(-2, 2),
                "dy": random.uniform(-3, -0.5),
                "color": color,
                "life": random.randint(15, 30),
            })

    def render_particles(self, font):
        remaining = []
        for p in self.particle_effects:
            p["x"] += p["dx"]
            p["y"] += p["dy"]
            p["life"] -= 1
            if p["life"] > 0:
                sx, sy = self.camera.apply_px(p["x"], p["y"])
                alpha = int(255 * p["life"] / 30)
                size = max(1, p["life"] // 8)
                pygame.draw.circle(self.screen, p["color"], (int(sx), int(sy)), size)
                remaining.append(p)
        self.particle_effects = remaining

        text_remaining = []
        for ft in self.floating_texts:
            ft["y"] -= 0.8
            ft["life"] -= 1
            if ft["life"] > 0:
                alpha = int(255 * ft["life"] / ft["max_life"])
                text_surf = font.render(ft["text"], True, ft["color"])
                text_surf.set_alpha(alpha)
                self.screen.blit(text_surf, (int(ft["x"]), int(ft["y"])))
                text_remaining.append(ft)
        self.floating_texts = text_remaining


# Import here to avoid circular
from game.inventory import RARITY_COLORS
