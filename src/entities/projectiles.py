import math

import pygame

from src import settings


def aim_with_lead(start, target, speed):
    sx, sy = start
    ex, ey = target.rect.center
    evx, evy = target.vx, target.vy
    rel_x, rel_y = ex - sx, ey - sy
    fallback_t = math.hypot(rel_x, rel_y) / speed

    a = evx * evx + evy * evy - speed * speed
    b = 2.0 * (rel_x * evx + rel_y * evy)
    c = rel_x * rel_x + rel_y * rel_y

    if abs(a) < 1e-6:
        t = -c / b if abs(b) > 1e-6 and -c / b > 0 else fallback_t
    else:
        disc = b * b - 4.0 * a * c
        if disc < 0:
            t = fallback_t
        else:
            sqrt_disc = math.sqrt(disc)
            roots = [r for r in ((-b - sqrt_disc) / (2.0 * a), (-b + sqrt_disc) / (2.0 * a)) if r > 0]
            t = min(roots) if roots else fallback_t

    t = min(t, 35.0)
    return math.atan2(ey + evy * t - sy, ex + evx * t - sx)


class Projectile(pygame.sprite.Sprite):
    def __init__(self, image, pos, angle, speed, damage, life):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(center=(round(pos[0]), round(pos[1])))
        self.x, self.y = float(pos[0]), float(pos[1])
        self.prev_pos = (self.x, self.y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.life = life

    def update(self):
        self.prev_pos = (self.x, self.y)
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.rect.center = (round(self.x), round(self.y))
        if self.life <= 0:
            self.kill()


class Bullet(Projectile):
    def __init__(self, image, pos, angle, damage):
        super().__init__(image, pos, angle, settings.BULLET_SPEED, damage, settings.BULLET_LIFE)


class EnemyBullet(Projectile):
    def __init__(self, image, pos, target_pos, damage):
        angle = math.atan2(target_pos[1] - pos[1], target_pos[0] - pos[0])
        super().__init__(image, pos, angle, settings.ENEMY_BULLET_SPEED, damage,
                         settings.ENEMY_BULLET_LIFE)
