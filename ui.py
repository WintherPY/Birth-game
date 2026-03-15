"""
ui.py – HUD and overlay rendering helpers.
"""

import pygame
from settings import (
    DARK_GRAY, GREEN, GRAY, HUD_PAD, HP_BAR_H, HP_BAR_W,
    LIGHT_GRAY, RED, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE, YELLOW,
)


def draw_hud(
    screen: pygame.Surface,
    player,
    total_enemies: int,
    kills: int,
    font: pygame.font.Font,
) -> None:
    """Health bar + kill counter in the top-left corner."""
    # ── Health bar ────────────────────────────────────────────────────
    bg_rect = pygame.Rect(HUD_PAD, HUD_PAD, HP_BAR_W, HP_BAR_H)
    pygame.draw.rect(screen, DARK_GRAY, bg_rect, border_radius=4)

    hp_ratio = player.health / player.max_health
    if hp_ratio > 0.5:
        bar_col = GREEN
    elif hp_ratio > 0.25:
        bar_col = YELLOW
    else:
        bar_col = RED

    fg_w = max(1, int(HP_BAR_W * hp_ratio))
    fg_rect = pygame.Rect(HUD_PAD, HUD_PAD, fg_w, HP_BAR_H)
    pygame.draw.rect(screen, bar_col, fg_rect, border_radius=4)
    pygame.draw.rect(screen, GRAY, bg_rect, 1, border_radius=4)

    # ── Text labels ───────────────────────────────────────────────────
    hp_surf = font.render(
        f"HP  {player.health} / {player.max_health}", True, WHITE
    )
    screen.blit(hp_surf, (HUD_PAD, HUD_PAD + HP_BAR_H + 4))

    kill_surf = font.render(
        f"Kills  {kills} / {total_enemies}", True, WHITE
    )
    screen.blit(kill_surf, (HUD_PAD, HUD_PAD + HP_BAR_H + 26))


def draw_controls(screen: pygame.Surface, font: pygame.font.Font) -> None:
    """Tiny control hints in the bottom-right corner."""
    lines = ["WASD – Move", "LMB / Space – Attack", "Esc – Quit"]
    for i, text in enumerate(lines):
        surf = font.render(text, True, LIGHT_GRAY)
        x = SCREEN_WIDTH  - surf.get_width()  - HUD_PAD
        y = SCREEN_HEIGHT - HUD_PAD - (len(lines) - i) * (surf.get_height() + 2)
        screen.blit(surf, (x, y))


def _dark_overlay(screen: pygame.Surface, alpha: int = 160) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, alpha))
    screen.blit(overlay, (0, 0))


def draw_game_over(
    screen: pygame.Surface,
    font_lg: pygame.font.Font,
    font_sm: pygame.font.Font,
) -> None:
    _dark_overlay(screen)
    cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

    title = font_lg.render("GAME OVER", True, RED)
    screen.blit(title, title.get_rect(center=(cx, cy - 40)))

    hint = font_sm.render("Press  R  to restart", True, LIGHT_GRAY)
    screen.blit(hint, hint.get_rect(center=(cx, cy + 20)))


def draw_victory(
    screen: pygame.Surface,
    font_lg: pygame.font.Font,
    font_sm: pygame.font.Font,
    kills: int,
) -> None:
    _dark_overlay(screen)
    cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

    title = font_lg.render("VICTORY!", True, YELLOW)
    screen.blit(title, title.get_rect(center=(cx, cy - 50)))

    sub = font_sm.render(f"All {kills} enemies defeated!", True, GREEN)
    screen.blit(sub, sub.get_rect(center=(cx, cy + 4)))

    hint = font_sm.render("Press  R  to play again", True, LIGHT_GRAY)
    screen.blit(hint, hint.get_rect(center=(cx, cy + 34)))
