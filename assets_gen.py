"""Deterministic generator for sprites, Tiled TMX map, tileset, and WAV audio."""

import math
import pathlib
import random
import struct
import wave
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFilter


ROOT = pathlib.Path(__file__).resolve().parent
IMG_DIR = ROOT / "img"
MAP_DIR = ROOT / "maps"
SND_DIR = ROOT / "snd"
MUSIC_DIR = ROOT / "music"

TILESIZE = 64
MAP_COLS = 32
MAP_ROWS = 24


def _aa_canvas(size_w: int, size_h: int, scale: int = 4) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (size_w * scale, size_h * scale), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _finish_aa(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def generate_sprites() -> None:
    """Create crisp top-down PNG sprites facing RIGHT (0 degrees)."""
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    s = 4

    # 1. Player (pistol) & Player (shotgun)
    for filename, is_shotgun in [("player.png", False), ("player_shotgun.png", True)]:
        w = 64 if is_shotgun else 56
        h = 48
        img, d = _aa_canvas(w, h, s)
        # Drop shadow
        d.ellipse([8 * s, 8 * s, 40 * s, 42 * s], fill=(0, 0, 0, 85))
        # Tactical shoulders / vest
        d.rounded_rectangle([10 * s, 7 * s, 36 * s, 41 * s], radius=9 * s, fill=(30, 58, 138), outline=(15, 23, 42), width=2 * s)
        d.rounded_rectangle([14 * s, 12 * s, 33 * s, 36 * s], radius=6 * s, fill=(59, 130, 246))
        # Extended arms holding weapon pointing RIGHT
        d.rounded_rectangle([24 * s, 27 * s, 42 * s, 35 * s], radius=3 * s, fill=(226, 178, 139), outline=(15, 23, 42), width=s)
        d.rounded_rectangle([24 * s, 13 * s, 38 * s, 21 * s], radius=3 * s, fill=(226, 178, 139), outline=(15, 23, 42), width=s)
        # Weapon barrel
        if is_shotgun:
            d.rounded_rectangle([32 * s, 24 * s, 61 * s, 31 * s], radius=2 * s, fill=(71, 85, 105), outline=(15, 23, 42), width=s)
            d.rectangle([38 * s, 25 * s, 47 * s, 30 * s], fill=(120, 81, 45))
            d.rectangle([57 * s, 25 * s, 62 * s, 29 * s], fill=(203, 213, 225))
        else:
            d.rounded_rectangle([36 * s, 26 * s, 53 * s, 32 * s], radius=2 * s, fill=(51, 65, 85), outline=(15, 23, 42), width=s)
            d.rectangle([49 * s, 27 * s, 54 * s, 31 * s], fill=(148, 163, 184))
        # Tactical helmet / head
        d.ellipse([12 * s, 12 * s, 34 * s, 36 * s], fill=(226, 232, 240), outline=(15, 23, 42), width=2 * s)
        d.arc([14 * s, 14 * s, 32 * s, 34 * s], start=-60, end=60, fill=(56, 189, 248), width=3 * s)
        _finish_aa(img, w, h).save(IMG_DIR / filename)

    # 2. Zombie sprite (facing RIGHT)
    img, d = _aa_canvas(54, 48, s)
    d.ellipse([6 * s, 8 * s, 38 * s, 42 * s], fill=(0, 0, 0, 85))
    # Outstretched zombie arms
    d.rounded_rectangle([24 * s, 8 * s, 50 * s, 16 * s], radius=3 * s, fill=(132, 204, 22), outline=(20, 40, 15), width=s)
    d.rounded_rectangle([24 * s, 32 * s, 50 * s, 40 * s], radius=3 * s, fill=(132, 204, 22), outline=(20, 40, 15), width=s)
    # Tattered torso
    d.rounded_rectangle([9 * s, 8 * s, 33 * s, 40 * s], radius=8 * s, fill=(63, 98, 18), outline=(20, 40, 15), width=2 * s)
    d.ellipse([21 * s, 16 * s, 28 * s, 24 * s], fill=(153, 27, 27, 210))
    # Head
    d.ellipse([13 * s, 12 * s, 35 * s, 36 * s], fill=(163, 230, 53), outline=(20, 40, 15), width=2 * s)
    d.ellipse([27 * s, 18 * s, 31 * s, 22 * s], fill=(220, 38, 38))
    d.ellipse([27 * s, 26 * s, 31 * s, 30 * s], fill=(220, 38, 38))
    _finish_aa(img, 54, 48).save(IMG_DIR / "zombie.png")

    # 3. Bullets (large & small)
    for name, bw, bh in [("bullet.png", 18, 8), ("bullet_sm.png", 12, 6)]:
        img, d = _aa_canvas(bw, bh, s)
        d.rounded_rectangle([0, 0, bw * s - 1, bh * s - 1], radius=(bh * s) // 2, fill=(245, 158, 11, 220))
        d.rounded_rectangle([2 * s, s, (bw - 2) * s, (bh - 1) * s], radius=s, fill=(254, 240, 138))
        _finish_aa(img, bw, bh).save(IMG_DIR / name)

    # 4. Muzzle flash
    img, d = _aa_canvas(48, 48, s)
    cx = cy = 24 * s
    pts = []
    for i in range(12):
        ang = i * math.pi / 6
        r = 22 * s if i % 2 == 0 else 8 * s
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    d.polygon(pts, fill=(251, 146, 60, 210))
    d.ellipse([14 * s, 14 * s, 34 * s, 34 * s], fill=(254, 249, 195, 245))
    img = img.filter(ImageFilter.GaussianBlur(radius=1.5))
    _finish_aa(img, 48, 48).save(IMG_DIR / "muzzle_flash.png")

    # 5. Medkit pickup
    img, d = _aa_canvas(36, 36, s)
    d.rounded_rectangle([3 * s, 5 * s, 33 * s, 33 * s], radius=5 * s, fill=(0, 0, 0, 90))
    d.rounded_rectangle([2 * s, 3 * s, 32 * s, 31 * s], radius=5 * s, fill=(248, 250, 252), outline=(30, 41, 59), width=2 * s)
    d.rectangle([14 * s, 8 * s, 20 * s, 26 * s], fill=(239, 68, 68))
    d.rectangle([8 * s, 14 * s, 26 * s, 20 * s], fill=(239, 68, 68))
    _finish_aa(img, 36, 36).save(IMG_DIR / "medkit.png")

    # 6. Shotgun pickup
    img, d = _aa_canvas(54, 26, s)
    d.rounded_rectangle([2 * s, 3 * s, 52 * s, 23 * s], radius=5 * s, fill=(15, 23, 42, 180), outline=(59, 130, 246), width=s)
    d.polygon([(6 * s, 17 * s), (17 * s, 13 * s), (17 * s, 19 * s), (7 * s, 21 * s)], fill=(146, 64, 14))
    d.rectangle([16 * s, 10 * s, 48 * s, 15 * s], fill=(203, 213, 225))
    d.rectangle([24 * s, 14 * s, 37 * s, 18 * s], fill=(146, 64, 14))
    _finish_aa(img, 54, 26).save(IMG_DIR / "shotgun_pickup.png")

    # 7. Blood splat (green zombie ooze)
    rng = random.Random(42)
    img, d = _aa_canvas(64, 64, s)
    for _ in range(18):
        ox = rng.randint(14, 50) * s
        oy = rng.randint(14, 50) * s
        rad = rng.randint(4, 12) * s
        shade = rng.choice([(77, 124, 15, 195), (101, 163, 13, 185), (63, 98, 18, 210)])
        d.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], fill=shade)
    _finish_aa(img, 64, 64).save(IMG_DIR / "splat.png")


def generate_tileset_and_map() -> None:
    """Create 8-tile architectural tileset PNG and a 32x24 Tiled .tmx map."""
    MAP_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(101)
    sheet = Image.new("RGBA", (TILESIZE * 4, TILESIZE * 2), (0, 0, 0, 0))

    def tile_pos(idx: int) -> tuple[int, int]:
        return (idx % 4) * TILESIZE, (idx // 4) * TILESIZE

    # Tile 1 (GID 1): Asphalt road
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (42, 46, 55, 255))
    td = ImageDraw.Draw(t)
    for _ in range(90):
        x, y = rng.randint(0, 63), rng.randint(0, 63)
        c = rng.randint(34, 58)
        td.point((x, y), fill=(c, c + 2, c + 6, 255))
    td.rectangle([0, 0, 63, 63], outline=(35, 39, 47, 255))
    sheet.paste(t, tile_pos(0))

    # Tile 2 (GID 2): Concrete courtyard
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (96, 104, 114, 255))
    td = ImageDraw.Draw(t)
    td.rectangle([0, 0, 63, 63], outline=(72, 79, 88, 255), width=2)
    td.line([(2, 2), (61, 2)], fill=(116, 124, 134, 255))
    td.line([(2, 2), (2, 61)], fill=(116, 124, 134, 255))
    sheet.paste(t, tile_pos(1))

    # Tile 3 (GID 3): Brick/stone wall
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (62, 68, 78, 255))
    td = ImageDraw.Draw(t)
    for row in range(0, 64, 16):
        offset = 16 if (row // 16) % 2 else 0
        for col in range(-16, 64, 32):
            td.rectangle([col + offset, row, col + offset + 30, row + 14], fill=(82, 90, 102, 255), outline=(38, 42, 50, 255))
    td.rectangle([0, 0, 63, 63], outline=(24, 28, 34, 255), width=2)
    sheet.paste(t, tile_pos(2))

    # Tile 4 (GID 4): Wooden crate
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle([4, 4, 60, 60], radius=4, fill=(138, 90, 43, 255), outline=(66, 39, 14, 255), width=3)
    td.line([(8, 8), (56, 56)], fill=(110, 68, 28, 255), width=5)
    td.line([(56, 8), (8, 56)], fill=(110, 68, 28, 255), width=5)
    td.rectangle([10, 10, 54, 54], outline=(168, 118, 64, 255), width=2)
    sheet.paste(t, tile_pos(3))

    # Tile 5 (GID 5): Grass turf
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (56, 94, 48, 255))
    td = ImageDraw.Draw(t)
    for _ in range(50):
        gx, gy = rng.randint(2, 60), rng.randint(4, 60)
        td.line([(gx, gy), (gx + rng.randint(-2, 2), gy - 4)], fill=(74, 122, 62, 255), width=1)
    sheet.paste(t, tile_pos(4))

    # Tile 6 (GID 6): Interior metal plate
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (52, 60, 72, 255))
    td = ImageDraw.Draw(t)
    td.rectangle([0, 0, 63, 63], outline=(35, 42, 52, 255), width=2)
    for px in range(12, 60, 16):
        for py in range(12, 60, 16):
            td.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(78, 90, 106, 255))
    sheet.paste(t, tile_pos(5))

    # Tile 7 (GID 7): Steel hazard barrier
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (51, 58, 68, 255))
    td = ImageDraw.Draw(t)
    td.rectangle([2, 2, 61, 61], outline=(24, 28, 36, 255), width=3)
    for sx in range(-32, 64, 16):
        td.polygon([(sx, 60), (sx + 10, 60), (sx + 26, 4), (sx + 16, 4)], fill=(234, 179, 8, 220))
    td.rectangle([8, 8, 56, 56], fill=(55, 65, 81, 230), outline=(148, 163, 184, 200))
    sheet.paste(t, tile_pos(6))

    # Tile 8 (GID 8): Tree canopy
    t = Image.new("RGBA", (TILESIZE, TILESIZE), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.ellipse([6, 6, 58, 58], fill=(22, 66, 30, 255))
    td.ellipse([10, 10, 44, 44], fill=(34, 104, 46, 255))
    td.ellipse([22, 16, 54, 50], fill=(42, 128, 56, 255))
    td.ellipse([18, 22, 42, 46], fill=(64, 158, 72, 255))
    sheet.paste(t, tile_pos(7))

    tileset_path = MAP_DIR / "tileset.png"
    sheet.save(tileset_path)

    # Build 32x24 ground & wall tile matrices
    ground = [[1 for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]
    walls = [[0 for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]

    for r in range(MAP_ROWS):
        for c in range(MAP_COLS):
            # Grass on left & right outer edges
            if c <= 4 or c >= 26 or r >= 18:
                ground[r][c] = 5
            # Compound concrete courtyard in center-left
            if 5 <= c <= 14 and 3 <= r <= 12:
                ground[r][c] = 2
            # Warehouse metal interior on upper-right
            if 17 <= c <= 26 and 3 <= r <= 11:
                ground[r][c] = 6
            # Perimeter walls (includes corner at 0,0 to verify Part 15 hit_rect fix)
            if r == 0 or r == MAP_ROWS - 1 or c == 0 or c == MAP_COLS - 1:
                walls[r][c] = 3

    # Warehouse exterior walls with two doorways
    for c in range(17, 27):
        if c not in (20, 21):
            walls[3][c] = 3
            walls[11][c] = 3
    for r in range(3, 12):
        if r not in (7, 8):
            walls[r][17] = 3
            walls[r][26] = 3

    # Courtyard partial cover walls
    for r in range(5, 9):
        walls[r][10] = 3
    for c in range(7, 10):
        walls[9][c] = 7

    # Crates and trees
    crate_coords = [(6, 5), (6, 6), (13, 5), (14, 15), (15, 15), (21, 7), (22, 7), (19, 16)]
    for c, r in crate_coords:
        walls[r][c] = 4

    tree_coords = [(2, 4), (3, 9), (2, 15), (3, 20), (8, 20), (14, 21), (28, 5), (29, 12), (28, 19), (22, 20)]
    for c, r in tree_coords:
        walls[r][c] = 8

    # Construct TMX XML
    map_el = ET.Element(
        "map",
        {
            "version": "1.10",
            "tiledversion": "1.10.2",
            "orientation": "orthogonal",
            "renderorder": "right-down",
            "width": str(MAP_COLS),
            "height": str(MAP_ROWS),
            "tilewidth": str(TILESIZE),
            "tileheight": str(TILESIZE),
            "infinite": "0",
        },
    )
    ts_el = ET.SubElement(
        map_el,
        "tileset",
        {
            "firstgid": "1",
            "name": "survival_tiles",
            "tilewidth": str(TILESIZE),
            "tileheight": str(TILESIZE),
            "tilecount": "8",
            "columns": "4",
        },
    )
    ET.SubElement(ts_el, "image", {"source": "tileset.png", "width": str(TILESIZE * 4), "height": str(TILESIZE * 2)})

    for layer_id, layer_name, grid in [(1, "Ground", ground), (2, "Walls", walls)]:
        layer_el = ET.SubElement(
            map_el,
            "layer",
            {"id": str(layer_id), "name": layer_name, "width": str(MAP_COLS), "height": str(MAP_ROWS)},
        )
        data_el = ET.SubElement(layer_el, "data", {"encoding": "csv"})
        data_el.text = "\n" + ",\n".join(",".join(str(cell) for cell in row) for row in grid) + "\n"

    # Merge contiguous wall collision rects row-by-row for clean physics
    obs_group = ET.SubElement(map_el, "objectgroup", {"id": "3", "name": "Obstacles"})
    oid = 1
    for r in range(MAP_ROWS):
        c = 0
        while c < MAP_COLS:
            if walls[r][c] != 0:
                start_c = c
                while c < MAP_COLS and walls[r][c] != 0:
                    c += 1
                ET.SubElement(
                    obs_group,
                    "object",
                    {
                        "id": str(oid),
                        "name": "wall",
                        "x": str(start_c * TILESIZE),
                        "y": str(r * TILESIZE),
                        "width": str((c - start_c) * TILESIZE),
                        "height": str(TILESIZE),
                    },
                )
                oid += 1
            else:
                c += 1

    # Entity objects: player, zombies, health packs, shotgun
    ent_group = ET.SubElement(map_el, "objectgroup", {"id": "4", "name": "Entities"})
    entities = [
        ("player", 7 * TILESIZE + 32, 7 * TILESIZE + 32),
        ("shotgun", 12 * TILESIZE + 32, 6 * TILESIZE + 32),
        ("shotgun", 23 * TILESIZE + 32, 8 * TILESIZE + 32),
        ("health", 8 * TILESIZE + 32, 11 * TILESIZE + 32),
        ("health", 20 * TILESIZE + 32, 9 * TILESIZE + 32),
        ("health", 16 * TILESIZE + 32, 18 * TILESIZE + 32),
        # 12 zombies spread across streets, rooms, and southern field
        ("zombie", 13 * TILESIZE + 32, 8 * TILESIZE + 32),
        ("zombie", 15 * TILESIZE + 32, 5 * TILESIZE + 32),
        ("zombie", 18 * TILESIZE + 32, 6 * TILESIZE + 32),
        ("zombie", 22 * TILESIZE + 32, 5 * TILESIZE + 32),
        ("zombie", 24 * TILESIZE + 32, 9 * TILESIZE + 32),
        ("zombie", 20 * TILESIZE + 32, 13 * TILESIZE + 32),
        ("zombie", 12 * TILESIZE + 32, 14 * TILESIZE + 32),
        ("zombie", 7 * TILESIZE + 32, 15 * TILESIZE + 32),
        ("zombie", 11 * TILESIZE + 32, 19 * TILESIZE + 32),
        ("zombie", 18 * TILESIZE + 32, 19 * TILESIZE + 32),
        ("zombie", 25 * TILESIZE + 32, 16 * TILESIZE + 32),
        ("zombie", 28 * TILESIZE + 32, 9 * TILESIZE + 32),
    ]
    for name, px, py in entities:
        ET.SubElement(
            ent_group,
            "object",
            {"id": str(oid), "name": name, "x": str(px), "y": str(py), "width": "32", "height": "32"},
        )
        oid += 1

    ET.indent(map_el, space="  ")
    ET.ElementTree(map_el).write(MAP_DIR / "level1.tmx", encoding="utf-8", xml_declaration=True)


def _write_wav(path: pathlib.Path, samples: list[float], sample_rate: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for val in samples:
            clamped = max(-1.0, min(1.0, val))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


def generate_audio() -> None:
    """Synthesize punchy WAV sound effects and atmospheric looping BGM."""
    sr = 22050
    rng = random.Random(7)

    # Pistol shot
    _write_wav(
        SND_DIR / "pistol.wav",
        [
            ((rng.uniform(-1, 1) * 0.55) + 0.45 * math.sin(2 * math.pi * (380 - 240 * (i / (sr * 0.14))) * (i / sr)))
            * math.exp(-i / (sr * 0.035))
            for i in range(int(sr * 0.14))
        ],
    )

    # Shotgun boom
    _write_wav(
        SND_DIR / "shotgun.wav",
        [
            ((rng.uniform(-1, 1) * 0.7) + 0.5 * math.sin(2 * math.pi * 110 * (i / sr)))
            * math.exp(-i / (sr * 0.09))
            for i in range(int(sr * 0.28))
        ],
    )

    # Zombie hit
    _write_wav(
        SND_DIR / "zombie_hit.wav",
        [
            (0.5 * math.sin(2 * math.pi * 190 * (i / sr)) + 0.4 * rng.uniform(-1, 1))
            * math.exp(-i / (sr * 0.045))
            for i in range(int(sr * 0.12))
        ],
    )

    # Zombie die splat
    _write_wav(
        SND_DIR / "zombie_die.wav",
        [
            (0.45 * rng.uniform(-1, 1) + 0.4 * math.sin(2 * math.pi * (160 - 95 * (i / (sr * 0.24))) * (i / sr)))
            * math.exp(-i / (sr * 0.08))
            for i in range(int(sr * 0.24))
        ],
    )

    # Zombie groan
    _write_wav(
        SND_DIR / "zombie_groan.wav",
        [
            0.35 * math.sin(2 * math.pi * (95 + 18 * math.sin(2 * math.pi * 4 * (i / sr))) * (i / sr))
            * math.sin(math.pi * i / (sr * 0.45))
            for i in range(int(sr * 0.45))
        ],
    )

    # Player pain hit
    _write_wav(
        SND_DIR / "player_hit.wav",
        [
            0.6 * math.sin(2 * math.pi * (240 - 110 * (i / (sr * 0.18))) * (i / sr)) * math.exp(-i / (sr * 0.06))
            for i in range(int(sr * 0.18))
        ],
    )

    # Health pickup chime
    _write_wav(
        SND_DIR / "pickup_health.wav",
        [
            0.45 * math.sin(2 * math.pi * (523.25 if i < sr * 0.1 else 659.25) * (i / sr))
            * math.exp(-(i % int(sr * 0.1)) / (sr * 0.07))
            for i in range(int(sr * 0.24))
        ],
    )

    # Weapon pickup / level start
    _write_wav(
        SND_DIR / "pickup_weapon.wav",
        [
            0.45 * math.sin(2 * math.pi * (330 if i < sr * 0.08 else 440 if i < sr * 0.16 else 660) * (i / sr))
            * math.exp(-(i % int(sr * 0.08)) / (sr * 0.06))
            for i in range(int(sr * 0.28))
        ],
    )

    # Dark ambient loop (4.0 seconds seamless)
    dur = 4.0
    notes = [110.0, 110.0, 130.81, 146.83, 110.0, 110.0, 164.81, 130.81]
    n_samples = int(sr * dur)
    step_len = n_samples // len(notes)
    bgm = []
    for i in range(n_samples):
        t = i / sr
        freq = notes[min(len(notes) - 1, i // step_len)]
        local_t = (i % step_len) / step_len
        env = math.sin(math.pi * local_t) ** 0.5
        bass = 0.20 * math.sin(2 * math.pi * freq * t) + 0.08 * math.sin(2 * math.pi * freq * 2 * t)
        bgm.append(bass * env)
    _write_wav(MUSIC_DIR / "bgm.wav", bgm)


def ensure_assets() -> None:
    """Generate all game assets deterministically."""
    generate_sprites()
    generate_tileset_and_map()
    generate_audio()


if __name__ == "__main__":
    ensure_assets()
    print("Assets generated successfully.")
