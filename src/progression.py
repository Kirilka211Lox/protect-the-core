from src import settings
from src.settings import META_NODES, TREE_NODE_MAP, TREE_NODES


class Progression:
    def __init__(self):
        self.cores = 0
        self.meta_levels = {node.key: 0 for node in META_NODES}
        self.upgrade_levels = {node.key: 0 for node in TREE_NODES}
        self.exp = settings.INITIAL_EXP
        self.gears = settings.INITIAL_GEARS
        self.recompute()

    def reset_for_prestige(self, gained_cores):
        self.cores += gained_cores
        for key in self.upgrade_levels:
            self.upgrade_levels[key] = 0
        self.recompute()
        self.exp = settings.INITIAL_EXP
        self.gears = settings.INITIAL_GEARS + self.meta_start_gears

    def reset_all(self):
        self.cores = 0
        for key in self.meta_levels:
            self.meta_levels[key] = 0
        for key in self.upgrade_levels:
            self.upgrade_levels[key] = 0
        self.exp = settings.INITIAL_EXP
        self.gears = settings.INITIAL_GEARS
        self.recompute()

    def recompute(self):
        lv = self.upgrade_levels

        self.meta_exp_bonus = self.meta_levels["meta_exp"] * 0.25
        self.meta_start_gears = self.meta_levels["meta_gears"] * 3
        self.meta_auto_rebuild = self.meta_levels["meta_rebuild"] >= 1

        self.max_core_health = settings.INITIAL_CORE_HEALTH + lv["core_health"] * 25

        ld = lv["laser_damage"]
        self.laser_damage = round(settings.BASE_LASER_DAMAGE * (1.0 + ld * 0.35) * (1.25 ** (ld // 3)), 2)
        self.laser_max_links = 1 + ld // 3
        self.laser_range = round(settings.BASE_LASER_RANGE * (1.0 + lv["laser_range"] * 0.18))

        sd = lv["shooter_damage"]
        self.shooter_damage = round(settings.BASE_SHOOTER_DAMAGE * (1.0 + sd * 0.25))
        self.shooter_burst = 1 + sd // 3
        self.shooter_range = settings.BASE_SHOOTER_RANGE
        self.shooter_cooldown = max(settings.MIN_SHOOTER_COOLDOWN,
                                    settings.BASE_SHOOTER_COOLDOWN - lv["shooter_speed"] * 5)

        cd = lv["circle_damage"]
        self.circle_damage = round(settings.BASE_CIRCLE_DAMAGE * (1.0 + cd * 0.35), 2)
        self.circle_max_enemies = settings.BASE_CIRCLE_MAX_ENEMIES + cd // 3
        self.circle_radius = round(settings.BASE_CIRCLE_RADIUS * (1.0 + lv["circle_range"] * 0.16))

        self.railgun_damage = round(settings.BASE_RAILGUN_DAMAGE * (1.0 + lv["railgun_damage"] * 0.28))
        self.railgun_pierce = settings.BASE_RAILGUN_PIERCE + lv["railgun_pierce"]
        self.railgun_range = settings.RAILGUN_RANGE

        self.stunner_slow = min(settings.MAX_STUNNER_SLOW,
                                settings.BASE_STUNNER_SLOW + lv["stunner_slow"] * 0.07)
        self.stunner_radius = round(settings.BASE_STUNNER_RADIUS * (1.0 + lv["stunner_radius"] * 0.15))

        self.nanite_heal = settings.BASE_NANITE_HEAL + lv["nanite_heal"] * 6
        self.nanite_radius = settings.NANITE_RADIUS

        self.exp_mult = (settings.BASE_EXP_MULT + lv["exp_boost"] * 0.20) * (1.0 + self.meta_exp_bonus)
        self.gear_drop_chance = min(settings.MAX_GEAR_DROP_CHANCE,
                                    settings.BASE_GEAR_DROP_CHANCE + lv["gear_chance"] * 0.08)

        gp = lv["gear_printer"]
        self.printer_enabled = gp >= 1
        self.printer_interval = max(settings.MIN_PRINTER_INTERVAL,
                                    round(settings.BASE_PRINTER_INTERVAL / (1.0 + max(0, gp - 1) * 0.35)))
        self.printer_amount = 1 + gp // 3

        self.unlocked_towers = {"laser_tower": True}
        for node in TREE_NODES:
            if node.unlocks_tower:
                self.unlocked_towers[node.unlocks_tower] = lv[node.key] >= 1

    def total_upgrades(self):
        return sum(self.upgrade_levels.values())

    def is_node_unlocked(self, key):
        node = TREE_NODE_MAP[key]
        return all(self.upgrade_levels[req] >= lvl for req, lvl in node.requires.items())

    def is_node_maxed(self, key):
        return self.upgrade_levels[key] >= TREE_NODE_MAP[key].max_level

    def node_cost(self, key):
        node = TREE_NODE_MAP[key]
        return round(node.base_cost * (settings.UPGRADE_COST_GROWTH ** self.upgrade_levels[key]))

    def can_buy_node(self, key):
        return (self.is_node_unlocked(key) and not self.is_node_maxed(key)
                and self.exp >= self.node_cost(key))

    def buy_node(self, key):
        if not self.can_buy_node(key):
            return False
        self.exp -= self.node_cost(key)
        self.upgrade_levels[key] += 1
        self.recompute()
        return True

    def can_buy_meta(self, node):
        return self.meta_levels[node.key] < node.max_level and self.cores >= node.cost

    def buy_meta(self, node):
        if not self.can_buy_meta(node):
            return False
        self.cores -= node.cost
        self.meta_levels[node.key] += 1
        self.recompute()
        return True

    def node_stat_text(self, key):
        lvl = self.upgrade_levels[key]
        max_lvl = TREE_NODE_MAP[key].max_level
        if max_lvl == 1:
            return "UNLOCKED" if lvl >= 1 else "LOCKED"
        prefix = f"{lvl}/{max_lvl}"
        details = {
            "laser_damage": f"{self.laser_damage}d / {self.laser_max_links}L",
            "laser_range": f"{self.laser_range}px",
            "core_health": f"{self.max_core_health} HP",
            "exp_boost": f"{self.exp_mult:.2f}x",
            "gear_chance": f"{round(self.gear_drop_chance * 100)}%",
            "gear_printer": (f"{self.printer_interval / settings.FPS:.1f}s"
                             if self.printer_enabled else "OFF"),
            "shooter_damage": f"{self.shooter_damage}d x{self.shooter_burst}",
            "shooter_speed": f"{settings.BASE_SHOOTER_COOLDOWN / self.shooter_cooldown:.2f}x",
            "circle_damage": f"{self.circle_damage}d / {self.circle_max_enemies}t",
            "circle_range": f"{self.circle_radius}px",
            "railgun_damage": f"{self.railgun_damage} dmg",
            "railgun_pierce": f"{self.railgun_pierce} hits",
            "stunner_slow": f"-{round(self.stunner_slow * 100)}% spd",
            "stunner_radius": f"{self.stunner_radius}px",
            "nanite_heal": f"+{self.nanite_heal} HP",
        }
        detail = details.get(key)
        return f"{prefix} ({detail})" if detail else prefix
