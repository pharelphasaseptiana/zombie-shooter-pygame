import pathlib
import types
import unittest

import pygame


ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestTilemapAndCamera(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))

    def test_collide_hit_rect_uses_hit_rect_against_rect(self):
        from tilemap import collide_hit_rect

        one = types.SimpleNamespace(rect=pygame.Rect(0, 0, 100, 100), hit_rect=pygame.Rect(200, 200, 20, 20))
        two = types.SimpleNamespace(rect=pygame.Rect(10, 10, 20, 20))
        self.assertFalse(collide_hit_rect(one, two))

        two_hit = types.SimpleNamespace(rect=pygame.Rect(205, 205, 20, 20))
        self.assertTrue(collide_hit_rect(one, two_hit))

    def test_tiled_map_and_camera_clamping(self):
        import settings
        from tilemap import Camera, TiledMap

        tmap = TiledMap(str(ROOT / "maps" / settings.MAP_FILE))
        self.assertEqual(tmap.width, 32 * 64)
        self.assertEqual(tmap.height, 24 * 64)

        surf = tmap.make_map()
        self.assertIsInstance(surf, pygame.Surface)
        self.assertEqual(surf.get_size(), (tmap.width, tmap.height))

        cam = Camera(tmap.width, tmap.height)
        # Near top-left corner clamps to 0, 0
        target_tl = types.SimpleNamespace(rect=pygame.Rect(50, 50, 32, 32))
        cam.update(target_tl)
        self.assertEqual(cam.camera.topleft, (0, 0))

        # Near bottom-right corner clamps to -(width - WIDTH), -(height - HEIGHT)
        target_br = types.SimpleNamespace(rect=pygame.Rect(tmap.width - 50, tmap.height - 50, 32, 32))
        cam.update(target_br)
        self.assertEqual(cam.camera.topleft, (-(tmap.width - settings.WIDTH), -(tmap.height - settings.HEIGHT)))

        # Center target moves camera smoothly
        target_mid = types.SimpleNamespace(rect=pygame.Rect(1000, 750, 32, 32))
        cam.update(target_mid)
        shifted = cam.apply_rect(pygame.Rect(1000, 750, 32, 32))
        self.assertGreater(shifted.x, 0)
        self.assertLess(shifted.x, settings.WIDTH)


if __name__ == "__main__":
    unittest.main()
