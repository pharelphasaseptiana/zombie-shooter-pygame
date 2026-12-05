from collections import defaultdict
import types
import unittest
from unittest import mock

import pygame
from pygame.math import Vector2


def _make_stub_game():
    import settings

    return types.SimpleNamespace(
        dt=1.0 / 60.0,
        all_sprites=pygame.sprite.LayeredUpdates(),
        walls=pygame.sprite.Group(),
        mobs=pygame.sprite.Group(),
        bullets=pygame.sprite.Group(),
        items=pygame.sprite.Group(),
        player_img=pygame.Surface((56, 48), pygame.SRCALPHA),
        player_shotgun_img=pygame.Surface((64, 48), pygame.SRCALPHA),
        mob_img=pygame.Surface((54, 48), pygame.SRCALPHA),
        bullet_images={
            "lg": pygame.Surface((18, 8), pygame.SRCALPHA),
            "sm": pygame.Surface((12, 6), pygame.SRCALPHA),
        },
        gun_flashes=[pygame.Surface((48, 48), pygame.SRCALPHA)],
        splat=pygame.Surface((64, 64), pygame.SRCALPHA),
        map_img=pygame.Surface((1024, 768)),
        weapon_sounds={"pistol": [], "shotgun": []},
        zombie_hit_sounds=[],
        zombie_moan_sounds=[],
        effects_sounds={},
        settings=settings,
    )


class TestPlayerAndWalls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))

    def test_player_init_center_prevents_edge_wall_bug(self):
        from sprites import Obstacle, Player

        game = _make_stub_game()
        # Long wall touching (0, 0) like Part 15 edge bug repro
        Obstacle(game, 0, 0, 1024, 64)
        player = Player(game, 400, 400)
        self.assertEqual(tuple(player.hit_rect.center), (400, 400))
        self.assertEqual(tuple(player.rect.center), (400, 400))

        # First update with zero velocity keeps player at (400, 400)
        player.vel = Vector2(0, 0)
        player.rot_speed = 0
        player.update()
        self.assertEqual(round(player.pos.x), 400)
        self.assertEqual(round(player.pos.y), 400)

    def test_player_collides_with_wall_without_penetrating(self):
        from sprites import Obstacle, Player

        game = _make_stub_game()
        wall = Obstacle(game, 450, 350, 64, 128)
        player = Player(game, 400, 400)
        player.rot = 0

        fake_keys = defaultdict(bool)
        fake_keys[pygame.K_w] = True
        with mock.patch("pygame.key.get_pressed", return_value=fake_keys):
            for _ in range(30):
                player.update()

        self.assertLessEqual(player.hit_rect.right, wall.rect.left + 1)

    def test_add_health_caps_at_max(self):
        from sprites import Player

        game = _make_stub_game()
        player = Player(game, 200, 200)
        player.health = 85
        player.add_health(25)
        self.assertEqual(player.health, 100)


if __name__ == "__main__":
    unittest.main()
