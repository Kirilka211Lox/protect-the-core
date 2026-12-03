import pygame

from src import settings
from src.state_machine import State
from src.ui import draw_panel, draw_text, draw_tilted_text, make_dim_overlay, vertical_buttons


class PauseState(State):
    is_overlay = True

    def __init__(self, game):
        super().__init__(game)
        self.overlay = make_dim_overlay()
        self.resume_btn, self.restart_btn, self.rules_btn, self.menu_btn = vertical_buttons([
            ("resume", settings.ACCENT_PLAY),
            ("restart run", settings.ACCENT_WARN),
            ("rules & controls", settings.ACCENT_INFO),
            ("main menu", settings.ACCENT_DANGER),
        ], settings.CENTER_Y - 90)
        self.buttons = [self.resume_btn, self.restart_btn, self.rules_btn, self.menu_btn]

    def handle_event(self, event):
        game = self.game
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            game.states.pop()
            return
        clicked = next((b for b in self.buttons if b.is_clicked(event)), None)
        if clicked is None:
            return
        game.audio.play("click")
        if clicked is self.resume_btn:
            game.states.pop()
        elif clicked is self.restart_btn:
            game.world.reset()
            game.states.pop()
        elif clicked is self.rules_btn:
            game.states.push("rules")
        elif clicked is self.menu_btn:
            game.states.change("menu")

    def draw(self, surface):
        fonts = self.game.assets.fonts
        surface.blit(self.overlay, (0, 0))
        panel = pygame.Rect(0, 0, 420, 400)
        panel.center = (settings.CENTER_X, settings.CENTER_Y + 10)
        draw_panel(surface, panel)
        draw_tilted_text(surface, fonts["title"], "PAUSED", settings.COLOR_TEXT,
                         (settings.CENTER_X, panel.top + 50), angle=-2)
        mouse = pygame.mouse.get_pos()
        for button in self.buttons:
            button.draw(surface, fonts, mouse)
        draw_text(surface, fonts["tiny"], "P / Esc - resume", settings.COLOR_TEXT_MUTED,
                  (settings.CENTER_X, panel.bottom - 22), anchor="center")
