"""Main entry point and game loop for Outbreak Sector (Zombie Survival Shooter)."""

import os
import pathlib
import random
import sys

import pygame
from pygame.math import Vector2

import settings
from sprites import Item, Mob, Obstacle, Player
from tilemap import Camera, TiledMap, collide_hit_rect


class Game:
    """Orchestrates asset loading, level setup, loop timing, combat, and UI."""

    def __init__(self, headless: bool = False) -> None:
        self.headless = headless
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

        try:
            pygame.mixer.pre_init(44100, -16, 4, 2048)
        except pygame.error:
            pass
        pygame.init()
        flags = pygame.HIDDEN if headless else 0
        self.screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), flags)
        pygame.display.set_caption(settings.TITLE)
        self.clock = pygame.time.Clock()
        self.dt = 1.0 / settings.FPS
        self.playing = False
        self.paused = False
        self.victory = False
        self.score = 0
        self.draw_debug = False

        self.root_dir = pathlib.Path(__file__).resolve().parent
        self.load_data()

    def draw_text(
        self,
        text: str,
        font_name: str | None,
        size: int,
        color: tuple[int, int, int],
        x: float,
        y: float,
        align: str = "topleft",
    ) -> pygame.Rect:
        """Render text onto `self.screen` anchored by `align`."""
        font = pygame.font.SysFont(font_name, size, bold=(size >= 28))
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(**{align: (x, y)})
        self.screen.blit(text_surface, text_rect)
        return text_rect

    def load_data(self) -> None:
        """Load sprites, audio clips, music, and overlay surfaces."""
        img_dir = self.root_dir / "img"
        snd_dir = self.root_dir / "snd"
        music_dir = self.root_dir / "music"
        self.map_dir = self.root_dir / "maps"

        self.title_font = "segoeui"
        self.hud_font = "consolas"

        self.dim_screen = pygame.Surface(self.screen.get_size()).convert_alpha()
        self.dim_screen.fill((11, 11, 16, 185))

        self.player_img = pygame.image.load(str(img_dir / settings.PLAYER_IMG)).convert_alpha()
        self.player_shotgun_img = pygame.image.load(str(img_dir / settings.PLAYER_SHOTGUN_IMG)).convert_alpha()
        self.mob_img = pygame.image.load(str(img_dir / settings.MOB_IMG)).convert_alpha()
        self.bullet_images = {
            "lg": pygame.image.load(str(img_dir / settings.BULLET_IMG)).convert_alpha(),
            "sm": pygame.image.load(str(img_dir / settings.BULLET_SM_IMG)).convert_alpha(),
        }
        self.splat = pygame.image.load(str(img_dir / settings.SPLAT_IMG)).convert_alpha()
        self.gun_flashes = [pygame.image.load(str(img_dir / settings.MUZZLE_FLASH_IMG)).convert_alpha()]
        self.item_images = {
            name: pygame.image.load(str(img_dir / fname)).convert_alpha()
            for name, fname in settings.ITEM_IMAGES.items()
        }

        self.effects_sounds: dict[str, pygame.mixer.Sound] = {}
        self.weapon_sounds: dict[str, list[pygame.mixer.Sound]] = {"pistol": [], "shotgun": []}
        self.zombie_moan_sounds: list[pygame.mixer.Sound] = []
        self.zombie_hit_sounds: list[pygame.mixer.Sound] = []
        self.player_hit_sound = None

        if pygame.mixer.get_init():
            pygame.mixer.music.load(str(music_dir / settings.BG_MUSIC))
            pygame.mixer.music.set_volume(0.35)
            self.player_hit_sound = pygame.mixer.Sound(str(snd_dir / settings.PLAYER_HIT_SOUND))
            self.player_hit_sound.set_volume(0.6)
            for key, fname in settings.EFFECT_SOUNDS.items():
                snd = pygame.mixer.Sound(str(snd_dir / fname))
                snd.set_volume(0.45)
                self.effects_sounds[key] = snd
            for weapon, files in settings.WEAPON_SOUNDS.items():
                for fname in files:
                    snd = pygame.mixer.Sound(str(snd_dir / fname))
                    snd.set_volume(0.45)
                    self.weapon_sounds[weapon].append(snd)
            for fname in settings.ZOMBIE_MOAN_SOUNDS:
                snd = pygame.mixer.Sound(str(snd_dir / fname))
                snd.set_volume(0.25)
                self.zombie_moan_sounds.append(snd)
            for fname in settings.ZOMBIE_HIT_SOUNDS:
                snd = pygame.mixer.Sound(str(snd_dir / fname))
                snd.set_volume(0.45)
                self.zombie_hit_sounds.append(snd)

    def new(self) -> None:
        """Reset world state, reload map image (clearing splats), and spawn entities."""
        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.walls = pygame.sprite.Group()
        self.mobs = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.items = pygame.sprite.Group()

        self.map = TiledMap(str(self.map_dir / settings.MAP_FILE))
        self.map_img = self.map.make_map()
        self.map_rect = self.map_img.get_rect()

        self.player = None
        for tile_obj in self.map.tmxdata.objects:
            obj_center = Vector2(tile_obj.x + tile_obj.width / 2, tile_obj.y + tile_obj.height / 2)
            if tile_obj.name == "player":
                self.player = Player(self, obj_center.x, obj_center.y)
            elif tile_obj.name == "zombie":
                Mob(self, obj_center.x, obj_center.y)
            elif tile_obj.name == "wall":
                Obstacle(self, tile_obj.x, tile_obj.y, tile_obj.width, tile_obj.height)
            elif tile_obj.name in self.item_images:
                Item(self, (obj_center.x, obj_center.y), tile_obj.name)

        self.camera = Camera(self.map.width, self.map.height)
        self.paused = False
        self.victory = False
        self.score = 0
        self.playing = True
        if pygame.mixer.get_init() and "level_start" in self.effects_sounds:
            self.effects_sounds["level_start"].play()

    def run(self) -> None:
        """Execute main active gameplay loop."""
        if pygame.mixer.get_init():
            pygame.mixer.music.play(loops=-1)
        while self.playing:
            self.dt = min(self.clock.tick(settings.FPS) / 1000.0, 0.05)
            self.events()
            if not self.paused:
                self.update()
            self.draw()

    def quit(self) -> None:
        """Cleanly exit Pygame and Python."""
        pygame.quit()
        sys.exit()

    def update(self) -> None:
        """Advance sprites, camera, item pickups, and bullet/zombie collisions."""
        self.all_sprites.update()
        self.camera.update(self.player)

        # Level completion when all zombies are defeated
        if len(self.mobs) == 0:
            self.victory = True
            self.playing = False
            return

        # Player vs Items
        hits = pygame.sprite.spritecollide(self.player, self.items, False)
        for hit in hits:
            if hit.type == "health" and self.player.health < settings.PLAYER_HEALTH:
                hit.kill()
                if "health_up" in self.effects_sounds:
                    self.effects_sounds["health_up"].play()
                self.player.add_health(settings.HEALTH_PACK_AMOUNT)
            elif hit.type == "shotgun":
                hit.kill()
                if "gun_pickup" in self.effects_sounds:
                    self.effects_sounds["gun_pickup"].play()
                self.player.weapon = "shotgun"

        # Mobs vs Player
        mob_hits = pygame.sprite.spritecollide(self.player, self.mobs, False, collide_hit_rect)
        for hit in mob_hits:
            if self.player_hit_sound and random.random() < 0.7:
                self.player_hit_sound.play()
            self.player.health -= settings.MOB_DAMAGE
            hit.vel = Vector2(0, 0)
            if self.player.health <= 0:
                self.victory = False
                self.playing = False
                return
        if mob_hits:
            self.player.hit()
            self.player.pos += Vector2(settings.MOB_KNOCKBACK, 0).rotate(-mob_hits[0].rot)

        # Bullets vs Mobs (Part 22: iterate every bullet per mob for multi-pellet shotgun damage)
        bullet_hits = pygame.sprite.groupcollide(self.mobs, self.bullets, False, True)
        for mob, hit_bullets in bullet_hits.items():
            for bullet in hit_bullets:
                mob.health -= bullet.damage
            mob.vel = Vector2(0, 0)
            if mob.health <= 0:
                self.score += 100

    def draw_hud(self) -> None:
        """Draw high-contrast tactical HUD panel (health, weapon, zombies left, score)."""
        panel_rect = pygame.Rect(14, 14, 340, 82)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel.fill((11, 11, 16, 205))
        pygame.draw.rect(panel, settings.BORDER_COLOR, panel.get_rect(), width=2, border_radius=8)
        self.screen.blit(panel, panel_rect.topleft)

        # Health Bar
        pct = max(0.0, self.player.health / settings.PLAYER_HEALTH)
        bar_bg = pygame.Rect(26, 28, 170, 20)
        bar_fill = pygame.Rect(26, 28, int(170 * pct), 20)
        col = settings.GREEN if pct > 0.6 else settings.YELLOW if pct > 0.3 else settings.RED
        pygame.draw.rect(self.screen, settings.DARKGREY, bar_bg, border_radius=4)
        if bar_fill.width > 0:
            pygame.draw.rect(self.screen, col, bar_fill, border_radius=4)
        pygame.draw.rect(self.screen, settings.WHITE, bar_bg, width=2, border_radius=4)
        self.draw_text(f"HP {max(0, self.player.health)}%", self.hud_font, 15, settings.WHITE, 206, 29)

        # Weapon Badge & Score
        weapon_label = self.player.weapon.upper()
        badge_rect = pygame.Rect(26, 58, 110, 26)
        pygame.draw.rect(self.screen, settings.BLUE, badge_rect, border_radius=4)
        self.draw_text(weapon_label, self.hud_font, 14, settings.WHITE, badge_rect.centerx, badge_rect.centery, align="center")
        self.draw_text(f"SCORE: {self.score}", self.hud_font, 16, settings.WHITE, 148, 62)

        # Top-right Zombie Counter
        right_panel = pygame.Surface((220, 46), pygame.SRCALPHA)
        right_panel.fill((11, 11, 16, 205))
        pygame.draw.rect(right_panel, settings.BORDER_COLOR, right_panel.get_rect(), width=2, border_radius=8)
        self.screen.blit(right_panel, (settings.WIDTH - 234, 14))
        self.draw_text(
            f"ZOMBIES: {len(self.mobs)}",
            self.hud_font,
            20,
            settings.RED if len(self.mobs) > 0 else settings.GREEN,
            settings.WIDTH - 124,
            37,
            align="center",
        )

        # Bottom controls hint bar with dark accessible backdrop
        hint_bar = pygame.Surface((620, 26), pygame.SRCALPHA)
        hint_bar.fill((11, 11, 16, 205))
        pygame.draw.rect(hint_bar, settings.BORDER_COLOR, hint_bar.get_rect(), width=1, border_radius=6)
        self.screen.blit(hint_bar, (settings.WIDTH // 2 - 310, settings.HEIGHT - 30))
        self.draw_text(
            "WASD / Arrows: Move & Aim   |   SPACE / Click: Shoot   |   P / ESC: Pause",
            self.hud_font,
            14,
            settings.WHITE,
            settings.WIDTH / 2,
            settings.HEIGHT - 17,
            align="center",
        )

    def draw(self) -> None:
        """Render map, depth-sorted sprites, zombie HP bars, HUD, and pause overlay."""
        self.screen.blit(self.map_img, self.camera.apply_rect(self.map_rect))
        for sprite in self.all_sprites:
            if isinstance(sprite, Mob):
                sprite.draw_health()
            self.screen.blit(sprite.image, self.camera.apply(sprite))
            if self.draw_debug:
                pygame.draw.rect(self.screen, settings.CYAN, self.camera.apply_rect(sprite.rect), 1)

        self.draw_hud()
        if self.paused:
            self.screen.blit(self.dim_screen, (0, 0))
            self.draw_text("PAUSED", self.title_font, 72, settings.WHITE, settings.WIDTH / 2, settings.HEIGHT / 2 - 30, align="center")
            self.draw_text("Press P or ESC to Resume", self.hud_font, 22, settings.LIGHTGREY, settings.WIDTH / 2, settings.HEIGHT / 2 + 40, align="center")

        pygame.display.flip()

    def events(self) -> None:
        """Process window quit, pause toggle, and debug keys."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.paused = not self.paused
                elif event.key == pygame.K_h:
                    self.draw_debug = not self.draw_debug

    def show_start_screen(self) -> None:
        """Display title card and controls before starting gameplay."""
        self.screen.fill(settings.BLACK)
        self.draw_text("OUTBREAK SECTOR", self.title_font, 64, settings.WHITE, settings.WIDTH / 2, settings.HEIGHT * 0.30, align="center")
        self.draw_text("Top-Down Tile-Based Zombie Survival Shooter", self.hud_font, 20, settings.BLUE, settings.WIDTH / 2, settings.HEIGHT * 0.40, align="center")
        self.draw_text("WASD / Arrows: Gerak & Putar   |   SPACE / Klik: Tembak   |   P: Pause", self.hud_font, 17, settings.LIGHTGREY, settings.WIDTH / 2, settings.HEIGHT * 0.56, align="center")
        self.draw_text("Tekan tombol apa saja untuk mulai...", self.title_font, 26, settings.GREEN, settings.WIDTH / 2, settings.HEIGHT * 0.72, align="center")
        pygame.display.flip()
        self.wait_for_key()

    def show_go_screen(self) -> None:
        """Display Victory or Game Over screen and wait to restart."""
        self.screen.fill(settings.BLACK)
        if self.victory:
            headline, col = "SECTOR CLEARED!", settings.GREEN
        else:
            headline, col = "GAME OVER", settings.RED
        self.draw_text(headline, self.title_font, 68, col, settings.WIDTH / 2, settings.HEIGHT * 0.34, align="center")
        self.draw_text(f"FINAL SCORE: {self.score}", self.hud_font, 26, settings.WHITE, settings.WIDTH / 2, settings.HEIGHT * 0.50, align="center")
        self.draw_text("Tekan tombol apa saja untuk main lagi...", self.hud_font, 20, settings.LIGHTGREY, settings.WIDTH / 2, settings.HEIGHT * 0.68, align="center")
        pygame.display.flip()
        self.wait_for_key()

    def wait_for_key(self) -> None:
        """Block until a key press or quit event occurs."""
        pygame.event.wait()
        waiting = True
        while waiting:
            self.clock.tick(settings.FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.quit()
                if event.type == pygame.KEYUP:
                    waiting = False


def main() -> None:
    """Launch the game application."""
    game = Game()
    game.show_start_screen()
    while True:
        game.new()
        game.run()
        game.show_go_screen()


if __name__ == "__main__":
    main()
