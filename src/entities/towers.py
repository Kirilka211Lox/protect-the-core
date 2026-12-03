import math

import pygame

from src import settings
from src.entities.effects import PulseRing, RailBeam, Spark
from src.entities.projectiles import aim_with_lead


class Tower(pygame.sprite.Sprite):
    kind = ""
    damageable = True
    start_cooldown = 0
    range_color = None

    def __init__(self, pos, image):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(center=(round(pos[0]), round(pos[1])))
        self.max_health = settings.TOWER_TYPES[self.kind]["health"]
        self.health = self.max_health
        self.cooldown = self.start_cooldown

    def act(self, world):
        pass

    def range_radius(self, stats):
        return 0

    def draw_range(self, surface, mouse_pos, stats):
        radius = self.range_radius(stats)
        if radius and self.range_color and math.dist(mouse_pos, self.rect.center) <= radius:
            pygame.draw.circle(surface, self.range_color, self.rect.center, radius, 1)

    def draw_extra(self, surface):
        pass


class LaserTower(Tower):
    kind = "laser_tower"


class ShooterTower(Tower):
    kind = "shooter_tower"

    def __init__(self, pos, image):
        super().__init__(pos, image)
        self.aim_angle = -math.pi / 2

    def act(self, world):
        stats = world.stats
        t_pos = self.rect.center
        nearest = None
        best_dist = stats.shooter_range
        for enemy in world.enemies:
            d = math.dist(t_pos, enemy.rect.center)
            if d <= best_dist:
                best_dist = d
                nearest = enemy

        target_point = nearest.rect.center if nearest else world.core_rect.center
        self.aim_angle = math.atan2(target_point[1] - t_pos[1], target_point[0] - t_pos[0])

        if self.cooldown > 0:
            self.cooldown -= 1
            return
        if nearest is None:
            return
        base_angle = aim_with_lead(t_pos, nearest, settings.BULLET_SPEED)
        burst = stats.shooter_burst
        for idx in range(burst):
            offset = (idx - (burst - 1) / 2.0) * 0.12
            world.spawn_bullet(t_pos, base_angle + offset)
        world.audio.play("shoot")
        self.cooldown = stats.shooter_cooldown

    def draw_extra(self, surface):
        cx, cy = self.rect.center
        end = (round(cx + math.cos(self.aim_angle) * 9), round(cy + math.sin(self.aim_angle) * 9))
        pygame.draw.line(surface, settings.COLOR_SHOOTER_BARREL, (cx, cy), end, 3)


class StunnerTower(Tower):
    kind = "stunner_tower"
    start_cooldown = 20
    range_color = settings.COLOR_STUNNER_RING

    def range_radius(self, stats):
        return stats.stunner_radius

    def act(self, world):
        if self.cooldown > 0:
            self.cooldown -= 1
            return
        stats = world.stats
        t_pos = self.rect.center
        hit_any = False
        for enemy in world.enemies:
            if math.dist(t_pos, enemy.rect.center) <= stats.stunner_radius:
                enemy.apply_slow(stats.stunner_slow, settings.STUNNER_SLOW_FRAMES)
                hit_any = True
        if hit_any:
            world.add_effect(PulseRing(t_pos, stats.stunner_radius, settings.COLOR_STUNNER_RING))
            self.cooldown = settings.STUNNER_COOLDOWN


class NaniteTower(Tower):
    kind = "nanite_tower"
    start_cooldown = 25
    range_color = settings.COLOR_NANITE_PULSE

    def range_radius(self, stats):
        return stats.nanite_radius

    def act(self, world):
        if self.cooldown > 0:
            self.cooldown -= 1
            return
        stats = world.stats
        t_pos = self.rect.center
        damaged = [b for b in world.towers
                   if b is not self and b.health < b.max_health
                   and math.dist(t_pos, b.rect.center) <= stats.nanite_radius]
        if not damaged:
            return
        damaged.sort(key=lambda b: b.health / b.max_health)
        for building in damaged[:settings.NANITE_TARGETS]:
            building.health = min(building.max_health, building.health + stats.nanite_heal)
            world.add_effect(Spark(building.rect.center))
        world.add_effect(PulseRing(t_pos, stats.nanite_radius, settings.COLOR_NANITE_PULSE))
        self.cooldown = settings.NANITE_COOLDOWN


class RailgunTower(Tower):
    kind = "railgun_tower"
    start_cooldown = 30
    range_color = settings.COLOR_RAILGUN_BEAM
    PRIORITY_KINDS = ("boss", "shooter", "strong", "shield")

    def __init__(self, pos, image):
        super().__init__(pos, image)
        self.aim_angle = -math.pi / 2

    def range_radius(self, stats):
        return stats.railgun_range

    def act(self, world):
        stats = world.stats
        t_pos = self.rect.center
        best_target = None
        best_score = -1.0
        for enemy in world.enemies:
            if math.dist(t_pos, enemy.rect.center) <= stats.railgun_range:
                priority = enemy.health + (65.0 if enemy.kind in self.PRIORITY_KINDS else 0.0)
                if priority > best_score:
                    best_score = priority
                    best_target = enemy

        if best_target is not None:
            tx, ty = best_target.rect.center
            self.aim_angle = math.atan2(ty - t_pos[1], tx - t_pos[0])

        if self.cooldown > 0:
            self.cooldown -= 1
            return
        if best_target is None:
            return

        end_pos = (t_pos[0] + math.cos(self.aim_angle) * stats.railgun_range,
                   t_pos[1] + math.sin(self.aim_angle) * stats.railgun_range)
        pierced = sorted((e for e in world.enemies if e.rect.clipline(t_pos, end_pos)),
                         key=lambda e: math.dist(t_pos, e.rect.center))[:stats.railgun_pierce]

        last_hit = end_pos
        for enemy in pierced:
            if enemy.alive():
                last_hit = enemy.rect.center
                world.add_effect(Spark(last_hit))
                world.damage_enemy(enemy, stats.railgun_damage, source_pos=t_pos)

        beam_end = last_hit if len(pierced) >= stats.railgun_pierce else end_pos
        world.add_effect(RailBeam(t_pos, beam_end))
        world.audio.play("rail")
        self.cooldown = settings.RAILGUN_COOLDOWN

    def draw_extra(self, surface):
        cx, cy = self.rect.center
        end = (round(cx + math.cos(self.aim_angle) * 12), round(cy + math.sin(self.aim_angle) * 12))
        pygame.draw.line(surface, settings.COLOR_RAILGUN_BEAM, (cx, cy), end, 3)


class LaserCircle(Tower):
    kind = "laser_circle"
    damageable = False

    def __init__(self, pos, image):
        super().__init__(pos, image)
        self.targets = []

    def range_radius(self, stats):
        return stats.circle_radius

    def draw_range(self, surface, mouse_pos, stats):
        radius = stats.circle_radius
        if math.dist(mouse_pos, self.rect.center) <= radius:
            pygame.draw.circle(surface, settings.COLOR_CIRCLE_RANGE, self.rect.center, radius, 2)

    def act(self, world):
        stats = world.stats
        c_pos = self.rect.center
        in_range = [e for e in world.enemies if math.dist(c_pos, e.rect.center) <= stats.circle_radius]
        in_range.sort(key=lambda e: math.dist(c_pos, e.rect.center))
        self.targets = in_range[:stats.circle_max_enemies]
        if world.frame_tick % 2 != 0:
            return
        for enemy in self.targets:
            if enemy.alive():
                world.add_effect(Spark(enemy.rect.center))
                world.damage_enemy(enemy, stats.circle_damage, source_pos=c_pos)

    def draw_beams(self, surface):
        for enemy in self.targets:
            if enemy.alive():
                pygame.draw.line(surface, settings.COLOR_LASER, self.rect.center, enemy.rect.center, 2)


TOWER_CLASSES = {
    cls.kind: cls
    for cls in (LaserTower, ShooterTower, LaserCircle, StunnerTower, NaniteTower, RailgunTower)
}
