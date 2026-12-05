"""Global constants, UI palette tokens, weapon definitions, and asset paths."""

from pygame.math import Vector2
import pygame

# Display & Timing
WIDTH = 1024
HEIGHT = 768
FPS = 60
TITLE = "Outbreak Sector — Zombie Survival Shooter"
TILESIZE = 64
GRIDWIDTH = WIDTH / TILESIZE
GRIDHEIGHT = HEIGHT / TILESIZE
MAP_FILE = "level1.tmx"

# Tactical HUD / Dark UI Color Palette (RGB)
WHITE = (248, 250, 252)
BLACK = (11, 11, 16)
DARKGREY = (30, 30, 35)
LIGHTGREY = (148, 163, 184)
BORDER_COLOR = (30, 41, 59)
GREEN = (34, 197, 94)
YELLOW = (245, 158, 11)
RED = (239, 68, 68)
BLUE = (59, 130, 246)
BROWN = (120, 81, 45)
CYAN = (34, 211, 238)
BGCOLOR = BROWN

# Player settings
PLAYER_HEALTH = 100
PLAYER_SPEED = 280
PLAYER_ROT_SPEED = 250
PLAYER_IMG = "player.png"
PLAYER_SHOTGUN_IMG = "player_shotgun.png"
PLAYER_HIT_RECT = pygame.Rect(0, 0, 35, 35)
BARREL_OFFSET = Vector2(28, 10)

# Weapon configurations (Parts 9, 20, 22)
WEAPONS = {
    "pistol": {
        "bullet_speed": 520,
        "bullet_lifetime": 1000,
        "rate": 250,
        "kickback": 180,
        "spread": 4,
        "damage": 15,
        "bullet_size": "lg",
        "bullet_count": 1,
    },
    "shotgun": {
        "bullet_speed": 460,
        "bullet_lifetime": 520,
        "rate": 850,
        "kickback": 320,
        "spread": 18,
        "damage": 9,
        "bullet_size": "sm",
        "bullet_count": 12,
    },
}

# Bullet & Effects
BULLET_IMG = "bullet.png"
BULLET_SM_IMG = "bullet_sm.png"
MUZZLE_FLASH_IMG = "muzzle_flash.png"
SPLAT_IMG = "splat.png"
FLASH_DURATION = 45
DAMAGE_ALPHA = [i for i in range(0, 255, 55)]
NIGHT_COLOR = (22, 24, 34)
LIGHT_RADIUS = (520, 520)

# Mob (Zombie) settings
MOB_IMG = "zombie.png"
MOB_SPEEDS = [140, 115, 95, 130]
MOB_HIT_RECT = pygame.Rect(0, 0, 34, 34)
MOB_HEALTH = 100
MOB_DAMAGE = 10
MOB_KNOCKBACK = 20
AVOID_RADIUS = 50
DETECT_RADIUS = 420

# Layer indices for LayeredUpdates
WALL_LAYER = 1
ITEMS_LAYER = 1
PLAYER_LAYER = 2
MOB_LAYER = 2
BULLET_LAYER = 3
EFFECTS_LAYER = 4

# Items & Tweening
ITEM_IMAGES = {
    "health": "medkit.png",
    "shotgun": "shotgun_pickup.png",
}
HEALTH_PACK_AMOUNT = 25
BOB_RANGE = 15
BOB_SPEED = 0.4

# Audio filenames
BG_MUSIC = "bgm.wav"
PLAYER_HIT_SOUND = "player_hit.wav"
ZOMBIE_MOAN_SOUNDS = ["zombie_groan.wav"]
ZOMBIE_HIT_SOUNDS = ["zombie_hit.wav"]
WEAPON_SOUNDS = {
    "pistol": ["pistol.wav"],
    "shotgun": ["shotgun.wav"],
}
EFFECT_SOUNDS = {
    "level_start": "pickup_weapon.wav",
    "health_up": "pickup_health.wav",
    "gun_pickup": "pickup_weapon.wav",
    "zombie_die": "zombie_die.wav",
}
