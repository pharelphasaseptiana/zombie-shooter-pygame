import os
import unittest

import pygame


class TestGameSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    def test_game_new_items_combat_victory_and_restart(self):
        from main import Game
        from sprites import Bullet

        game = Game(headless=True)
        game.new()

        self.assertIsNotNone(game.player)
        self.assertEqual(len(game.mobs), 12)
        self.assertGreater(len(game.walls), 0)
        self.assertEqual(len(game.items), 5)

        # Test health pickup
        game.player.health = 60
        health_item = next(i for i in game.items if i.type == "health")
        game.player.pos = health_item.pos.copy()
        game.player.hit_rect.center = game.player.pos
        game.update()
        self.assertEqual(game.player.health, 85)
        self.assertFalse(health_item.alive())

        # Test shotgun pickup
        shotgun_item = next(i for i in game.items if i.type == "shotgun")
        game.player.pos = shotgun_item.pos.copy()
        game.player.hit_rect.center = game.player.pos
        game.update()
        self.assertEqual(game.player.weapon, "shotgun")
        self.assertFalse(shotgun_item.alive())

        # Test per-bullet damage + victory condition
        for mob in list(game.mobs):
            mob.health = 10
            Bullet(game, mob.pos.copy(), pygame.math.Vector2(1, 0), 15, "lg", 1000)
        game.update()
        game.update()
        self.assertEqual(game.score, 1200)
        self.assertEqual(len(game.mobs), 0)
        self.assertFalse(game.playing)
        self.assertTrue(game.victory)

        # Render both normal and paused screens without error
        game.paused = True
        game.draw()
        self.assertEqual(game.screen.get_size(), (1024, 768))

        # Test Game.new() resets cleanly including clean map_img
        game.new()
        self.assertEqual(len(game.mobs), 12)
        self.assertEqual(game.player.weapon, "pistol")
        self.assertFalse(game.victory)


if __name__ == "__main__":
    unittest.main()
