import pygame
#a lot of scary imports
from src import settings
from src.managers.assets import AssetManager
from src.managers.audio import AudioManager
from src.managers.highscore import HighScoreManager
from src.progression import Progression
from src.state_machine import StateMachine
from src.states.game_over import GameOverState
from src.states.menu import MenuState
from src.states.pause import PauseState
from src.states.play import PlayState
from src.states.rules import RulesState
from src.states.upgrades import UpgradesState
from src.world import World

#loading the main stuff
class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        flags = pygame.SCALED if settings.WINDOW_SCALED else 0
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), flags)
        pygame.display.set_caption(settings.TITLE)
        self._set_icon()
        self.clock = pygame.time.Clock()

        self.assets = AssetManager()
        self.audio = AudioManager()
        self.highscores = HighScoreManager(settings.HIGHSCORE_FILE)
        self.progression = Progression()
        self.world = World(self.progression, self.assets, self.audio)

        self.states = StateMachine()
        for name, state_cls in (("menu", MenuState), ("upgrades", UpgradesState),
                                ("play", PlayState), ("pause", PauseState),
                                ("rules", RulesState), ("game_over", GameOverState)):
            self.states.register(name, state_cls(self))
        self.states.change("menu")
        self.running = True

    @staticmethod
    def _set_icon():
        icon_path = settings.IMAGES_DIR / "icon.png"
        try:
            pygame.display.set_icon(pygame.image.load(str(icon_path)))
        except (pygame.error, FileNotFoundError, OSError):
            pass
#do you wanna play?
    def start_or_continue(self):
        if self.world.game_over:
            self.world.reset()
        self.states.change("play")
#checking the prestige thingy
    def prestige(self):
        gain = self.world.prestige_gain()
        if gain <= 0:
            return
        self.progression.reset_for_prestige(gain)
        self.world.reset()
        self.audio.play("upgrade")
#lose everything you've accomplished and start from 0 with nothing
    def reset_all_progress(self):
        self.progression.reset_all()
        self.world.reset()

    def quit(self):
        self.running = False
#buttons everywhereworking
    def handle_global_event(self, event):
        if event.type == pygame.QUIT:
            self.quit()
            return True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                self.audio.toggle_mute()
                return True
            if event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
                return True
            if event.key == pygame.K_F12:
                self.save_screenshot()
                return True
        return False
#idk why i did it, wanted screenshots ig
    def save_screenshot(self):
        folder = settings.SCREENSHOTS_DIR
        folder.mkdir(parents=True, exist_ok=True)
        index = 1
        while (folder / f"screenshot_{index:02d}.png").exists():
            index += 1
        try:
            pygame.image.save(self.screen, str(folder / f"screenshot_{index:02d}.png"))
        except pygame.error:
            return
        self.audio.play("click")

    def run(self):
        self.audio.play_music()
        while self.running:
            for event in pygame.event.get():
                if not self.handle_global_event(event):
                    self.states.handle_event(event)
                if not self.running:
                    break
            self.states.update()
            self.states.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(settings.FPS)
        pygame.quit()
