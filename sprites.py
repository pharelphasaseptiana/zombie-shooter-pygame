"""Sprite classes and physics collision helpers for Zombie Survival Shooter."""

from itertools import chain
import random

import pygame
from pygame.math import Vector2
import pytweening as tween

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
        self.damaged = False
        self.damage_alpha = iter(())

    def hit(self) -> None:
        """Trigger damage flash sequence when injured by a zombie."""
        self.damaged = True
        self.damage_alpha = chain(settings.DAMAGE_ALPHA * 4)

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
        if keys[pygame.K_SPACE] or pygame.mouse.get_pressed()[0]:
            self.shoot()

    def shoot(self) -> None:
        """Fire projectile(s) for the active weapon when off cooldown."""
        now = pygame.time.get_ticks()
        weapon_cfg = settings.WEAPONS[self.weapon]
        if now - self.last_shot <= weapon_cfg["rate"]:
            return

        self.last_shot = now
        dir_vec = Vector2(1, 0).rotate(-self.rot)
        spawn_pos = self.pos + settings.BARREL_OFFSET.rotate(-self.rot)
        self.vel = Vector2(-weapon_cfg["kickback"], 0).rotate(-self.rot)

        for _ in range(weapon_cfg["bullet_count"]):
            spread = random.uniform(-weapon_cfg["spread"], weapon_cfg["spread"])
            vel = dir_vec.rotate(spread) * weapon_cfg["bullet_speed"]
            Bullet(
                self.game,
                spawn_pos,
                vel,
                weapon_cfg["damage"],
                weapon_cfg["bullet_size"],
                weapon_cfg["bullet_lifetime"],
            )

        if self.game.gun_flashes:
            MuzzleFlash(self.game, spawn_pos)

        sounds = self.game.weapon_sounds.get(self.weapon, [])
        if sounds:
            snd = random.choice(sounds)
            if snd.get_num_channels() > 2:
                snd.stop()
            snd.play()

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
        if self.damaged:
            try:
                alpha = next(self.damage_alpha)
                self.image.fill((255, 120, 120, alpha), special_flags=pygame.BLEND_RGBA_MULT)
            except StopIteration:
                self.damaged = False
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


class Mob(pygame.sprite.Sprite):
    """Zombie enemy that detects, steers toward, and chases the player."""

    def __init__(self, game, x: float, y: float) -> None:
        self._layer = settings.MOB_LAYER
        self.groups = game.all_sprites, game.mobs
        super().__init__(self.groups)
        self.game = game
        self.image = game.mob_img.copy()
        self.rect = self.image.get_rect()
        self.hit_rect = settings.MOB_HIT_RECT.copy()
        self.pos = Vector2(x, y)
        self.rect.center = self.pos
        self.hit_rect.center = self.pos
        self.vel = Vector2(0, 0)
        self.acc = Vector2(0, 0)
        self.rot = 0.0
        self.speed = random.choice(settings.MOB_SPEEDS)
        self.health = settings.MOB_HEALTH

    def avoid_mobs(self) -> None:
        """Accumulate separation steering away from nearby zombies."""
        for mob in self.game.mobs:
            if mob is not self:
                dist = self.pos - mob.pos
                if 0 < dist.length() < settings.AVOID_RADIUS:
                    self.acc += dist.normalize()

    def update(self) -> None:
        """Chase player if within `DETECT_RADIUS`, collide with walls, or die."""
        if self.health <= 0:
            if self.game.zombie_hit_sounds:
                random.choice(self.game.zombie_hit_sounds).play()
            die_snd = self.game.effects_sounds.get("zombie_die")
            if die_snd:
                die_snd.play()
            self.kill()
            splat_pos = self.pos - Vector2(32, 32)
            self.game.map_img.blit(self.game.splat, splat_pos)
            return

        target_dist = self.game.player.pos - self.pos
        if target_dist.length_squared() < settings.DETECT_RADIUS ** 2:
            if self.game.zombie_moan_sounds and random.random() < 0.002:
                random.choice(self.game.zombie_moan_sounds).play()
            self.rot = target_dist.angle_to(Vector2(1, 0))
            self.image = pygame.transform.rotate(self.game.mob_img, self.rot)
            self.rect = self.image.get_rect()
            self.rect.center = self.pos
            self.acc = Vector2(1, 0).rotate(-self.rot)
            self.avoid_mobs()
            if self.acc.length_squared() > 0:
                self.acc.scale_to_length(self.speed)
            self.acc += self.vel * -1
            self.vel += self.acc * self.game.dt
            self.pos += self.vel * self.game.dt + 0.5 * self.acc * (self.game.dt ** 2)
            self.hit_rect.centerx = self.pos.x
            collide_with_walls(self, self.game.walls, "x")
            self.hit_rect.centery = self.pos.y
            collide_with_walls(self, self.game.walls, "y")
            self.rect.center = self.hit_rect.center

    def draw_health(self) -> None:
        """Draw a crisp overhead health bar when the zombie has taken damage."""
        if self.health >= settings.MOB_HEALTH:
            return
        ratio = max(0.0, self.health / settings.MOB_HEALTH)
        if ratio > 0.6:
            col = settings.GREEN
        elif ratio > 0.3:
            col = settings.YELLOW
        else:
            col = settings.RED
        bar_w = int(self.rect.width * ratio)
        self.health_bar = pygame.Rect(0, 0, bar_w, 6)
        bg_bar = pygame.Rect(0, 0, self.rect.width, 6)
        pygame.draw.rect(self.image, settings.DARKGREY, bg_bar)
        if bar_w > 0:
            pygame.draw.rect(self.image, col, self.health_bar)


class Bullet(pygame.sprite.Sprite):
    """Projectile fired by the player with directional sprite and lifetime."""

    def __init__(
        self,
        game,
        pos: Vector2,
        vel: Vector2,
        damage: int,
        size_key: str,
        lifetime: int,
    ) -> None:
        self._layer = settings.BULLET_LAYER
        self.groups = game.all_sprites, game.bullets
        super().__init__(self.groups)
        self.game = game
        angle = vel.angle_to(Vector2(1, 0))
        self.image = pygame.transform.rotate(game.bullet_images[size_key], angle)
        self.rect = self.image.get_rect()
        self.pos = Vector2(pos)
        self.rect.center = self.pos
        self.vel = vel
        self.damage = damage
        self.lifetime = lifetime
        self.spawn_time = pygame.time.get_ticks()

    def update(self) -> None:
        """Advance bullet trajectory and destroy on wall hit or expiration."""
        self.pos += self.vel * self.game.dt
        self.rect.center = self.pos
        if pygame.sprite.spritecollideany(self, self.game.walls):
            self.kill()
            return
        if pygame.time.get_ticks() - self.spawn_time > self.lifetime:
            self.kill()


class Item(pygame.sprite.Sprite):
    """Collectible map item (health pack or shotgun upgrade) with tween bobbing."""

    def __init__(self, game, pos: tuple[float, float], item_type: str) -> None:
        self._layer = settings.ITEMS_LAYER
        self.groups = game.all_sprites, game.items
        super().__init__(self.groups)
        self.game = game
        self.type = item_type
        self.image = game.item_images[item_type]
        self.rect = self.image.get_rect()
        self.pos = Vector2(pos)
        self.rect.center = self.pos
        self.tween = tween.easeInOutSine
        self.step = 0.0
        self.dir = 1

    def update(self) -> None:
        """Animate vertical bobbing using eased progress along `BOB_RANGE`."""
        offset = settings.BOB_RANGE * (self.tween(self.step / settings.BOB_RANGE) - 0.5)
        self.rect.centery = self.pos.y + offset * self.dir
        self.step += settings.BOB_SPEED
        if self.step > settings.BOB_RANGE:
            self.step = 0.0
            self.dir *= -1


class MuzzleFlash(pygame.sprite.Sprite):
    """Short-lived muzzle flash burst spawned at weapon barrel tip."""

    def __init__(self, game, pos: Vector2) -> None:
        self._layer = settings.EFFECTS_LAYER
        self.groups = game.all_sprites
        super().__init__(self.groups)
        self.game = game
        size = random.randint(24, 48)
        base = random.choice(game.gun_flashes)
        self.image = pygame.transform.scale(base, (size, size))
        self.rect = self.image.get_rect()
        self.pos = Vector2(pos)
        self.rect.center = self.pos
        self.spawn_time = pygame.time.get_ticks()

    def update(self) -> None:
        """Destroy flash after `FLASH_DURATION` milliseconds."""
        if pygame.time.get_ticks() - self.spawn_time > settings.FLASH_DURATION:
            self.kill()
