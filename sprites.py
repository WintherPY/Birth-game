"""
sprites.py – all game entities: Wall, Player, Enemy, Particle.
"""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from settings import (
    DARK_GRAY, ENEMY_ATTACK_COOLDOWN, ENEMY_ATTACK_RANGE, ENEMY_COLOR,
    ENEMY_DAMAGE, ENEMY_DARK, ENEMY_DETECT_RADIUS, ENEMY_HP_H, ENEMY_HP_W,
    ENEMY_MAX_HEALTH, ENEMY_RADIUS, ENEMY_SPEED, GREEN, HIT_RED,
    PLAYER_ATTACK_COOLDOWN, PLAYER_ATTACK_RANGE, PLAYER_COLOR, PLAYER_DAMAGE,
    PLAYER_DARK, PLAYER_INVINCIBLE_DUR, PLAYER_MAX_HEALTH, PLAYER_RADIUS,
    PLAYER_SPEED, RED, SWORD_COLOR, TILESIZE, WHITE, YELLOW,
)

if TYPE_CHECKING:
    from game import Game


# ---------------------------------------------------------------------------
# Wall
# ---------------------------------------------------------------------------

class Wall(pygame.sprite.Sprite):
    """Invisible collision tile – only a rect, no image."""

    def __init__(self, game: "Game", rect: pygame.Rect) -> None:
        super().__init__(game.walls)
        self.rect = rect.copy()


# ---------------------------------------------------------------------------
# Particle  (death / hit visual effect)
# ---------------------------------------------------------------------------

class Particle(pygame.sprite.Sprite):
    def __init__(self, game: "Game", pos: pygame.Vector2, color: tuple) -> None:
        super().__init__(game.all_sprites)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(40, 120)
        self.vel      = pygame.Vector2(math.cos(angle) * speed, math.sin(angle) * speed)
        self.pos      = pygame.Vector2(pos)
        self.color    = color
        self.radius   = random.randint(3, 7)
        self.lifetime = random.uniform(0.3, 0.6)
        self.max_life = self.lifetime

        size = self.radius * 2 + 2
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(center=(int(pos.x), int(pos.y)))

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
            return

        self.vel  *= max(0.0, 1.0 - dt * 4)   # friction
        self.pos  += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        alpha = int(255 * self.lifetime / self.max_life)
        r = self.radius
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, (*self.color, alpha), (r + 1, r + 1), r)


# ---------------------------------------------------------------------------
# Player
# ---------------------------------------------------------------------------

class Player(pygame.sprite.Sprite):
    def __init__(self, game: "Game", x: int, y: int) -> None:
        super().__init__(game.all_sprites)
        self.game = game

        R = PLAYER_RADIUS
        self._R  = R
        size     = R * 2 + 6
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(center=(x, y))

        self.pos    = pygame.Vector2(x, y)
        self.vel    = pygame.Vector2()
        self.facing = pygame.Vector2(1, 0)   # points toward mouse cursor

        self.health     = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH

        self.attack_cd      = 0.0   # remaining cooldown (seconds)
        self.invincible_t   = 0.0   # remaining i-frames  (seconds)
        self.attack_anim_t  = 0.0   # remaining attack-swing animation (seconds)
        self._ATTACK_ANIM   = 0.18  # total duration of swing animation

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self._handle_input(dt)
        self.attack_cd     = max(0.0, self.attack_cd    - dt)
        self.invincible_t  = max(0.0, self.invincible_t - dt)
        if self.attack_anim_t > 0:
            self.attack_anim_t = max(0.0, self.attack_anim_t - dt)
        self._move(dt)
        self._redraw()

    # ------------------------------------------------------------------
    def _handle_input(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        self.vel.update(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:    self.vel.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  self.vel.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  self.vel.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.vel.x += 1
        if self.vel.length_squared() > 0:
            self.vel.normalize_ip()

        # Facing always tracks the mouse (world-space)
        mouse_world = self.game.camera.screen_to_world(pygame.mouse.get_pos())
        diff = mouse_world - self.pos
        if diff.length_squared() > 0:
            self.facing = diff.normalize()

        # Attack on left-click or SPACE
        mb = pygame.mouse.get_pressed()
        if (mb[0] or keys[pygame.K_SPACE]) and self.attack_cd <= 0:
            self._attack()

    def _attack(self) -> None:
        self.attack_cd     = PLAYER_ATTACK_COOLDOWN
        self.attack_anim_t = self._ATTACK_ANIM

        # Build a hit-rect in the facing direction
        hit_cx = self.pos.x + self.facing.x * (self._R + PLAYER_ATTACK_RANGE * 0.5)
        hit_cy = self.pos.y + self.facing.y * (self._R + PLAYER_ATTACK_RANGE * 0.5)
        hit_rect = pygame.Rect(0, 0, PLAYER_ATTACK_RANGE, PLAYER_ATTACK_RANGE)
        hit_rect.center = (int(hit_cx), int(hit_cy))

        for enemy in list(self.game.enemies):
            if not enemy.dead and hit_rect.colliderect(enemy.rect):
                enemy.take_damage(PLAYER_DAMAGE, self.facing)
                if enemy.health <= 0:
                    self.game.kills += 1

    def take_damage(self, amount: int) -> None:
        if self.invincible_t > 0:
            return
        self.health       = max(0, self.health - amount)
        self.invincible_t = PLAYER_INVINCIBLE_DUR
        if self.health <= 0:
            self.game.set_state("game_over")

    # ------------------------------------------------------------------
    def _move(self, dt: float) -> None:
        dx = self.vel.x * PLAYER_SPEED * dt
        dy = self.vel.y * PLAYER_SPEED * dt

        self.pos.x      += dx
        self.rect.centerx = round(self.pos.x)
        self._resolve_walls("x")
        self.pos.x = self.rect.centerx

        self.pos.y      += dy
        self.rect.centery = round(self.pos.y)
        self._resolve_walls("y")
        self.pos.y = self.rect.centery

    def _resolve_walls(self, axis: str) -> None:
        for wall in pygame.sprite.spritecollide(self, self.game.walls, False):
            if axis == "x":
                if self.vel.x > 0:  self.rect.right = wall.rect.left
                else:               self.rect.left  = wall.rect.right
            else:
                if self.vel.y > 0:  self.rect.bottom = wall.rect.top
                else:               self.rect.top    = wall.rect.bottom

    # ------------------------------------------------------------------
    def _redraw(self) -> None:
        R  = self._R
        cx = cy = R + 3

        self.image.fill((0, 0, 0, 0))

        # Sword (drawn behind body so it appears to extend from the hand)
        if self.attack_anim_t > 0:
            sword_tip = (
                cx + int(self.facing.x * (R + 20)),
                cy + int(self.facing.y * (R + 20)),
            )
            pygame.draw.line(self.image, SWORD_COLOR, (cx, cy), sword_tip, 4)
            pygame.draw.circle(self.image, YELLOW, sword_tip, 3)

        # Body – flash white during invincibility frames
        flashing = self.invincible_t > 0 and int(self.invincible_t * 8) % 2 == 0
        body_col = HIT_RED if flashing else PLAYER_COLOR
        pygame.draw.circle(self.image, body_col, (cx, cy), R)
        pygame.draw.circle(self.image, PLAYER_DARK, (cx, cy), R, 2)

        # Eye – shows which way the player is facing
        ex = cx + int(self.facing.x * (R - 4))
        ey = cy + int(self.facing.y * (R - 4))
        pygame.draw.circle(self.image, WHITE, (ex, ey), 3)


# ---------------------------------------------------------------------------
# Enemy  (green slime with patrol → chase → attack AI)
# ---------------------------------------------------------------------------

_IDLE   = "idle"
_PATROL = "patrol"
_CHASE  = "chase"
_ATTACK = "attack"


class Enemy(pygame.sprite.Sprite):
    def __init__(self, game: "Game", x: int, y: int) -> None:
        super().__init__(game.all_sprites, game.enemies)
        self.game = game

        R = ENEMY_RADIUS
        self._R   = R
        size      = R * 2 + 6
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(center=(x, y))

        self.pos    = pygame.Vector2(x, y)
        self.vel    = pygame.Vector2()

        self.health     = ENEMY_MAX_HEALTH
        self.max_health = ENEMY_MAX_HEALTH

        self.state        = _IDLE
        self.state_timer  = 0.0
        self.patrol_vel   = pygame.Vector2()
        self.attack_cd    = 0.0
        self.anim_phase   = random.uniform(0, math.tau)   # bobbing offset

        # Death animation
        self.dead          = False
        self._death_t      = 0.0
        self._DEATH_DUR    = 0.35

    # ------------------------------------------------------------------
    def take_damage(self, amount: int, knockback: pygame.Vector2 | None = None) -> None:
        if self.dead:
            return
        self.health = max(0, self.health - amount)
        if knockback is not None:
            push = knockback * 28
            self.pos += push
            self.rect.center = (int(self.pos.x), int(self.pos.y))
            self._resolve_walls("x")
            self._resolve_walls("y")
            self.pos = pygame.Vector2(self.rect.center)
        if self.health <= 0:
            self.dead       = True
            self._death_t   = self._DEATH_DUR
            for _ in range(8):
                Particle(self.game, self.pos.copy(), ENEMY_COLOR)

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if self.dead:
            self._death_t -= dt
            if self._death_t <= 0:
                self.kill()
            else:
                self._redraw_death()
            return

        self.anim_phase   += dt * 3.0
        self.attack_cd     = max(0.0, self.attack_cd  - dt)
        self.state_timer   = max(0.0, self.state_timer - dt)

        player   = self.game.player
        to_player = player.pos - self.pos
        dist     = to_player.length() or 0.001

        # ── State machine ────────────────────────────────────────────
        if self.state == _IDLE:
            if dist < ENEMY_DETECT_RADIUS:
                self.state = _CHASE
            elif self.state_timer <= 0:
                self.state       = _PATROL
                angle            = random.uniform(0, math.tau)
                self.patrol_vel  = pygame.Vector2(math.cos(angle), math.sin(angle))
                self.state_timer = random.uniform(1.0, 2.5)

        elif self.state == _PATROL:
            if dist < ENEMY_DETECT_RADIUS:
                self.state = _CHASE
            elif self.state_timer <= 0:
                self.state       = _IDLE
                self.state_timer = random.uniform(0.5, 1.5)

        elif self.state == _CHASE:
            if dist > ENEMY_DETECT_RADIUS * 1.5:
                self.state = _IDLE
            elif dist < ENEMY_ATTACK_RANGE:
                self.state = _ATTACK

        elif self.state == _ATTACK:
            if dist > ENEMY_ATTACK_RANGE * 1.8:
                self.state = _CHASE
            elif self.attack_cd <= 0:
                player.take_damage(ENEMY_DAMAGE)
                self.attack_cd = ENEMY_ATTACK_COOLDOWN

        # ── Velocity ─────────────────────────────────────────────────
        self.vel.update(0, 0)
        if self.state == _PATROL:
            self.vel = pygame.Vector2(self.patrol_vel)
        elif self.state == _CHASE:
            self.vel = to_player / dist   # normalised

        self._move(dt)
        self._redraw()

    # ------------------------------------------------------------------
    def _move(self, dt: float) -> None:
        speed = ENEMY_SPEED if self.state not in (_ATTACK,) else 0

        self.pos.x      += self.vel.x * speed * dt
        self.rect.centerx = round(self.pos.x)
        self._resolve_walls("x")
        self.pos.x = self.rect.centerx

        self.pos.y      += self.vel.y * speed * dt
        self.rect.centery = round(self.pos.y)
        self._resolve_walls("y")
        self.pos.y = self.rect.centery

    def _resolve_walls(self, axis: str) -> None:
        for wall in pygame.sprite.spritecollide(self, self.game.walls, False):
            if axis == "x":
                if self.rect.centerx < wall.rect.centerx:
                    self.rect.right = wall.rect.left
                else:
                    self.rect.left  = wall.rect.right
            else:
                if self.rect.centery < wall.rect.centery:
                    self.rect.bottom = wall.rect.top
                else:
                    self.rect.top    = wall.rect.bottom

    # ------------------------------------------------------------------
    def _redraw(self) -> None:
        R  = self._R
        cx = cy = R + 3

        self.image.fill((0, 0, 0, 0))

        bob = int(math.sin(self.anim_phase) * 2)

        # Aggro tint when chasing / attacking
        if self.state in (_CHASE, _ATTACK):
            bc = (min(255, ENEMY_COLOR[0] + 50), max(0, ENEMY_COLOR[1] - 40), ENEMY_COLOR[2])
        else:
            bc = ENEMY_COLOR

        # Blob body (squash-stretch with bob)
        body = pygame.Rect(cx - R, cy - R + bob, R * 2, R * 2 - abs(bob))
        pygame.draw.ellipse(self.image, bc, body)
        pygame.draw.ellipse(self.image, ENEMY_DARK, body, 2)

        # Eyes
        ey = cy - 2 + bob
        pygame.draw.circle(self.image, (20, 20, 20), (cx - 4, ey), 3)
        pygame.draw.circle(self.image, (20, 20, 20), (cx + 4, ey), 3)
        pygame.draw.circle(self.image, WHITE, (cx - 3, ey - 1), 1)
        pygame.draw.circle(self.image, WHITE, (cx + 5, ey - 1), 1)

        # Mini health-bar above the enemy
        hp_ratio = self.health / self.max_health
        bx = cx - ENEMY_HP_W // 2
        by = cy - R - 9 + bob
        pygame.draw.rect(self.image, DARK_GRAY,
                         (bx, by, ENEMY_HP_W, ENEMY_HP_H))
        bar_col = GREEN if hp_ratio > 0.5 else RED
        pygame.draw.rect(self.image, bar_col,
                         (bx, by, max(1, int(ENEMY_HP_W * hp_ratio)), ENEMY_HP_H))

    def _redraw_death(self) -> None:
        R  = self._R
        cx = cy = R + 3
        self.image.fill((0, 0, 0, 0))
        t   = self._death_t / self._DEATH_DUR   # 1 → 0
        r   = max(1, int(R * t))
        col = (255, int(80 * t), int(80 * t))
        pygame.draw.circle(self.image, col, (cx, cy), r)
