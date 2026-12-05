import pathlib
import unittest

import pygame
import pytmx


ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestSettingsAndAssets(unittest.TestCase):
    def test_settings_constants_and_weapons(self):
        import settings

        self.assertEqual(settings.WIDTH, 1024)
        self.assertEqual(settings.HEIGHT, 768)
        self.assertEqual(settings.FPS, 60)
        self.assertEqual(settings.TILESIZE, 64)
        self.assertIn("pistol", settings.WEAPONS)
        self.assertIn("shotgun", settings.WEAPONS)
        self.assertGreater(settings.WEAPONS["shotgun"]["bullet_count"], 1)
        self.assertGreater(len(settings.DAMAGE_ALPHA), 0)

    def test_required_assets_exist_and_load(self):
        import settings

        required_imgs = [
            settings.PLAYER_IMG,
            settings.PLAYER_SHOTGUN_IMG,
            settings.MOB_IMG,
            settings.BULLET_IMG,
            settings.BULLET_SM_IMG,
            settings.MUZZLE_FLASH_IMG,
            settings.SPLAT_IMG,
            *settings.ITEM_IMAGES.values(),
        ]
        for img_name in required_imgs:
            path = ROOT / "img" / img_name
            self.assertTrue(path.exists(), f"Missing image asset: {path}")

        for snd_name in [
            settings.PLAYER_HIT_SOUND,
            *settings.WEAPON_SOUNDS["pistol"],
            *settings.WEAPON_SOUNDS["shotgun"],
            *settings.ZOMBIE_HIT_SOUNDS,
            *settings.ZOMBIE_MOAN_SOUNDS,
            *settings.EFFECT_SOUNDS.values(),
        ]:
            path = ROOT / "snd" / snd_name
            self.assertTrue(path.exists(), f"Missing sound asset: {path}")

        self.assertTrue((ROOT / "music" / settings.BG_MUSIC).exists())
        tmx_path = ROOT / "maps" / settings.MAP_FILE
        self.assertTrue(tmx_path.exists(), f"Missing TMX map: {tmx_path}")

        pygame.display.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)
        except pygame.error:
            pygame.display.set_mode((1, 1))
        tmx = pytmx.load_pygame(str(tmx_path), pixelalpha=True)
        self.assertGreaterEqual(tmx.width, 20)
        self.assertGreaterEqual(tmx.height, 15)
        obj_names = {obj.name for obj in tmx.objects}
        self.assertIn("player", obj_names)
        self.assertIn("zombie", obj_names)
        self.assertIn("wall", obj_names)
        self.assertIn("health", obj_names)
        self.assertIn("shotgun", obj_names)


if __name__ == "__main__":
    unittest.main()
