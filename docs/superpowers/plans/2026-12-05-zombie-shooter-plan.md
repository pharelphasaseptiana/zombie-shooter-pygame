# Implementation Plan: Zombie Shooter Pygame

Each milestone maps to one or more atomic Git commits (8 total commits >= 5 minimum) with TDD verification.

1. **Commit 1 (`docs`)**: Project docs (`REQUIREMENTS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `CONTEXT.md`, spec, plan, `.gitignore`, `README.md`).
2. **Commit 2 (`assets & settings`)**: `settings.py` (constants, HUD palette, `WEAPONS`, layers) and `assets_gen.py` + generated `img/`, `maps/level1.tmx`, `maps/tileset.png`, `snd/`, `music/`, plus `tests/test_settings_and_assets.py`.
3. **Commit 3 (`tilemap & camera`)**: `tilemap.py` (`TiledMap`, `Camera`, `collide_hit_rect`) + `tests/test_tilemap.py`.
4. **Commit 4 (`player & movement`)**: `sprites.py` (`Player`, `Obstacle`, `collide_with_walls`, `hit_rect` rotation fix) + `tests/test_player_collision.py`.
5. **Commit 5 (`zombies & AI`)**: `Mob` sprite with `DETECT_RADIUS`, `avoid_mobs()`, wall collision, and health bar + `tests/test_mob_ai.py`.
6. **Commit 6 (`weapons, shooting & items`)**: `Bullet`, `WEAPONS` (`pistol`, `shotgun`), `Item` (`health`, `shotgun`) with `pytweening` bobbing + `tests/test_combat_and_items.py`.
7. **Commit 7 (`effects & audio`)**: `MuzzleFlash`, `splat` stain on `map_img`, player `DAMAGE_ALPHA` flash, mixer channel SFX & BGM loading + `tests/test_effects_and_audio.py`.
8. **Commit 8 (`game loop, screens, screenshots & tutorial`)**: `main.py` (`Game` loop, Start/Pause/Victory/Game Over screens, HUD), full smoke test `tests/test_game_smoke.py`, live gameplay screenshots, and Word/PDF tutorial docs.
