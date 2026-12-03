import pygame

from src import settings
from src.hud import draw_build_cards, draw_controls_hint, draw_hud
from src.state_machine import State
from src.ui import Button

BUILD_KEYS = {
    pygame.K_q: "laser_tower",
    pygame.K_w: "shooter_tower",
    pygame.K_e: "laser_circle",
    pygame.K_r: "stunner_tower",
    pygame.K_t: "nanite_tower",
    pygame.K_y: "railgun_tower",
}


class PlayState(State):
    def __init__(self, game):
        super().__init__(game)
        self.pause_btn = Button(settings.HUD_PAUSE_RECT, "pause [P]", settings.ACCENT_WARN, font="small")

    def handle_event(self, event):
        game = self.game
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                game.states.push("pause")
            elif event.key in BUILD_KEYS:
                game.world.try_build(BUILD_KEYS[event.key], pygame.mouse.get_pos())
        elif self.pause_btn.is_clicked(event):
            game.audio.play("click")
            game.states.push("pause")

    def update(self):
        world = self.game.world
        world.update()
        if world.game_over:
            self.game.states.push("game_over")

    def draw(self, surface):
        game = self.game
        fonts = game.assets.fonts
        mouse = pygame.mouse.get_pos()
        game.world.draw(surface, mouse)
        draw_hud(surface, game.world, game.highscores, fonts)
        draw_build_cards(surface, game.world, fonts)
        draw_controls_hint(surface, fonts)
        self.pause_btn.draw(surface, fonts, mouse)
