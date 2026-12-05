"""Sprite classes and physics collision helpers for Zombie Survival Shooter."""

import pygame
from pygame.math import Vector2

import settings
from tilemap import collide_hit_rect


def collide_with_walls(sprite, group, axis: str) -> None:
    """Resolve axis-separated collision against wall sprites using `hit_rect`."""
    hits = pygame.sprite.spritecollide(sprite, group, False, collide_hit_rect)
    if not hits:
        return

    hit_rect = hits[0].rect
    if axis == "x":
        if hits[0].rect.centerx > sprite.hit_rect.centerx:
            sprite.pos.x = hit_rect.left - sprite.hit_rect.width / 2
        elif hits[0].rect.centerx < sprite.hit_rect.centerx:
            sprite.pos.x = hit_rect.right + sprite.hit_rect.width / 2
        sprite.vel.x = 0
        sprite.hit_rect.centerx = sprite.pos.x
    elif axis == "y":
        if hits[0].rect.centery > sprite.hit_rect.centery:
            sprite.pos.y = hit_rect.top - sprite.hit_rect.height / 2
        elif hits[0].rect.centery < sprite.hit_rect.centery:
            sprite.pos.y = hit_rect.bottom + sprite.hit_rect.height / 2
        sprite.vel.y = 0
        sprite.hit_rect.centery = sprite.pos.y


class Player(pygame.sprite.Sprite):
    """Player survivor controlled via WASD/Arrows with 360-degree rotation."""

    def __init__(self, game, x: float, y: float) -> None:
        self._layer = settings.PLAYER_LAYER
        self.groups = game.all_sprites
        super().__init__(self.groups)
        self.game = game
        self.weapon = "pistol"
        self.image = game.player_img
        self.rect = self.image.get_rect()
        self.hit_rect = settings.PLAYER_HIT_RECT.copy()
        self.pos = Vector2(x, y)
        # Part 15 bugfix: anchor rect and hit_rect centers before first collision check
        self.rect.center = self.pos
        self.hit_rect.center = self.pos
        self.vel = Vector2(0, 0)
        self.rot = 0.0
        self.rot_speed = 0.0
        self.health = settings.PLAYER_HEALTH
        self.last_shot = 0

    def get_keys(self) -> None:
        """Read keyboard movement and rotation inputs."""
        self.rot_speed = 0.0
        self.vel = Vector2(0, 0)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rot_speed = settings.PLAYER_ROT_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rot_speed = -settings.PLAYER_ROT_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vel = Vector2(settings.PLAYER_SPEED, 0).rotate(-self.rot)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.vel = Vector2(-settings.PLAYER_SPEED / 2, 0).rotate(-self.rot)

    def add_health(self, amount: int) -> None:
        """Restore player health up to `PLAYER_HEALTH`."""
        self.health = min(settings.PLAYER_HEALTH, self.health + amount)

    def update(self) -> None:
        """Advance rotation, position, and wall collisions for the current frame."""
        self.get_keys()
        self.rot = (self.rot + self.rot_speed * self.game.dt) % 360
        base_img = (
            self.game.player_shotgun_img
            if self.weapon == "shotgun"
            else self.game.player_img
        )
        self.image = pygame.transform.rotate(base_img, self.rot)
        self.rect = self.image.get_rect()
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.walls, "x")
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.walls, "y")
        self.rect.center = self.hit_rect.center


class Obstacle(pygame.sprite.Sprite):
    """Static rectangular collider parsed from Tiled map object layers."""

    def __init__(self, game, x: float, y: float, w: float, h: float) -> None:
        self._layer = settings.WALL_LAYER
        self.groups = game.walls
        super().__init__(self.groups)
        self.game = game
        self.rect = pygame.Rect(x, y, w, h)
        self.x = x
        self.y = y
        self.rect.x = x
        self.rect.y = y
