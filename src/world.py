import math
import random

import pygame

from src import settings
from src.entities.effects import Explosion, FloatingText, Spark
from src.entities.enemies import Enemy, choose_enemy_kind, random_edge_point
from src.entities.projectiles import Bullet, EnemyBullet
from src.entities.towers import TOWER_CLASSES


class World:
    def __init__(self, progression, assets, audio):
        self.progression = progression
        self.assets = assets
        self.audio = audio
        self.core_rect = pygame.Rect(0, 0, 60, 60)
        self.core_rect.center = (settings.CENTER_X, settings.CENTER_Y)

        self.structures = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.laser_towers = pygame.sprite.Group()
        self.circles = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.effects = []
        self.rebuild_queue = []
        self.laser_links = []
        self.reset()

    @property
    def stats(self):
        return self.progression

    def reset(self):
        for group in (self.structures, self.towers, self.laser_towers, self.circles,
                      self.enemies, self.bullets, self.enemy_bullets):
            group.empty()
        self.effects.clear()
        self.rebuild_queue.clear()
        self.laser_links.clear()

        start_gears = settings.INITIAL_GEARS + self.stats.meta_start_gears
        self.progression.gears = max(self.progression.gears, start_gears)

        self.max_core_health = self.stats.max_core_health
        self.core_health = self.max_core_health
        self.core_flash = 0
        self.build_cooldowns = {kind: 0 for kind in settings.TOWER_TYPES}
        self.spawn_timer = 0
        self.printer_timer = 0
        self.frame_tick = 0

        self.stage = 1
        self.stage_kills = 0
        self.boss_spawned = False
        self.score = 0
        self.kills = 0
        self.started = False
        self.game_over = False

    def on_stats_changed(self):
        new_max = self.stats.max_core_health
        if not self.game_over:
            delta = new_max - self.max_core_health
            self.core_health = min(new_max, max(1, self.core_health + delta))
        self.max_core_health = new_max

    def difficulty_scales(self):
        pressure = len(self.structures) * 1.5 + self.progression.gears * 0.9 + (self.stage - 1) * 2.5
        small_tier = max(0, int(pressure // settings.SMALL_SCALE_STEP))
        interval = max(settings.MIN_SPAWN_INTERVAL, round(settings.BASE_SPAWN_INTERVAL - small_tier * 5))
        big_tier = max(0, (small_tier + self.progression.total_upgrades()) // settings.BIG_SCALE_STEP
                       + (self.stage - 1))
        return interval, small_tier, big_tier

    def prestige_gain(self):
        _interval, small_tier, big_tier = self.difficulty_scales()
        total = self.progression.total_upgrades() + (self.stage - 1) * 4 + big_tier * 2 + small_tier
        if total < 4 and self.progression.exp < 35:
            return 0
        return max(1, total // 4)

    def try_build(self, kind, pos):
        spec = settings.TOWER_TYPES[kind]
        if not self.stats.unlocked_towers.get(kind, False):
            return False
        if self.build_cooldowns[kind] > 0 or self.progression.gears < spec["gear_cost"]:
            return False
        self.progression.gears -= spec["gear_cost"]
        self.build_cooldowns[kind] = spec["build_cooldown"]
        self._create_tower(kind, pos)
        self.audio.play("build")
        return True

    def _create_tower(self, kind, pos):
        tower = TOWER_CLASSES[kind](pos, self.assets.tower_image(kind))
        self.structures.add(tower)
        if tower.damageable:
            self.towers.add(tower)
        if kind == "laser_tower":
            self.laser_towers.add(tower)
        if kind == "laser_circle":
            self.circles.add(tower)
        return tower

    def damage_tower(self, tower, amount):
        if not tower.alive():
            return
        tower.health -= amount
        if tower.health <= 0:
            tower.kill()
            if self.stats.meta_auto_rebuild:
                self.rebuild_queue.append({"kind": tower.kind, "pos": tower.rect.center,
                                           "timer": settings.REBUILD_DELAY})

    def find_nearest_building(self, pos, max_range):
        best_pos = None
        best_dist = max_range
        for tower in self.towers:
            d = math.dist(pos, tower.rect.center)
            if d < best_dist:
                best_dist = d
                best_pos = tower.rect.center
        return best_pos

    def add_effect(self, effect):
        self.effects.append(effect)

    def add_text(self, pos, text, color=settings.COLOR_SCORE, font="tiny"):
        self.effects.append(FloatingText(pos, text, color, font))

    def spawn_bullet(self, pos, angle):
        self.bullets.add(Bullet(self.assets.images["bullet"], pos, angle, self.stats.shooter_damage))

    def spawn_enemy_bullet(self, pos, target_pos):
        if math.dist(pos, target_pos) == 0:
            return
        self.enemy_bullets.add(EnemyBullet(self.assets.images["enemy_bullet"], pos, target_pos,
                                           settings.ENEMY_BULLET_DAMAGE))

    def spawn_enemy(self, kind, pos, big_tier):
        enemy = Enemy(kind, pos, big_tier, self.stage, self.assets.enemy_frames[kind])
        self.enemies.add(enemy)
        return enemy

    def hit_core(self, amount):
        self.core_health -= amount
        self.core_flash = 10
        self.audio.play("core_hit")

    def damage_enemy(self, enemy, amount, source_pos=None):
        if not enemy.alive():
            return
        amount = enemy.absorb_damage(amount, source_pos, self.core_rect.center)
        if amount <= 0:
            enemy.hurt = 2
            return
        if enemy.take_damage(amount):
            self._on_enemy_killed(enemy)

    def _drop_gears(self, pos, guaranteed=0):
        dropped = guaranteed + (1 if random.random() < self.stats.gear_drop_chance else 0)
        if dropped <= 0:
            return
        self.progression.gears += dropped
        self.add_text(pos, f"+{dropped} gear" + ("s" if dropped > 1 else ""), settings.COLOR_GEARS)
        self.add_effect(Spark(pos, life=8, jitter=0))
        self.audio.play("gear")

    def _on_enemy_killed(self, enemy):
        pos = enemy.rect.center
        kind = enemy.kind
        gained_exp = max(1, round(enemy.exp_reward * self.stats.exp_mult))
        self.progression.exp += gained_exp
        self.score += enemy.exp_reward * settings.SCORE_PER_EXP_POINT
        self.kills += 1
        enemy.kill()
        self.audio.play("enemy_die")

        if kind == "boss":
            self.score += settings.SCORE_BOSS_STAGE_BONUS * self.stage
            self._drop_gears(pos, guaranteed=3 + self.stage // 2)
            self.add_text((pos[0], pos[1] - 14), f"+{gained_exp} EXP", settings.COLOR_EXP)
            self.stage += 1
            self.stage_kills = 0
            self.boss_spawned = False
            self.add_text((settings.CENTER_X, settings.CENTER_Y - 58), f"STAGE {self.stage}!",
                          settings.COLOR_GOOD, font="normal")
            self.audio.play("stage_clear")
        elif kind != "shard":
            self._drop_gears(pos)
            self.stage_kills += 1
            if self.stage_kills >= settings.KILLS_PER_STAGE and not self.boss_spawned:
                self.boss_spawned = True
                self.spawn_enemy("boss", random_edge_point(), enemy.big_tier + 1)
                self.add_text((settings.CENTER_X, settings.CENTER_Y - 58), "BOSS INCOMING!",
                              settings.COLOR_HP, font="normal")
                self.audio.play("boss")

        if kind == "splitter":
            for idx in range(3):
                ang = (2 * math.pi / 3) * idx + random.uniform(-0.3, 0.3)
                shard_pos = (pos[0] + math.cos(ang) * 14, pos[1] + math.sin(ang) * 14)
                self.spawn_enemy("shard", shard_pos, enemy.big_tier)
        elif kind == "sapper" and not enemy.detonated:
            enemy.detonated = True
            self.detonate_sapper(pos)

    def detonate_sapper(self, pos):
        radius = settings.SAPPER_BLAST_RADIUS
        self.add_effect(Explosion(pos, radius))
        for _ in range(8):
            self.add_effect(Spark((pos[0] + random.randint(-18, 18), pos[1] + random.randint(-18, 18))))
        for tower in self.towers.sprites():
            if math.dist(pos, tower.rect.center) <= radius:
                self.damage_tower(tower, settings.SAPPER_BUILDING_DAMAGE)
        if math.dist(pos, self.core_rect.center) <= radius + 25:
            self.hit_core(settings.SAPPER_CORE_DAMAGE)
        self.audio.play("explosion")

    def update(self):
        if self.game_over:
            return
        self.started = True
        self.frame_tick += 1
        if self.core_flash > 0:
            self.core_flash -= 1

        for kind in self.build_cooldowns:
            if self.build_cooldowns[kind] > 0:
                self.build_cooldowns[kind] -= 1

        self._update_rebuilds()
        self._update_printer()
        self._update_spawning()

        for structure in self.structures.sprites():
            if structure.alive():
                structure.act(self)
        self._update_laser_links()

        self._update_bullets()
        self._update_enemy_bullets()
        self._update_enemies()
        self._separate_enemies()
        for enemy in self.enemies:
            enemy.update_velocity()

        for effect in self.effects:
            effect.update()
        self.effects = [e for e in self.effects if e.alive]

        if self.core_health <= 0:
            self.core_health = 0
            self.game_over = True
            self.audio.play("game_over")

    def _update_rebuilds(self):
        for item in self.rebuild_queue[:]:
            item["timer"] -= 1
            if item["timer"] <= 0:
                self._create_tower(item["kind"], item["pos"])
                self.add_text((item["pos"][0], item["pos"][1] - 10), "REBUILT", settings.COLOR_REBUILD)
                self.rebuild_queue.remove(item)

    def _update_printer(self):
        if not self.stats.printer_enabled:
            return
        self.printer_timer += 1
        if self.printer_timer >= self.stats.printer_interval:
            self.printer_timer = 0
            amount = self.stats.printer_amount
            self.progression.gears += amount
            self.add_text((self.core_rect.centerx, self.core_rect.top - 42), f"+{amount} printed",
                          settings.COLOR_GEARS)

    def _update_spawning(self):
        interval, _small_tier, big_tier = self.difficulty_scales()
        self.spawn_timer += 1
        if self.spawn_timer >= interval:
            self.spawn_timer = 0
            if len(self.enemies) < settings.MAX_ACTIVE_ENEMIES:
                self.spawn_enemy(choose_enemy_kind(big_tier), random_edge_point(), big_tier)

    def _update_laser_links(self):
        towers = self.laser_towers.sprites()
        centers = [t.rect.center for t in towers]
        link_counts = [0] * len(towers)
        max_range = self.stats.laser_range
        max_links = self.stats.laser_max_links

        pairs = []
        for i in range(len(towers)):
            for j in range(i + 1, len(towers)):
                d = math.dist(centers[i], centers[j])
                if d <= max_range:
                    pairs.append((d, i, j))
        pairs.sort()

        self.laser_links = []
        for _d, i, j in pairs:
            if link_counts[i] >= max_links or link_counts[j] >= max_links:
                continue
            link_counts[i] += 1
            link_counts[j] += 1
            self.laser_links.append((centers[i], centers[j]))

        damage = self.stats.laser_damage
        for start, end in self.laser_links:
            mid = ((start[0] + end[0]) * 0.5, (start[1] + end[1]) * 0.5)
            for enemy in self.enemies.sprites():
                if not enemy.alive():
                    continue
                clipped = enemy.rect.clipline(start, end)
                if clipped:
                    self.add_effect(Spark(clipped[0]))
                    self.damage_enemy(enemy, damage, source_pos=mid)

    def _update_bullets(self):
        for bullet in self.bullets.sprites():
            bullet.update()
            if not bullet.alive():
                continue
            enemy = pygame.sprite.spritecollideany(bullet, self.enemies)
            if enemy is not None:
                self.add_effect(Spark((bullet.x, bullet.y)))
                self.damage_enemy(enemy, bullet.damage, source_pos=bullet.prev_pos)
                bullet.kill()

    def _update_enemy_bullets(self):
        for bullet in self.enemy_bullets.sprites():
            bullet.update()
            if not bullet.alive():
                continue
            tower = pygame.sprite.spritecollideany(bullet, self.towers)
            if tower is not None:
                self.add_effect(Spark((bullet.x, bullet.y)))
                self.damage_tower(tower, bullet.damage)
                bullet.kill()

    def _update_enemies(self):
        for enemy in self.enemies.sprites():
            if not enemy.alive():
                continue
            enemy.tick_status()
            dx, dy, angle_to_core = enemy.steer(self)
            enemy.move_by(dx, dy)

            if enemy.rect.colliderect(self.core_rect):
                if enemy.kind == "sapper":
                    enemy.detonated = True
                    self.detonate_sapper(enemy.rect.center)
                elif enemy.core_damage > 0:
                    self.hit_core(enemy.core_damage)
                enemy.kill()
                continue

            tower = pygame.sprite.spritecollideany(enemy, self.towers)
            if tower is None:
                continue
            if enemy.kind == "sapper":
                enemy.detonated = True
                self.detonate_sapper(enemy.rect.center)
                enemy.kill()
                continue
            push = enemy.effective_speed * 2
            enemy.move_by(-math.cos(angle_to_core) * push, -math.sin(angle_to_core) * push)
            self.damage_tower(tower, 3 if enemy.kind == "boss" else 1)

    def _separate_enemies(self):
        enemies = self.enemies.sprites()
        cell = settings.SPATIAL_CELL
        grid = {}
        for idx, enemy in enumerate(enemies):
            key = (enemy.rect.centerx // cell, enemy.rect.centery // cell)
            grid.setdefault(key, []).append(idx)

        spacing = settings.ENEMY_MIN_SPACING
        checked = set()
        for (cx, cy), indices in grid.items():
            neighbours = []
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    neighbours.extend(grid.get((cx + ox, cy + oy), ()))
            for i in indices:
                a = enemies[i]
                for j in neighbours:
                    if i == j:
                        continue
                    pair = (i, j) if i < j else (j, i)
                    if pair in checked:
                        continue
                    checked.add(pair)
                    b = enemies[j]
                    dx = b.x - a.x
                    dy = b.y - a.y
                    dist_sq = dx * dx + dy * dy
                    if 0 < dist_sq < spacing * spacing:
                        dist = math.sqrt(dist_sq)
                        overlap = (spacing - dist) * 0.5
                        nx, ny = dx / dist, dy / dist
                        a.move_by(-nx * overlap, -ny * overlap)
                        b.move_by(nx * overlap, ny * overlap)
                    elif dist_sq == 0:
                        a.move_by(-0.5, 0)
                        b.move_by(0.5, 0)

    def draw(self, surface, mouse_pos):
        fonts = self.assets.fonts
        self.assets.draw_background(surface)

        for structure in self.structures:
            structure.draw_range(surface, mouse_pos, self.stats)
        for effect in self.effects:
            if effect.layer == "under":
                effect.draw(surface, fonts)
        for item in self.rebuild_queue:
            pygame.draw.circle(surface, settings.COLOR_REBUILD, item["pos"], 8, 1)

        for enemy in self.enemies:
            enemy.refresh_image()
        self.enemies.draw(surface)
        for enemy in self.enemies:
            enemy.draw_extras(surface, self.core_rect.center)

        for circle in self.circles:
            circle.draw_beams(surface)
        self.structures.draw(surface)
        for structure in self.structures:
            structure.draw_extra(surface)

        self.bullets.draw(surface)
        self.enemy_bullets.draw(surface)

        for start, end in self.laser_links:
            pygame.draw.line(surface, settings.COLOR_LASER, start, end, random.randint(2, 4))
            pygame.draw.line(surface, settings.COLOR_LASER_GLOW, start, end, 1)

        for effect in self.effects:
            if effect.layer != "under":
                effect.draw(surface, fonts)

        self._draw_core(surface)

    def _draw_core(self, surface):
        surface.blit(self.assets.images["core"], self.core_rect)
        if self.core_flash > 0:
            pygame.draw.rect(surface, settings.COLOR_HP, self.core_rect.inflate(10, 10), 3)
        hp_surf = self.assets.fonts["normal"].render(str(max(0, round(self.core_health))), True,
                                                     settings.COLOR_HP)
        surface.blit(hp_surf, hp_surf.get_rect(center=(self.core_rect.centerx, self.core_rect.top - 18)))
