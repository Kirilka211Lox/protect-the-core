import pygame
#sad to see the gameover being fully made by AI
from src import settings
from src.state_machine import State
from src.ui import draw_panel, draw_text, draw_tilted_text, make_dim_overlay, vertical_buttons


class GameOverState(State):
    is_overlay = True

    def __init__(self, game):
        super().__init__(game)
        self.overlay = make_dim_overlay(185)
        self.restart_btn, self.upgrades_btn, self.menu_btn = vertical_buttons([
            ("restart [R]", settings.ACCENT_PLAY),
            ("upgrades", settings.ACCENT_WARN),
            ("main menu [Esc]", settings.ACCENT_INFO),
        ], settings.CENTER_Y + 60)
        self.buttons = [self.restart_btn, self.upgrades_btn, self.menu_btn]
        self.new_record = False
        self.score = 0
        self.stage = 1
        self.kills = 0

    def enter(self, **kwargs):
        world = self.game.world
        self.score = world.score
        self.stage = world.stage
        self.kills = world.kills
        self.new_record = self.game.highscores.submit(self.score, self.stage)

    def _restart(self):
        self.game.world.reset()
        self.game.states.change("play")

    def handle_event(self, event):
        game = self.game
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                self._restart()
            elif event.key == pygame.K_ESCAPE:
                game.states.change("menu")
            return
        clicked = next((b for b in self.buttons if b.is_clicked(event)), None)
        if clicked is None:
            return
        game.audio.play("click")
        if clicked is self.restart_btn:
            self._restart()
        elif clicked is self.upgrades_btn:
            game.states.change("upgrades")
        elif clicked is self.menu_btn:
            game.states.change("menu")

    def draw(self, surface):
        fonts = self.game.assets.fonts
        hs = self.game.highscores
        surface.blit(self.overlay, (0, 0))

        panel = pygame.Rect(0, 0, 520, 470)
        panel.center = (settings.CENTER_X, settings.CENTER_Y + 30)
        draw_panel(surface, panel)
        cx = settings.CENTER_X
        draw_tilted_text(surface, fonts["title"], "CORE DESTROYED", settings.COLOR_HP,
                         (cx, panel.top + 50), angle=-3)
        draw_text(surface, fonts["normal"], f"SCORE  {self.score}", settings.COLOR_SCORE,
                  (cx, panel.top + 110), anchor="center")
        if self.new_record:
            draw_text(surface, fonts["small"], "NEW HIGH SCORE!", settings.COLOR_GOOD,
                      (cx, panel.top + 145), anchor="center")
        else:
            draw_text(surface, fonts["small"], f"HIGH SCORE  {hs.best_score}", settings.COLOR_TEXT_DIM,
                      (cx, panel.top + 145), anchor="center")
        draw_text(surface, fonts["tiny"],
                  f"stage reached {self.stage}  |  kills {self.kills}  |  best stage {hs.best_stage}",
                  settings.COLOR_STAGE, (cx, panel.top + 180), anchor="center")
        draw_text(surface, fonts["tiny"], "EXP and gears are kept (min 8 gears per run)",
                  settings.COLOR_TEXT_MUTED, (cx, panel.top + 205), anchor="center")

        mouse = pygame.mouse.get_pos()
        for button in self.buttons:
            button.draw(surface, fonts, mouse)
