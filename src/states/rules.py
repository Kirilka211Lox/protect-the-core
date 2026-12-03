import pygame
#just a really big text wall nothintg much
from src import settings
from src.state_machine import State
from src.ui import Button, draw_panel, draw_text, draw_tilted_text

GOAL_LINES = [
    "Enemies spawn at the screen edges and rush the CORE in the centre.",
    "Build towers to stop them. If the core's HP reaches 0, the run is over.",
    "Every 25 kills a BOSS appears; killing it advances you to the next stage.",
    "Kills give SCORE, EXP (for upgrades) and sometimes GEARS (for building).",
]

CONTROL_LINES = [
    ("Q W E R T Y", "build a tower at the mouse cursor (costs gears)"),
    ("P / Esc", "pause the game"),
    ("M", "mute / unmute music and sounds"),
    ("F11", "toggle fullscreen"),
    ("F12", "save a screenshot to docs/screenshots"),
    ("Enter", "play from the main menu"),
    ("Esc in menu", "quit the game"),
]

TOWER_LINES = [
    ("Q laser", "links to nearby lasers; the beam burns anything crossing it"),
    ("W shooter", "fires bullets with lead aiming at the nearest enemy"),
    ("E circle", "indestructible emitter, zaps the closest enemies"),
    ("R stunner", "pulse that slows enemies in its radius"),
    ("T nanite", "repairs the two most damaged towers nearby"),
    ("Y railgun", "slow, heavy piercing shot at the toughest target"),
]

ENEMY_LINES = [
    ("the eye", "keeps distance and shoots your towers"),
    ("the crescent", "its shield blocks damage coming from the core side"),
    ("the bomb", "runs at towers and explodes"),
    ("cracked triangle", "splits into 3 shards on death"),
]

META_LINES = [
    "EXP and gears survive a restart; a new run always starts with at least 8 gears.",
    "Spend EXP in the upgrade tree to unlock new towers.",
    "PRESTIGE resets the tree and EXP for CORES, which buy permanent bonuses.",
]


class RulesState(State):
    def __init__(self, game):
        super().__init__(game)
        self.back_btn = Button(settings.BACK_BUTTON_RECT, "back [Esc]", font="small")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.states.pop()
        elif self.back_btn.is_clicked(event):
            self.game.audio.play("click")
            self.game.states.pop()

    def draw(self, surface):
        fonts = self.game.assets.fonts
        self.game.assets.draw_background(surface)
        panel = pygame.Rect(0, 0, 1240, 860)
        panel.midtop = (settings.CENTER_X, 50)
        draw_panel(surface, panel)

        draw_tilted_text(surface, fonts["title"], "HOW TO PLAY", settings.COLOR_TEXT,
                         (settings.CENTER_X, panel.top + 45), angle=1.5)
        x = panel.x + 50
        y = panel.top + 95
        small, tiny = fonts["small"], fonts["tiny"]

        y = self._section(surface, small, "Goal", x, y)
        for line in GOAL_LINES:
            draw_text(surface, tiny, line, settings.COLOR_TEXT_DIM, (x, y))
            y += 22

        y = self._section(surface, small, "Controls", x, y + 14)
        y = self._pairs(surface, tiny, CONTROL_LINES, x, y, settings.COLOR_EXP)

        y = self._section(surface, small, "Towers", x, y + 14)
        y = self._pairs(surface, tiny, TOWER_LINES, x, y, settings.COLOR_GEARS)

        y = self._section(surface, small, "Tricky enemies", x, y + 14)
        y = self._pairs(surface, tiny, ENEMY_LINES, x, y, settings.COLOR_HP)

        y = self._section(surface, small, "Progression", x, y + 14)
        for line in META_LINES:
            draw_text(surface, tiny, line, settings.COLOR_TEXT_DIM, (x, y))
            y += 22

        self.back_btn.draw(surface, fonts, pygame.mouse.get_pos())

    @staticmethod
    def _section(surface, font, title, x, y):
        draw_text(surface, font, title, settings.COLOR_STAGE, (x, y))
        return y + 30

    @staticmethod
    def _pairs(surface, font, pairs, x, y, key_color):
        for key, text in pairs:
            draw_text(surface, font, key, key_color, (x, y))
            draw_text(surface, font, text, settings.COLOR_TEXT_DIM, (x + 210, y))
            y += 22
        return y
