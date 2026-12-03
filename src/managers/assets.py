import pygame

from src import settings

IMAGE_SPECS = {
    "core": (60, settings.COLOR_CORE),
    "tower_laser": (15, (224, 70, 38)),
    "tower_shooter": (15, (214, 168, 54)),
    "tower_circle": (11, (232, 144, 112)),
    "tower_stunner": (16, (62, 128, 122)),
    "tower_nanite": (16, (120, 150, 96)),
    "tower_railgun": (17, (126, 76, 108)),
    "bullet": (6, (43, 34, 28)),
    "enemy_bullet": (8, (184, 78, 56)),
    "enemy_weak": (10, (128, 132, 60)),
    "enemy_strong": (16, (150, 56, 44)),
    "enemy_fast": (13, (88, 98, 140)),
    "enemy_shooter": (12, (200, 130, 40)),
    "enemy_splitter": (13, (160, 120, 170)),
    "enemy_shard": (7, (160, 120, 170)),
    "enemy_shield": (15, (62, 128, 122)),
    "enemy_sapper": (13, (180, 196, 60)),
    "enemy_boss": (28, (214, 96, 120)),
}

TOWER_IMAGE_NAMES = {
    "laser_tower": "tower_laser",
    "shooter_tower": "tower_shooter",
    "laser_circle": "tower_circle",
    "stunner_tower": "tower_stunner",
    "nanite_tower": "tower_nanite",
    "railgun_tower": "tower_railgun",
}

HURT_FLASH = (43, 34, 28, 255)
SLOW_TINT = (150, 200, 235)


class AssetManager:
    def __init__(self):
        self.fonts = {
            name: self._load_font(settings.TITLE_FONT_FILE if name == "title" else settings.FONT_FILE, size)
            for name, size in settings.FONT_SIZES.items()
        }
        self.images = {name: self._load_image(name, size, color)
                       for name, (size, color) in IMAGE_SPECS.items()}
        self.background = self._load_background()
        self.enemy_frames = {kind: self._make_enemy_frames(self.images[f"enemy_{kind}"])
                             for kind in settings.ENEMY_TYPES}

    @staticmethod
    def _load_font(path, size):
        if path.exists():
            try:
                return pygame.font.Font(str(path), size)
            except (pygame.error, OSError):
                pass
        return pygame.font.SysFont("courier", size, bold=True)

    @staticmethod
    def _fallback_image(size, color):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        surf.fill(color)
        return surf

    def _load_image(self, name, size, color):
        path = settings.IMAGES_DIR / f"{name}.png"
        try:
            image = pygame.image.load(str(path)).convert_alpha()
        except (pygame.error, FileNotFoundError, OSError):
            return self._fallback_image(size, color)
        if image.get_size() != (size, size):
            image = pygame.transform.smoothscale(image, (size, size))
        return image

    @staticmethod
    def _load_background():
        path = settings.IMAGES_DIR / "background.png"
        try:
            image = pygame.image.load(str(path)).convert()
        except (pygame.error, FileNotFoundError, OSError):
            return None
        target = (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        if image.get_size() != target:
            image = pygame.transform.smoothscale(image, target)
        return image

    @staticmethod
    def _make_enemy_frames(base):
        hurt = base.copy()
        hurt.fill(HURT_FLASH, special_flags=pygame.BLEND_RGBA_MIN)
        slow = base.copy()
        slow.fill(SLOW_TINT, special_flags=pygame.BLEND_RGB_MULT)
        return {"normal": base, "hurt": hurt, "slow": slow}

    def font(self, name):
        return self.fonts[name]

    def tower_image(self, kind):
        return self.images[TOWER_IMAGE_NAMES[kind]]

    def draw_background(self, surface):
        if self.background is not None:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill(settings.COLOR_BG)
