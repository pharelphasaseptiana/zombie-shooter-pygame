# System Architecture: Zombie Shooter Pygame

## Directory Layout
```
zombie-shooter-pygame/
├── main.py                  # Game controller, loop, HUD, Start/Pause/GameOver screens
├── settings.py              # Constants, palette tokens, WEAPONS config, layer indices
├── sprites.py               # Player, Mob, Bullet, Obstacle, Item, MuzzleFlash, collisions
├── tilemap.py               # TiledMap (pytmx loader), Camera, collide_hit_rect
├── assets_gen.py            # Deterministic generator for sprites, tileset, TMX map, WAV SFX/BGM
├── maps/                    # Tiled .tmx level and tileset.png
├── img/                     # Player, zombie, bullet, muzzle, medkit, shotgun, splat PNGs
├── snd/                     # Synthesized WAV sound effects
├── music/                   # Looping background WAV track
├── tests/                   # Automated unittest suite (physics, TMX, weapons, AI, smoke loop)
└── docs/                    # Specs, plans, architecture, context, and tutorial docs
```

## Runtime Data Flow
1. `Game.load_data()` loads fonts, sprite PNGs, `WEAPONS` / `ITEM_IMAGES`, sound effects, and background music.
2. `Game.new()` parses `maps/level1.tmx` via `TiledMap`, renders the static background surface (`map_img`), instantiates `Player`, `Mob`, `Obstacle`, and `Item` sprites from TMX object layers, and initializes `Camera`.
3. Each frame (`60 FPS`, `dt = clock.tick(FPS) / 1000.0`):
   - `events()` handles quit, `P`/`Esc` pause toggle, and screenshot shortcut (`F12`).
   - `update()` updates `all_sprites` (`LayeredUpdates`), checks `player` vs `items`, `mobs` vs `bullets` (per-bullet damage), `player` vs `mobs` (damage + knockback), and triggers Victory or Game Over transitions.
   - `draw()` blits `map_img` through `camera.apply_rect()`, draws sorted sprites through `camera.apply()`, renders zombie HP bars, night/HUD overlay, and calls `pygame.display.flip()`.
