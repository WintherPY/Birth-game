"""
tilemap.py – tile-map definition, pre-rendered surface, and spawn extraction.

Map legend
  W  wall tile
  .  floor tile
  P  player spawn (converted to floor after parsing)
  E  enemy spawn  (converted to floor after parsing)

Each row must be exactly MAP_COLS characters wide.
"""

import pygame
from settings import TILESIZE, GRASS_COLOR, GRASS_DARK, WALL_COLOR, WALL_DARK

# ---------------------------------------------------------------------------
# Map data  (30 columns × 22 rows)
# ---------------------------------------------------------------------------
MAP_COLS = 30

def _r(interior: str) -> str:
    """Wrap a 28-char interior string with W borders → 30-char row."""
    assert len(interior) == MAP_COLS - 2, (
        f"Interior must be {MAP_COLS - 2} chars, got {len(interior)}: {interior!r}"
    )
    return "W" + interior + "W"


TILEMAP: list[str] = [
    "W" * MAP_COLS,                                   # row  0
    _r("." * 28),                                     # row  1
    _r("..WW..E..........E....WW...."),                # row  2
    _r("..W.....................W..."),                 # row  3
    _r("." * 28),                                     # row  4
    _r(".........E.................."),                 # row  5
    _r("." * 28),                                     # row  6
    _r("....WWW....................."),                 # row  7
    _r("." * 28),                                     # row  8
    _r("..............P............."),                # row  9  ← player start
    _r("." * 28),                                     # row 10
    _r(".....E.................E...."),                # row 11
    _r("." * 28),                                     # row 12
    _r(".......WWWW................."),                # row 13
    _r("." * 28),                                     # row 14
    _r("...E.................E......"),                # row 15
    _r("." * 28),                                     # row 16
    _r("....WW.............WW......."),                # row 17
    _r("....W...............W......."),                # row 18
    _r("." * 28),                                     # row 19
    _r("...E.............E.........."),                # row 20
    "W" * MAP_COLS,                                   # row 21
]


class TileMap:
    """Pre-rendered tile map with wall rects and spawn-point lists."""

    def __init__(self) -> None:
        self.tile_w = MAP_COLS
        self.tile_h = len(TILEMAP)
        self.pixel_w = self.tile_w * TILESIZE
        self.pixel_h = self.tile_h * TILESIZE

        self.wall_rects:   list[pygame.Rect] = []
        self.player_spawn: tuple[int, int] | None = None
        self.enemy_spawns: list[tuple[int, int]] = []

        self._parse()
        self.surface = self._render()

    # ------------------------------------------------------------------
    def _parse(self) -> None:
        for row_i, row in enumerate(TILEMAP):
            for col_i, tile in enumerate(row):
                cx = col_i * TILESIZE + TILESIZE // 2
                cy = row_i * TILESIZE + TILESIZE // 2
                if tile == "W":
                    self.wall_rects.append(
                        pygame.Rect(col_i * TILESIZE, row_i * TILESIZE, TILESIZE, TILESIZE)
                    )
                elif tile == "P":
                    self.player_spawn = (cx, cy)
                elif tile == "E":
                    self.enemy_spawns.append((cx, cy))

    def _render(self) -> pygame.Surface:
        surf = pygame.Surface((self.pixel_w, self.pixel_h))
        for row_i, row in enumerate(TILEMAP):
            for col_i, tile in enumerate(row):
                rect = pygame.Rect(col_i * TILESIZE, row_i * TILESIZE, TILESIZE, TILESIZE)
                if tile == "W":
                    pygame.draw.rect(surf, WALL_COLOR, rect)
                    # subtle 3-D bevel
                    pygame.draw.line(surf, WALL_DARK, rect.bottomleft, rect.bottomright, 3)
                    pygame.draw.line(surf, WALL_DARK, rect.topright, rect.bottomright, 3)
                else:
                    color = GRASS_COLOR if (row_i + col_i) % 2 == 0 else GRASS_DARK
                    pygame.draw.rect(surf, color, rect)
        return surf

    # ------------------------------------------------------------------
    def draw(self, screen: pygame.Surface, cam_offset: pygame.Vector2) -> None:
        screen.blit(self.surface, (-int(cam_offset.x), -int(cam_offset.y)))
