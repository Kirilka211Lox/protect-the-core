import pygame

from src import settings


class AudioManager:
    def __init__(self):
        self.enabled = self._init_mixer()
        self.muted = False
        self.sounds = {}
        self._last_played = {}
        if self.enabled:
            self._load_sounds()

    @staticmethod
    def _init_mixer():
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(24)
        except pygame.error:
            return False
        return True

    def _load_sounds(self):
        for name, filename in settings.SOUND_FILES.items():
            path = settings.SOUNDS_DIR / filename
            try:
                sound = pygame.mixer.Sound(str(path))
            except (pygame.error, FileNotFoundError, OSError):
                continue
            sound.set_volume(settings.SFX_VOLUME)
            self.sounds[name] = sound

    def play(self, name):
        if not self.enabled or self.muted:
            return
        sound = self.sounds.get(name)
        if sound is None:
            return
        now = pygame.time.get_ticks()
        min_gap = settings.SOUND_MIN_INTERVAL_MS.get(name, 0)
        if now - self._last_played.get(name, -10**9) < min_gap:
            return
        self._last_played[name] = now
        sound.play()

    def play_music(self):
        if not self.enabled or not settings.MUSIC_FILE.exists():
            return
        try:
            pygame.mixer.music.load(str(settings.MUSIC_FILE))
            pygame.mixer.music.set_volume(0.0 if self.muted else settings.MUSIC_VOLUME)
            pygame.mixer.music.play(loops=-1)
        except pygame.error:
            pass

    def toggle_mute(self):
        self.muted = not self.muted
        if self.enabled:
            pygame.mixer.music.set_volume(0.0 if self.muted else settings.MUSIC_VOLUME)
        return self.muted
