"""
game.py – Camera class and the main Game class (loop, state, rendering).
"""

import sys

import pygame

from settings import (
    BLACK, FPS, SCREEN_HEIGHT, SCREEN_WIDTH, TITLE,
)
from tilemap import TileMap
from sprites import Enemy, Player, Wall
from ui import draw_controls, draw_game_over, draw_hud, draw_victory


# ---------------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------------

class Camera:
    """Scrolling camera that keeps the player centred on-screen."""

    def __init__(self, map_w: int, map_h: int) -> None:
        self.offset = pygame.Vector2(0, 0)
        self._map_w = map_w
        self._map_h = map_h

    def follow(self, target: pygame.sprite.Sprite) -> None:
        self.offset.x = target.rect.centerx - SCREEN_WIDTH  // 2
        self.offset.y = target.rect.centery - SCREEN_HEIGHT // 2
        self.offset.x = max(0, min(self.offset.x, self._map_w - SCREEN_WIDTH))
        self.offset.y = max(0, min(self.offset.y, self._map_h - SCREEN_HEIGHT))

    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        """World-space rect → screen-space rect."""
        return rect.move(-int(self.offset.x), -int(self.offset.y))

    def screen_to_world(self, screen_pos: tuple) -> pygame.Vector2:
        return pygame.Vector2(
            screen_pos[0] + self.offset.x,
            screen_pos[1] + self.offset.y,
        )


# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------

class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        pygame.mouse.set_visible(True)

        self.font_sm = pygame.font.SysFont(None, 20)
        self.font_md = pygame.font.SysFont(None, 26)
        self.font_lg = pygame.font.SysFont(None, 64)

        self.state         = "playing"
        self.kills         = 0
        self.total_enemies = 0

        # These are set in _new_game(); declared here for type-checker clarity
        self.all_sprites: pygame.sprite.Group
        self.walls:       pygame.sprite.Group
        self.enemies:     pygame.sprite.Group
        self.player:      Player
        self.tilemap:     TileMap
        self.camera:      Camera

        self._new_game()

    # ------------------------------------------------------------------
    def _new_game(self) -> None:
        self.state = "playing"
        self.kills = 0

        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.walls       = pygame.sprite.Group()
        self.enemies     = pygame.sprite.Group()

        # Map (also fills self.walls via Wall sprites created below)
        self.tilemap = TileMap()
        self.camera  = Camera(self.tilemap.pixel_w, self.tilemap.pixel_h)

        # Create wall collision sprites
        for rect in self.tilemap.wall_rects:
            Wall(self, rect)

        # Player
        spawn = self.tilemap.player_spawn or (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.player = Player(self, *spawn)

        # Enemies
        for pos in self.tilemap.enemy_spawns:
            Enemy(self, *pos)

        self.total_enemies = len(self.enemies)

    # ------------------------------------------------------------------
    def set_state(self, state: str) -> None:
        self.state = state

    # ------------------------------------------------------------------
    def run(self) -> None:
        while True:
            dt = self.clock.tick(FPS) / 1000.0  # seconds since last frame

            self._handle_events()

            if self.state == "playing":
                self._update(dt)
                # Victory: every enemy has finished its death animation
                if not self.enemies and self.state == "playing":
                    self.state = "victory"

            self._draw()

    # ------------------------------------------------------------------
    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r and self.state in ("game_over", "victory"):
                    self._new_game()

    def _update(self, dt: float) -> None:
        self.all_sprites.update(dt)
        self.camera.follow(self.player)

    # ------------------------------------------------------------------
    def _draw(self) -> None:
        self.screen.fill(BLACK)

        # Tile map
        self.tilemap.draw(self.screen, self.camera.offset)

        # Sprites (in default group order: player added first → drawn on top of particles)
        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, self.camera.apply(sprite.rect))

        # HUD (always on top)
        draw_hud(self.screen, self.player, self.total_enemies, self.kills, self.font_md)
        draw_controls(self.screen, self.font_sm)

        if self.state == "game_over":
            draw_game_over(self.screen, self.font_lg, self.font_md)
        elif self.state == "victory":
            draw_victory(self.screen, self.font_lg, self.font_md, self.kills)

        pygame.display.flip()
