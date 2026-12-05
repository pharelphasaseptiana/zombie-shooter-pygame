# Project Requirements: Top-Down Zombie Shooter (Tugas 1 Pemrograman Game)

## Source Brief
- Course Assignment: `TUGAS 1 PEMROGRAMAN GAME` (`tugas_1.pdf`)
- Reference Videos:
  - Video 1: Clear Code — *The ultimate introduction to Pygame* (`https://youtu.be/AY9MnQ4x3zk`)
  - Playlist: KidsCanCode — *Game Development with Pygame* (`https://youtube.com/playlist?list=PLsk-HSGFjnaH5yghzu7PcOzm9NhsW0Urw`)
- Selected Game: **Tile-Based Top-Down Zombie Shooter** (KidsCanCode Playlist Parts 1–22, videos 37–58).

## Functional Requirements
1. **Pygame Window & Game Loop**: 1024x768 window at 60 FPS using delta-time (`dt`) physics.
2. **Tiled Map (`.tmx`) & Camera**: Load multi-layer Tiled map via `pytmx` with wall obstacle objects, spawn points, and bounded scrolling `Camera`.
3. **Player Mechanics**: Smooth rotated movement (`WASD` / Arrow keys), wall collision via dedicated `hit_rect` (including Part 15 initialization bugfix), health bar (`0–100`), damage alpha flash, and weapon switching/upgrades (`pistol`, `shotgun`).
4. **Shooting & Weapons**: Barrel-offset bullet spawn with spread, kickback, muzzle flash (`MuzzleFlash`), and per-weapon fire rate/damage/lifetime.
5. **Zombie AI & Combat**: `DETECT_RADIUS` aggro, steering toward player, `avoid_mobs()` separation, knockback on hit, overhead damaged health bars, persistent `splat` stain on death.
6. **Items & Tweening**: `health` (medkit) and `shotgun` pickups animated with `pytweening.easeInOutSine`.
7. **Audio**: Multi-channel Pygame mixer SFX (gunshots, zombie groan/hit/splat, player pain, item pickup) and looping background music.
8. **Screens & HUD**: Start screen, Pause dim overlay (`P`/`Esc`), live HUD (health bar, weapon badge, zombies remaining, score), Victory (0 zombies left) and Game Over screens with clean restart.

## Assignment Deliverable Requirements
- Python source code hosted on GitHub (`https://github.com/pharelphasaseptiana/zombie-shooter-pygame`) with **minimum 5 commits** (target: 8 progressive commits).
- Step-by-step tutorial document in Word (`.docx`) and PDF (`.pdf`) containing code examples, live running screenshots, and the GitHub repository link.
