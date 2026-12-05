import unittest
from unittest import mock

import pygame

from tests.test_player_collision import _make_stub_game


class TestEffectsAndDamage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))

    def test_muzzle_flash_spawns_on_shoot_and_expires(self):
        from sprites import MuzzleFlash, Player

        game = _make_stub_game()
        player = Player(game, 300, 300)
        with mock.patch("pygame.time.get_ticks", return_value=1000):
            player.shoot()

        flashes = [s for s in game.all_sprites if isinstance(s, MuzzleFlash)]
        self.assertEqual(len(flashes), 1)
        flash = flashes[0]
        self.assertEqual(flash._layer, game.settings.EFFECTS_LAYER)

        with mock.patch("pygame.time.get_ticks", return_value=1000 + game.settings.FLASH_DURATION + 10):
            flash.update()
        self.assertFalse(flash.alive())

    def test_player_hit_triggers_and_completes_damage_flash(self):
        from sprites import Player

        game = _make_stub_game()
        player = Player(game, 300, 300)
        self.assertFalse(player.damaged)
        player.hit()
        self.assertTrue(player.damaged)

        for _ in range(len(game.settings.DAMAGE_ALPHA) * 4 + 2):
            player.update()
        self.assertFalse(player.damaged)


if __name__ == "__main__":
    unittest.main()
