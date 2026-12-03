import random

import pygame

from src import settings


class Effect:
    layer = "over"

    def __init__(self, life):
        self.life = life
        self.max_life = life

    @property
    def alive(self):
        return self.life > 0

    @property
    def progress(self):
        return 1.0 - self.life / self.max_life

    def update(self):
        self.life -= 1

    def draw(self, surface, fonts):
        raise NotImplementedError


class Spark(Effect):
    def __init__(self, pos, life=4, jitter=6):
        super().__init__(life)
        self.x = pos[0] + random.randint(-jitter, jitter)
        self.y = pos[1] + random.randint(-jitter, jitter)

    def draw(self, surface, fonts):
        pygame.draw.rect(surface, settings.COLOR_SPARK, (round(self.x), round(self.y), 3, 3))


class Explosion(Effect):
    def __init__(self, pos, radius):
        super().__init__(12)
        self.x, self.y = pos
        self.radius = radius

    def draw(self, surface, fonts):
        r = max(4, round(self.radius * (0.35 + 0.65 * self.progress)))
        pygame.draw.circle(surface, settings.COLOR_EXPLOSION, (round(self.x), round(self.y)), r, 2)


class PulseRing(Effect):
    layer = "under"

    def __init__(self, pos, radius, color):
        super().__init__(14)
        self.x, self.y = pos
        self.radius = radius
        self.color = color

    def draw(self, surface, fonts):
        r = max(6, round(self.radius * (0.2 + 0.8 * self.progress)))
        pygame.draw.circle(surface, self.color, (round(self.x), round(self.y)), r, 2)


class RailBeam(Effect):
    def __init__(self, start, end):
        super().__init__(10)
        self.start = start
        self.end = end

    def draw(self, surface, fonts):
        width = max(1, round(5 * self.life / self.max_life))
        pygame.draw.line(surface, settings.COLOR_RAILGUN_BEAM, self.start, self.end, width)
        pygame.draw.line(surface, settings.COLOR_RAIL_CORE, self.start, self.end, 1)


class FloatingText(Effect):
    def __init__(self, pos, text, color=settings.COLOR_SCORE, font="tiny"):
        super().__init__(42)
        self.x, self.y = float(pos[0]), float(pos[1])
        self.text = text
        self.color = color
        self.font = font

    def update(self):
        super().update()
        self.y -= 0.7

    def draw(self, surface, fonts):
        surf = fonts[self.font].render(self.text, True, self.color)
        surface.blit(surf, surf.get_rect(center=(round(self.x), round(self.y))))
