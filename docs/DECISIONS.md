# Architecture Decision Records (ADR)

## ADR-001: Selected Game — Tile-Based Top-Down Zombie Shooter
- **Decision**: Implement KidsCanCode's Tile-Based Top-Down Zombie Shooter (Playlist Parts 1–22) as the single game deliverable.
- **Rationale**: Richest gameplay & engineering coverage among the 4 tutorial games (Tiled `.tmx` loading, camera scrolling, vector math, multi-weapon config, AI separation, easing/tweening, audio mixer, and state screens).

## ADR-002: Self-Contained Procedural Assets & Tiled TMX Map
- **Decision**: Generate crisp high-contrast PNG sprites, tileset, standard Tiled `.tmx` XML map, and synthesized `.wav` audio files directly in the repository via `assets_gen.py`.
- **Rationale**: Ensures 100% offline execution, clean CC0/original asset provenance without external broken URLs, while remaining 100% compatible with `pytmx` and Tiled Map Editor.

## ADR-003: Word (.docx) + Chrome Headless PDF Tutorial Pipeline
- **Decision**: Build `.docx` via `python-docx` and render matching styled HTML to `.pdf` via Chrome `--headless --print-to-pdf`, verified page-by-page using `pymupdf` (`get_pixmap`).
- **Rationale**: Microsoft Word and LibreOffice are absent from the local machine; this guarantees both an authentic editable `.docx` file and a pixel-verified `.pdf` with crisp typography, tables, embedded screenshots, and clickable GitHub URLs.
