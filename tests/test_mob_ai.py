import unittest

import pygame
from pygame.math import Vector2

from tests.test_player_collision import _make_stub_game


class TestMobAI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))

    def test_mob_only_chases_within_detect_radius(self):
        from sprites import Mob, Player

        game = _make_stub_game()
        player = Player(game, 100, 100)
        game.player = player

        far_mob = Mob(game, 100 + game.settings.DETECT_RADIUS + 200, 100)
        start_far = far_mob.pos.copy()
        far_mob.update()
        self.assertEqual(far_mob.pos, start_far)

        near_mob = Mob(game, 300, 100)
        start_dist = (player.pos - near_mob.pos).length()
        for _ in range(15):
            near_mob.update()
        end_dist = (player.pos - near_mob.pos).length()
        self.assertLess(end_dist, start_dist)

    def test_mobs_repel_each_other_via_avoid_mobs(self):
        from sprites import Mob, Player

        game = _make_stub_game()
        game.player = Player(game, 100, 100)
        m1 = Mob(game, 250, 250)
        m2 = Mob(game, 260, 250)
        m1.avoid_mobs()
        self.assertLess(m1.acc.x, 0)

    def test_mob_dies_and_blits_splat_when_health_zero(self):
        from sprites import Mob, Player

        game = _make_stub_game()
        game.player = Player(game, 100, 100)
        game.splat.fill((0, 255, 0, 255))
        mob = Mob(game, 220, 220)
        mob.health = 0
        mob.update()
        self.assertFalse(mob.alive())
        # Verify green splat pixel drawn onto map_img
        self.assertEqual(game.map_img.get_at((220, 220))[:3], (0, 255, 0))


if __name__ == "__main__":
    unittest.main()
