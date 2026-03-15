# ── Window ────────────────────────────────────────────────────────────────────
TITLE         = "Birth \u2013 2D ARPG Prototype"
SCREEN_WIDTH  = 800
SCREEN_HEIGHT = 600
FPS           = 60

# ── Tile ──────────────────────────────────────────────────────────────────────
TILESIZE = 32

# ── Colours ───────────────────────────────────────────────────────────────────
WHITE      = (255, 255, 255)
BLACK      = (  0,   0,   0)
RED        = (200,  50,  50)
GREEN      = ( 60, 180,  60)
YELLOW     = (230, 210,  50)
GRAY       = (130, 130, 130)
DARK_GRAY  = ( 45,  45,  45)
LIGHT_GRAY = (200, 200, 200)

GRASS_COLOR = ( 72, 118,  54)
GRASS_DARK  = ( 55,  92,  42)
WALL_COLOR  = ( 95,  72,  48)
WALL_DARK   = ( 65,  50,  35)

PLAYER_COLOR = ( 65, 125, 200)
PLAYER_DARK  = ( 45,  90, 160)
SWORD_COLOR  = (210, 195, 140)

ENEMY_COLOR = ( 80, 170,  80)
ENEMY_DARK  = ( 50, 130,  50)
HIT_RED     = (255,  80,  80)

# ── Player ────────────────────────────────────────────────────────────────────
PLAYER_SPEED           = 200   # pixels / second
PLAYER_MAX_HEALTH      = 100
PLAYER_DAMAGE          = 25
PLAYER_ATTACK_RANGE    = 50    # attack hit-distance from player centre
PLAYER_ATTACK_COOLDOWN = 0.5   # seconds between attacks
PLAYER_INVINCIBLE_DUR  = 0.8   # seconds of i-frames after hit
PLAYER_RADIUS          = 11    # collision / visual radius

# ── Enemy ─────────────────────────────────────────────────────────────────────
ENEMY_SPEED           = 72
ENEMY_MAX_HEALTH      = 50
ENEMY_DAMAGE          = 10
ENEMY_DETECT_RADIUS   = 220    # px – triggers chase
ENEMY_ATTACK_RANGE    = 40     # px – triggers attack
ENEMY_ATTACK_COOLDOWN = 1.2    # seconds between attacks
ENEMY_RADIUS          = 11

# Enemy mini-health-bar (drawn on the sprite surface itself)
ENEMY_HP_W = 36
ENEMY_HP_H = 5

# ── HUD ───────────────────────────────────────────────────────────────────────
HUD_PAD  = 12
HP_BAR_W = 200
HP_BAR_H = 18
