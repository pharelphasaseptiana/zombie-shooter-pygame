"""Tiled TMX map renderer, bounded camera, and hit_rect collision helper."""

import pygame
import pytmx

import settings


def collide_hit_rect(one, two) -> bool:
    """Return True when sprite `one.hit_rect` overlaps `two.rect`."""
    return one.hit_rect.colliderect(two.rect)


class TiledMap:
    """Loads a Tiled .tmx map via PyTMX and renders visible tile layers."""

    def __init__(self, filename: str) -> None:
        self.tmxdata = pytmx.load_pygame(filename, pixelalpha=True)
        self.width = self.tmxdata.width * self.tmxdata.tilewidth
        self.height = self.tmxdata.height * self.tmxdata.tileheight

    def render(self, surface: pygame.Surface) -> None:
        """Blit all visible tile layers onto `surface`."""
        ti = self.tmxdata.get_tile_image_by_gid
        for layer in self.tmxdata.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = ti(gid)
                    if tile:
                        surface.blit(
                            tile,
                            (x * self.tmxdata.tilewidth, y * self.tmxdata.tileheight),
                        )

    def make_map(self) -> pygame.Surface:
        """Create and return an offscreen Surface containing the full rendered map."""
        temp_surface = pygame.Surface((self.width, self.height))
        self.render(temp_surface)
        return temp_surface


class Camera:
    """Viewport camera that tracks a target entity within world boundaries."""

    def __init__(self, width: int, height: int) -> None:
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity) -> pygame.Rect:
        """Shift a sprite's rect by the current camera offset."""
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect: pygame.Rect) -> pygame.Rect:
        """Shift an arbitrary pygame.Rect by the current camera offset."""
        return rect.move(self.camera.topleft)

    def update(self, target) -> None:
        """Center camera on `target.rect` and clamp within map borders."""
        x = -target.rect.centerx + int(settings.WIDTH / 2)
        y = -target.rect.centery + int(settings.HEIGHT / 2)

        x = min(0, x)
        y = min(0, y)
        x = max(-(self.width - settings.WIDTH), x)
        y = max(-(self.height - settings.HEIGHT), y)
        self.camera = pygame.Rect(x, y, self.width, self.height)
