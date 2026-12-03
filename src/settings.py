import sys
from pathlib import Path
from typing import NamedTuple
#you only go here for two reasons - you're either a weakling that can't beat the intended difficulty or a man that wants more fun.
if getattr(sys, "frozen", False):
    # Packaged .exe: bundled assets live in the unpack folder,
    # saves and screenshots go next to the .exe.
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
    BUNDLE_DIR = BASE_DIR
ASSETS_DIR = BUNDLE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
FONTS_DIR = ASSETS_DIR / "fonts"
DATA_DIR = BASE_DIR / "data"
SCREENSHOTS_DIR = BASE_DIR / "docs" / "screenshots"

FONT_FILE = FONTS_DIR / "FreeMonoBold.ttf"
TITLE_FONT_FILE = FONTS_DIR / "Anton-Regular.ttf"
MUSIC_FILE = SOUNDS_DIR / "music_loop.wav"
HIGHSCORE_FILE = DATA_DIR / "highscore.json"

TITLE = "Protect the Core"
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2
FPS = 60
WINDOW_SCALED = True

FONT_SIZES = {"title": 58, "normal": 25, "small": 20, "tiny": 15}

MUSIC_VOLUME = 0.35
SFX_VOLUME = 0.55
SOUND_FILES = {
    "shoot": "shoot.wav",
    "rail": "rail.wav",
    "enemy_die": "enemy_die.wav",
    "core_hit": "core_hit.wav",
    "gear": "gear.wav",
    "upgrade": "upgrade.wav",
    "click": "click.wav",
    "build": "build.wav",
    "boss": "boss.wav",
    "explosion": "explosion.wav",
    "stage_clear": "stage_clear.wav",
    "game_over": "game_over.wav",
}
SOUND_MIN_INTERVAL_MS = {
    "shoot": 70,
    "enemy_die": 45,
    "core_hit": 120,
    "gear": 60,
    "rail": 60,
    "explosion": 80,
}

COLOR_BG = (222, 211, 182)
COLOR_INK = (43, 34, 28)
COLOR_PANEL = (238, 229, 204)
COLOR_PANEL_DARK = (204, 193, 166)
COLOR_BORDER = COLOR_INK
COLOR_BORDER_SOFT = (150, 136, 112)
COLOR_SHADOW = COLOR_INK
SHADOW_OFFSET = 5
BORDER_WIDTH = 3
COLOR_TEXT = COLOR_INK
COLOR_TEXT_DIM = (98, 84, 70)
COLOR_TEXT_MUTED = (146, 132, 110)

COLOR_MUSTARD = (214, 168, 54)
COLOR_BRICK = (184, 78, 56)
COLOR_SAGE = (146, 170, 124)
COLOR_PLUM = (126, 76, 108)
COLOR_TEAL = (62, 128, 122)
COLOR_SALMON = (232, 144, 112)
COLOR_SLATE = (88, 98, 140)

COLOR_CORE = (126, 76, 108)

COLOR_LASER = (224, 70, 38)
COLOR_LASER_GLOW = (250, 196, 120)
COLOR_CIRCLE_RANGE = (196, 120, 100)
COLOR_SHOOTER_BARREL = COLOR_INK
COLOR_STUNNER_RING = (40, 120, 140)
COLOR_NANITE_PULSE = (70, 130, 60)
COLOR_RAILGUN_BEAM = (126, 60, 140)
COLOR_RAIL_CORE = (250, 238, 210)
COLOR_SHIELD_ARC = (24, 92, 100)
COLOR_SPARK = (224, 90, 30)
COLOR_EXPLOSION = (200, 96, 30)
COLOR_REBUILD = (70, 130, 60)

COLOR_EXP = (36, 104, 116)
COLOR_GEARS = (150, 92, 24)
COLOR_SCORE = (160, 104, 10)
COLOR_STAGE = (116, 64, 116)
COLOR_HP = (176, 50, 44)
COLOR_GOOD = (58, 118, 52)
COLOR_BAD = (172, 60, 48)

ACCENT_PLAY = COLOR_SAGE
ACCENT_INFO = (150, 178, 190)
ACCENT_WARN = COLOR_MUSTARD
ACCENT_DANGER = COLOR_SALMON
ACCENT_META = (190, 150, 186)

INITIAL_EXP = 15
INITIAL_GEARS = 8
INITIAL_CORE_HEALTH = 100
BASE_GEAR_DROP_CHANCE = 0.28
MAX_GEAR_DROP_CHANCE = 0.85
BASE_EXP_MULT = 1.0
BASE_PRINTER_INTERVAL = 900
MIN_PRINTER_INTERVAL = 180
REBUILD_DELAY = 180

SCORE_PER_EXP_POINT = 10
SCORE_BOSS_STAGE_BONUS = 250

TOWER_TYPES = {
    "laser_tower": {
        "hotkey": "Q", "label": "laser", "gear_cost": 1, "build_cooldown": 50,
        "health": 85, "size": 15, "card_color": (224, 70, 38),
    },
    "shooter_tower": {
        "hotkey": "W", "label": "shooter", "gear_cost": 2, "build_cooldown": 80,
        "health": 90, "size": 15, "card_color": (214, 168, 54),
    },
    "laser_circle": {
        "hotkey": "E", "label": "circle", "gear_cost": 2, "build_cooldown": 130,
        "health": 0, "size": 11, "card_color": (232, 144, 112),
    },
    "stunner_tower": {
        "hotkey": "R", "label": "stunner", "gear_cost": 2, "build_cooldown": 110,
        "health": 95, "size": 16, "card_color": (62, 128, 122),
    },
    "nanite_tower": {
        "hotkey": "T", "label": "nanite", "gear_cost": 2, "build_cooldown": 120,
        "health": 95, "size": 16, "card_color": (120, 150, 96),
    },
    "railgun_tower": {
        "hotkey": "Y", "label": "railgun", "gear_cost": 3, "build_cooldown": 140,
        "health": 85, "size": 17, "card_color": (126, 76, 108),
    },
}
TOWER_ORDER = list(TOWER_TYPES)

BASE_LASER_DAMAGE = 1
BASE_LASER_RANGE = 170

BASE_SHOOTER_DAMAGE = 8
BASE_SHOOTER_RANGE = 135
BASE_SHOOTER_COOLDOWN = 38
MIN_SHOOTER_COOLDOWN = 14
BULLET_SPEED = 7.0
BULLET_LIFE = 60

BASE_CIRCLE_DAMAGE = 1
BASE_CIRCLE_RADIUS = 72
BASE_CIRCLE_MAX_ENEMIES = 2

BASE_STUNNER_RADIUS = 105
BASE_STUNNER_SLOW = 0.42
MAX_STUNNER_SLOW = 0.75
STUNNER_COOLDOWN = 110
STUNNER_SLOW_FRAMES = 140

NANITE_RADIUS = 125
BASE_NANITE_HEAL = 14
NANITE_COOLDOWN = 95
NANITE_TARGETS = 2

BASE_RAILGUN_DAMAGE = 38
RAILGUN_RANGE = 310
RAILGUN_COOLDOWN = 135
BASE_RAILGUN_PIERCE = 2

ENEMY_TYPES = {
    "weak": {"size": 10, "health": 32, "speed": 1.45, "core_damage": 10, "exp": 4, "shield": 0},
    "strong": {"size": 16, "health": 75, "speed": 0.95, "core_damage": 15, "exp": 10, "shield": 0},
    "fast": {"size": 13, "health": 18, "speed": 2.6, "core_damage": 16, "exp": 5, "shield": 0},
    "shooter": {"size": 12, "health": 34, "speed": 1.15, "core_damage": 0, "exp": 8, "shield": 0},
    "splitter": {"size": 13, "health": 28, "speed": 1.35, "core_damage": 8, "exp": 6, "shield": 0},
    "shard": {"size": 7, "health": 10, "speed": 2.3, "core_damage": 4, "exp": 2, "shield": 0},
    "shield": {"size": 15, "health": 45, "speed": 1.05, "core_damage": 12, "exp": 9, "shield": 40},
    "sapper": {"size": 13, "health": 22, "speed": 2.1, "core_damage": 12, "exp": 6, "shield": 0},
    "boss": {"size": 28, "health": 260, "speed": 0.72, "core_damage": 30, "exp": 35, "shield": 0},
}
BOSS_HEALTH_PER_STAGE = 110
BOSS_EXP_PER_STAGE = 10
ENEMY_HP_PER_BIG_TIER = 0.10

ENEMY_SPAWN_POOL = [
    (0, "weak", 55),
    (1, "fast", 25),
    (1, "splitter", 22),
    (2, "strong", 20),
    (2, "sapper", 18),
    (3, "shooter", 18),
    (3, "shield", 18),
]

ENEMY_BULLET_SPEED = 4.8
ENEMY_BULLET_LIFE = 75
ENEMY_BULLET_DAMAGE = 10
SHOOTER_ENEMY_RANGE = 320.0
SHOOTER_ENEMY_ORBIT = 210.0

SAPPER_BLAST_RADIUS = 65.0
SAPPER_BUILDING_DAMAGE = 38
SAPPER_CORE_DAMAGE = 12

SHIELD_FRONT_DOT = 0.25
SHIELD_ABSORB = 0.5

ENEMY_MIN_SPACING = 12
SPATIAL_CELL = 40

KILLS_PER_STAGE = 25
BASE_SPAWN_INTERVAL = 105
MIN_SPAWN_INTERVAL = 32
MAX_ACTIVE_ENEMIES = 85
SMALL_SCALE_STEP = 6
BIG_SCALE_STEP = 3


class TreeNode(NamedTuple):
    key: str
    title: str
    base_cost: int
    max_level: int
    grid_x: float
    grid_y: int
    requires: dict
    unlocks_tower: str | None = None


UPGRADE_COST_GROWTH = 1.35

TREE_NODES = [
    TreeNode("laser_damage", "Laser Power (x3: +Link)", 10, 6, -1.15, 0, {}),
    TreeNode("exp_boost", "EXP Amplifier (+20%)", 10, 6, 0.0, 0, {}),
    TreeNode("gear_chance", "Salvage Odds (+8%)", 12, 5, 1.15, 0, {}),

    TreeNode("laser_range", "Laser Span", 10, 5, -1.75, 1, {"laser_damage": 1}),
    TreeNode("core_health", "Core Plating (+25 HP)", 12, 6, -0.55, 1, {"laser_damage": 1}),
    TreeNode("gear_printer", "Gear Printer", 18, 5, 1.15, 1, {"gear_chance": 1}),

    TreeNode("unlock_shooter", "Unlock: Shooter [W]", 20, 1, -1.75, 2,
             {"laser_range": 1}, "shooter_tower"),
    TreeNode("unlock_circle", "Unlock: Circle [E]", 20, 1, -0.55, 2,
             {"core_health": 1}, "laser_circle"),

    TreeNode("shooter_damage", "Caliber (x3: 2x Burst)", 14, 6, -2.35, 3, {"unlock_shooter": 1}),
    TreeNode("shooter_speed", "Shooter Cycle", 16, 4, -1.25, 3, {"unlock_shooter": 1}),
    TreeNode("circle_damage", "Voltage (x3: +Target)", 14, 6, -0.15, 3, {"unlock_circle": 1}),
    TreeNode("circle_range", "Circle Radius", 14, 5, 0.95, 3, {"unlock_circle": 1}),

    TreeNode("unlock_railgun", "Unlock: Railgun [Y]", 40, 1, -1.85, 4,
             {"shooter_damage": 1, "shooter_speed": 1}, "railgun_tower"),
    TreeNode("unlock_stunner", "Unlock: Stunner [R]", 34, 1, -0.15, 4,
             {"circle_range": 1}, "stunner_tower"),
    TreeNode("unlock_nanite", "Unlock: Nanite [T]", 34, 1, 1.35, 4,
             {"circle_damage": 1}, "nanite_tower"),

    TreeNode("railgun_damage", "Rail Slug", 24, 5, -2.4, 5, {"unlock_railgun": 1}),
    TreeNode("railgun_pierce", "Rail Pierce", 28, 3, -1.25, 5, {"unlock_railgun": 1}),
    TreeNode("stunner_slow", "Cryo Chill", 18, 4, -0.3, 5, {"unlock_stunner": 1}),
    TreeNode("stunner_radius", "Cryo Field", 18, 4, 0.8, 5, {"unlock_stunner": 1}),
    TreeNode("nanite_heal", "Nanite Output", 18, 5, 1.85, 5, {"unlock_nanite": 1}),
]
TREE_NODE_MAP = {node.key: node for node in TREE_NODES}


class MetaNode(NamedTuple):
    key: str
    title: str
    cost: int
    max_level: int


META_NODES = [
    MetaNode("meta_exp", "Core EXP (+25%/lv)", 1, 8),
    MetaNode("meta_gears", "Start Gears (+3/lv)", 1, 6),
    MetaNode("meta_rebuild", "Auto-Rebuild Towers", 3, 1),
]

MENU_BUTTON_W = 300
MENU_BUTTON_H = 48
MENU_BUTTON_GAP = 12
MENU_FIRST_BUTTON_Y = CENTER_Y - 150

TREE_NODE_W = 228
TREE_NODE_H = 56
TREE_COL_SPACING = 252
TREE_ROW_SPACING = 104
TREE_TOP_Y = 115

META_NODE_W = 270
META_NODE_H = 46
META_NODE_GAP = 14
META_NODES_Y = SCREEN_HEIGHT - 134

BACK_BUTTON_RECT = (CENTER_X - 130, SCREEN_HEIGHT - 75, 260, 44)
HUD_PAUSE_RECT = (SCREEN_WIDTH - 148, 16, 132, 38)

BUILD_CARD_W = 265
BUILD_CARD_H = 40
BUILD_CARD_GAP = 7
BUILD_CARD_MARGIN = 18
