# Zombie Shooter Pygame (Tugas 1 Pemrograman Game)

Implementasi game 2D Top-Down Zombie Shooter menggunakan Python, Pygame, PyTMX, dan PyTweening mengikuti seri video **KidsCanCode — Game Development with Pygame (Tile-based game Part 1–22)** dengan peningkatan HUD modern, efek audio/visual, dan test suite otomatis.

## Fitur Utama
- **Tiled Map (`.tmx`) & Scrolling Camera**: Peta level terstruktur dengan objek `wall`, titik spawn `player` & `zombie`, serta kamera berbatas peta.
- **Kontrol & Fisika Halus**: Gerakan berbasis vektor & `dt`, rotasi 360 derajat, serta deteksi tabrakan presisi via `hit_rect`.
- **Sistem Senjata & Combat**: Mulai dengan `pistol`, dapat mengambil upgrade `shotgun` (12 peluru spread + kickback + muzzle flash), serta efek *splat* permanen di peta saat zombie kalah.
- **AI Zombie**: Radius deteksi (`DETECT_RADIUS`), pengejaran pemain, dan `avoid_mobs()` agar zombie tidak menumpuk.
- **Item & Tweening**: Pickup `health` (medkit) dan `shotgun` dengan animasi naik-turun menggunakan `pytweening.easeInOutSine`.
- **Audio & Layar Status**: Efek suara multi-channel, musik latar, HUD real-time, layar Start, Pause (`P` / `Esc`), Victory, dan Game Over.

## Instalasi & Menjalankan Game
```bash
pip install -r requirements.txt
python main.py
```

## Menjalankan Test
```bash
python -m unittest discover -s tests -v
```

## Kontrol
- `W` / `Panah Atas` : Maju
- `S` / `Panah Bawah` : Mundur
- `A` / `Panah Kiri` : Putar kiri
- `D` / `Panah Kanan` : Putar kanan
- `Spasi` / `Klik Kiri` : Menembak
- `P` / `Esc` : Pause / Resume
