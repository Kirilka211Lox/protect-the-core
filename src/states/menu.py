import pygame

from src import settings
from src.hud import draw_resources
from src.state_machine import State
from src.ui import draw_panel, draw_text, draw_tilted_text, vertical_buttons

RESET_CONFIRM_FRAMES = 180


class MenuState(State):
    def __init__(self, game):
        super().__init__(game)
        (self.play_btn, self.upgrades_btn, self.rules_btn,
         self.prestige_btn, self.reset_btn, self.quit_btn) = vertical_buttons([
             ("play", settings.ACCENT_PLAY),
             ("upgrades", settings.ACCENT_WARN),
             ("rules & controls", settings.ACCENT_INFO),
             ("prestige", settings.ACCENT_META),
             ("reset progress", settings.ACCENT_DANGER),
             ("quit", settings.ACCENT_DANGER),
         ], settings.MENU_FIRST_BUTTON_Y)
        self.buttons = [self.play_btn, self.upgrades_btn, self.rules_btn,
                        self.prestige_btn, self.reset_btn, self.quit_btn]
        for button in (self.prestige_btn, self.reset_btn, self.quit_btn):
            button.font = "small"
        self.reset_confirm = 0

    def enter(self, **kwargs):
        self.reset_confirm = 0

    def handle_event(self, event):
        game = self.game
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                game.start_or_continue()
            elif event.key == pygame.K_ESCAPE:
                game.quit()
            return

        clicked = next((b for b in self.buttons if b.is_clicked(event)), None)
        if clicked is None:
            return
        game.audio.play("click")
        if clicked is self.play_btn:
            game.start_or_continue()
        elif clicked is self.upgrades_btn:
            game.states.change("upgrades")
        elif clicked is self.rules_btn:
            game.states.push("rules")
        elif clicked is self.prestige_btn:
            game.prestige()
        elif clicked is self.reset_btn:
            if self.reset_confirm > 0:
                game.reset_all_progress()
                self.reset_confirm = 0
            else:
                self.reset_confirm = RESET_CONFIRM_FRAMES
        elif clicked is self.quit_btn:
            game.quit()

    def update(self):
        if self.reset_confirm > 0:
            self.reset_confirm -= 1
        world = self.game.world
        self.play_btn.text = "continue" if world.started and not world.game_over else "play"
        gain = world.prestige_gain()
        self.prestige_btn.text = f"prestige (+{gain} core)" if gain > 0 else "prestige (need progress)"
        self.prestige_btn.disabled = gain <= 0
        self.reset_btn.text = "click again to confirm" if self.reset_confirm > 0 else "reset progress"

    def draw(self, surface):
        fonts = self.game.assets.fonts
        mouse = pygame.mouse.get_pos()
        self.game.assets.draw_background(surface)

        top = self.buttons[0].rect.top - 130
        bottom = self.buttons[-1].rect.bottom + 70
        panel = pygame.Rect(settings.CENTER_X - 260, top, 520, bottom - top)
        draw_panel(surface, panel)

        draw_tilted_text(surface, fonts["title"], "PROTECT THE CORE", settings.COLOR_TEXT,
                         (settings.CENTER_X, panel.top + 52), angle=2)
        hs = self.game.highscores
        draw_text(surface, fonts["tiny"], f"HIGH SCORE {hs.best_score}   BEST STAGE {hs.best_stage}",
                  settings.COLOR_SCORE, (settings.CENTER_X, panel.top + 96), anchor="center")

        for button in self.buttons:
            button.draw(surface, fonts, mouse)

        hint = "Enter play | Esc quit | M mute | F11 fullscreen"
        draw_text(surface, fonts["tiny"], hint, settings.COLOR_TEXT_MUTED,
                  (settings.CENTER_X, panel.bottom - 30), anchor="center")
        draw_resources(surface, self.game.progression, fonts)
