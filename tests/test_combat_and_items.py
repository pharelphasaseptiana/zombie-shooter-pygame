import unittest
from unittest import mock

import pygame
from pygame.math import Vector2

from tests.test_player_collision import _make_stub_game


class TestCombatAndItems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))

    def test_pistol_and_shotgun_shooting_and_rate_limit(self):
        from sprites import Player

        game = _make_stub_game()
        player = Player(game, 300, 300)
        player.rot = 0

        with mock.patch("pygame.time.get_ticks", return_value=1000):
            player.shoot()
        self.assertEqual(len(game.bullets), 1)
        bullet = next(iter(game.bullets))
        self.assertEqual(bullet.damage, game.settings.WEAPONS["pistol"]["damage"])
        self.assertLess(player.vel.x, 0)  # kickback pushes player opposite aim

        # Immediate second shot within cooldown should not fire
        with mock.patch("pygame.time.get_ticks", return_value=1050):
            player.shoot()
        self.assertEqual(len(game.bullets), 1)

        # Switch to shotgun and fire after cooldown
        game.bullets.empty()
        player.weapon = "shotgun"
        with mock.patch("pygame.time.get_ticks", return_value=2500):
            player.shoot()
        self.assertEqual(len(game.bullets), game.settings.WEAPONS["shotgun"]["bullet_count"])

    def test_bullet_stops_at_wall_and_expires(self):
        from sprites import Bullet, Obstacle

        game = _make_stub_game()
        Obstacle(game, 260, 180, 40, 80)
        b_wall = Bullet(game, Vector2(200, 200), Vector2(500, 0), 10, "lg", 1000)
        with mock.patch("pygame.time.get_ticks", return_value=100):
            for _ in range(20):
                b_wall.update()
        self.assertFalse(b_wall.alive())

        b_life = Bullet(game, Vector2(100, 100), Vector2(10, 0), 10, "lg", 500)
        with mock.patch("pygame.time.get_ticks", return_value=b_life.spawn_time + 600):
            b_life.update()
        self.assertFalse(b_life.alive())

    def test_item_tweening_bob_animation(self):
        from sprites import Item

        game = _make_stub_game()
        game.item_images = {
            "health": pygame.Surface((36, 36), pygame.SRCALPHA),
            "shotgun": pygame.Surface((54, 26), pygame.SRCALPHA),
        }
        item = Item(game, (400, 400), "health")
        ys = []
        for _ in range(40):
            item.update()
            ys.append(item.rect.centery)
        self.assertGreater(max(ys), min(ys))
        self.assertLessEqual(max(ys) - 400, game.settings.BOB_RANGE)
        self.assertLessEqual(400 - min(ys), game.settings.BOB_RANGE)


if __name__ == "__main__":
    unittest.main()
