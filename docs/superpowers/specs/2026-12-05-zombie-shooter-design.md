# Design Specification: Zombie Shooter Pygame

**Date:** 2026-12-05  
**Target Repo:** `https://github.com/pharelphasaseptiana/zombie-shooter-pygame`

## 1. Intent & Goals
Implement a complete, polished Top-Down Zombie Shooter in Python/Pygame following the KidsCanCode *Tile-based game* series (Parts 1–22), structured in progressive commits (>= 5 commits) and documented in a step-by-step Indonesian tutorial (`.docx` + `.pdf`).

## 2. Approaches Considered
- **Approach A — Tile-Based Zombie Shooter (`pygame` + `pytmx` + `pytweening`) [Selected]**: Full `.tmx` tilemap, camera, 2 weapons, zombie AI, tweening items, SFX/music, start/pause/victory/game-over states. Best showcase of game programming concepts.
- **Approach B — Shmup! (`pygame` only)**: Simpler vertical arcade shooter; lacks tilemaps, camera scrolling, and vector steering.
- **Approach C — Pixel Runner (`pygame` only)**: Single-file endless runner; less architectural depth for a semester game programming project.

## 3. Core Architecture & Controls
- **Display**: `1024x768`, 60 FPS, `pygame.sprite.LayeredUpdates` for clean z-ordering (`WALL_LAYER=1`, `ITEMS_LAYER=1`, `PLAYER_LAYER=2`, `MOB_LAYER=2`, `BULLET_LAYER=3`, `EFFECTS_LAYER=4`).
- **Controls**:
  - `W` / `Up`: Move forward, `S` / `Down`: Move backward
  - `A` / `Left`: Rotate counter-clockwise, `D` / `Right`: Rotate clockwise
  - `Space` or Left Mouse Button: Fire active weapon (`pistol` or `shotgun`)
  - `P` or `Escape`: Pause / Resume overlay
  - Any key on Start / Victory / Game Over screen: Start / Restart
- **Bugfixes Incorporated from Video Series**:
  - Initialize `self.rect.center = self.pos` and `self.hit_rect.center = self.pos` in `Player.__init__` and `Mob.__init__` before first collision pass (fixes Part 15 edge-wall teleport bug).
  - Regenerate `self.map_img = self.map.make_map()` inside `Game.new()` so zombie blood splats reset on restart (Part 22).
  - Iterate per-bullet damage in `pygame.sprite.groupcollide(mobs, bullets, False, True)` so multi-pellet shotgun hits apply full cumulative damage (Part 22).

## 4. UI/UX Design Tokens
- HUD Dark Card `#1E1E23` with Border `#1E293B` and Foreground `#F8FAFC`
- Health Bar thresholds: `>= 60%` `#22C55E`, `30%–59%` `#F59E0B`, `< 30%` `#EF4444`
- Accent `#3B82F6` for weapon indicator & active UI highlights
