# Birth – 2D ARPG Prototype

A top-down action RPG prototype built with Python + Pygame.

## Features

| Feature | Details |
|---|---|
| **Player movement** | WASD / arrow keys |
| **Mouse-aimed melee** | Left-click or Space swings a sword toward the cursor |
| **Enemy AI** | Green slimes patrol, detect the player, chase, and attack |
| **Health system** | Player HP bar (HUD); per-enemy mini-bar above each slime |
| **Scrolling camera** | Smooth follow-cam clamped to map bounds |
| **Particles** | Burst effect on enemy death |
| **Game states** | Playing → Game Over (player dies) or Victory (all enemies cleared) |

## Quick start

```bash
pip install -r requirements.txt
python main.py
```

## Controls

| Key / Button | Action |
|---|---|
| `W A S D` / Arrow keys | Move |
| Left-click / `Space` | Attack (aimed at mouse cursor) |
| `R` | Restart after Game Over or Victory |
| `Esc` | Quit |

## Project layout

```
Birth-game/
├── main.py        – entry point
├── game.py        – Camera + main Game class (loop, states, rendering)
├── sprites.py     – Wall, Player, Enemy, Particle sprite classes
├── tilemap.py     – tile-map definition, pre-rendered surface, spawn extraction
├── ui.py          – HUD health bar, kill counter, game-over / victory overlays
├── settings.py    – all constants and colour palettes
└── requirements.txt
```
