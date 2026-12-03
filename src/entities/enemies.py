import math
import random

import pygame

from src import settings


class Enemy(pygame.sprite.Sprite):
    def __init__(self, kind, center, big_tier, stage, frames):
        super().__init__()
        spec = settings.ENEMY_TYPES[kind]
        hp_scale = 1.0 + big_tier * settings.ENEMY_HP_PER_BIG_TIER
        base_health = spec["health"]
        exp_reward = spec["exp"]
        if kind == "boss":
            base_health += stage * settings.BOSS_HEALTH_PER_STAGE
            exp_reward += stage * settings.BOSS_EXP_PER_STAGE

        self.kind = kind
        self.big_tier = big_tier
        self.frames = frames
        self.image = frames["normal"]
        size = spec["size"]
        self.x = float(center[0] - size // 2)
        self.y = float(center[1] - size // 2)
        self.rect = pygame.Rect(round(self.x), round(self.y), size, size)

        self.max_health = float(round(base_health * hp_scale))
        self.health = self.max_health
        self.max_shield = float(round(spec["shield"] * hp_scale))
        self.shield = self.max_shield
        self.speed = spec["speed"]
        self.core_damage = spec["core_damage"]
        self.exp_reward = exp_reward

        self.vx = 0.0
        self.vy = 0.0
        self.prev_center = self.rect.center
        self.shoot_cd = random.randint(30, 65)
        self.strafe_dir = random.choice((-1.0, 1.0))
        self.slow_timer = 0
        self.slow_factor = 0.0
        self.hurt = 0
        self.detonated = False

    def sync_rect(self):
        self.rect.topleft = (round(self.x), round(self.y))

    def move_by(self, dx, dy):
        self.x += dx
        self.y += dy
        self.sync_rect()

    @property
    def effective_speed(self):
        return self.speed * (1.0 - self.slow_factor)

    def apply_slow(self, factor, frames):
        self.slow_timer = frames
        self.slow_factor = max(self.slow_factor, factor)

    def tick_status(self):
        self.prev_center = self.rect.center
        if self.hurt > 0:
            self.hurt -= 1
        if self.slow_timer > 0:
            self.slow_timer -= 1
            if self.slow_timer == 0:
                self.slow_factor = 0.0

    def refresh_image(self):
        if self.hurt > 0:
            self.image = self.frames["hurt"]
        elif self.slow_timer > 0:
            self.image = self.frames["slow"]
        else:
            self.image = self.frames["normal"]

    def update_velocity(self):
        cx, cy = self.rect.center
        self.vx = cx - self.prev_center[0]
        self.vy = cy - self.prev_center[1]

    def absorb_damage(self, amount, source_pos, core_center):
        if self.shield <= 0 or source_pos is None:
            return amount
        ecx, ecy = self.rect.center
        fx, fy = core_center[0] - ecx, core_center[1] - ecy
        sx, sy = source_pos[0] - ecx, source_pos[1] - ecy
        f_len = math.hypot(fx, fy)
        s_len = math.hypot(sx, sy)
        if f_len == 0 or s_len == 0:
            return amount
        facing = (fx * sx + fy * sy) / (f_len * s_len)
        if facing <= settings.SHIELD_FRONT_DOT:
            return amount
        absorbed = amount * settings.SHIELD_ABSORB
        if absorbed <= self.shield:
            self.shield -= absorbed
            return 0.0
        leftover = absorbed - self.shield
        self.shield = 0.0
        return leftover

    def take_damage(self, amount):
        self.health -= amount
        self.hurt = 2
        return self.health <= 0

    def steer(self, world):
        ecx, ecy = self.rect.center
        core_x, core_y = world.core_rect.center
        to_core_x, to_core_y = core_x - ecx, core_y - ecy
        dist_core = math.hypot(to_core_x, to_core_y) or 1.0
        angle_to_core = math.atan2(to_core_y, to_core_x)
        speed = self.effective_speed

        if self.kind == "shooter":
            target = world.find_nearest_building((ecx, ecy), settings.SHOOTER_ENEMY_RANGE)
            if self.shoot_cd > 0:
                self.shoot_cd -= 1
            elif target is not None:
                world.spawn_enemy_bullet((ecx, ecy), target)
                self.shoot_cd = 75 if self.slow_timer == 0 else 115

            orbit = settings.SHOOTER_ENEMY_ORBIT
            if dist_core < orbit - 15:
                move_angle = angle_to_core + math.pi
            elif dist_core > orbit + 25:
                move_angle = angle_to_core
            else:
                move_angle = angle_to_core + self.strafe_dir * (math.pi / 2)
        elif self.kind == "sapper":
            target = world.find_nearest_building((ecx, ecy), 2000.0) or world.core_rect.center
            move_angle = math.atan2(target[1] - ecy, target[0] - ecx)
        else:
            move_angle = angle_to_core

        return math.cos(move_angle) * speed, math.sin(move_angle) * speed, angle_to_core

    def draw_extras(self, surface, core_center):
        if self.kind == "boss":
            width = self.rect.width
            hp_pct = max(0.0, self.health / max(1.0, self.max_health))
            bar = pygame.Rect(self.rect.x, self.rect.top - 8, width, 4)
            pygame.draw.rect(surface, settings.COLOR_PANEL, bar)
            pygame.draw.rect(surface, settings.COLOR_HP, (bar.x, bar.y, round(width * hp_pct), 4))
            pygame.draw.rect(surface, settings.COLOR_INK, bar.inflate(2, 2), 1)
        elif self.kind == "shield" and self.shield > 0:
            ecx, ecy = self.rect.center
            ang = math.atan2(core_center[1] - ecy, core_center[0] - ecx)
            arc_rect = self.rect.inflate(8, 8)
            pygame.draw.arc(surface, settings.COLOR_SHIELD_ARC, arc_rect, -ang - 0.95, -ang + 0.95, 2)


def choose_enemy_kind(big_tier):
    pool = [(kind, weight) for min_tier, kind, weight in settings.ENEMY_SPAWN_POOL
            if big_tier >= min_tier]
    kinds, weights = zip(*pool, strict=True)
    return random.choices(kinds, weights=weights, k=1)[0]


def random_edge_point():
    w, h = settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT
    side = random.choice(("top", "bottom", "left", "right"))
    if side == "top":
        return random.randint(0, w), -18
    if side == "bottom":
        return random.randint(0, w), h + 18
    if side == "left":
        return -18, random.randint(0, h)
    return w + 18, random.randint(0, h)
