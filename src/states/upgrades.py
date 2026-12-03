import pygame

from src import settings
from src.hud import draw_resources
from src.settings import META_NODES, TREE_NODE_MAP, TREE_NODES
from src.state_machine import State
from src.ui import Button, draw_card, draw_text


def tree_node_rect(node):
    cx = settings.CENTER_X + node.grid_x * settings.TREE_COL_SPACING
    cy = settings.TREE_TOP_Y + node.grid_y * settings.TREE_ROW_SPACING
    w, h = settings.TREE_NODE_W, settings.TREE_NODE_H
    return pygame.Rect(round(cx - w // 2), round(cy - h // 2), w, h)


def meta_node_rect(index):
    w, gap = settings.META_NODE_W, settings.META_NODE_GAP
    total_w = len(META_NODES) * w + (len(META_NODES) - 1) * gap
    start_x = settings.CENTER_X - total_w // 2
    return pygame.Rect(start_x + index * (w + gap), settings.META_NODES_Y, w, settings.META_NODE_H)


class UpgradesState(State):
    def __init__(self, game):
        super().__init__(game)
        self.back_btn = Button(settings.BACK_BUTTON_RECT, "back", font="small")
        self.node_rects = {node.key: tree_node_rect(node) for node in TREE_NODES}
        self.meta_rects = [meta_node_rect(i) for i in range(len(META_NODES))]

    def handle_event(self, event):
        game = self.game
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            game.states.change("menu")
            return
        if self.back_btn.is_clicked(event):
            game.audio.play("click")
            game.states.change("menu")
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        for node, rect in zip(META_NODES, self.meta_rects, strict=True):
            if rect.collidepoint(event.pos):
                self._after_purchase(game.progression.buy_meta(node))
                return
        for key, rect in self.node_rects.items():
            if rect.collidepoint(event.pos):
                self._after_purchase(game.progression.buy_node(key))
                return

    def _after_purchase(self, bought):
        if bought:
            self.game.world.on_stats_changed()
            self.game.audio.play("upgrade")
        else:
            self.game.audio.play("click")

    def draw(self, surface):
        fonts = self.game.assets.fonts
        prog = self.game.progression
        mouse = pygame.mouse.get_pos()
        self.game.assets.draw_background(surface)

        draw_text(surface, fonts["normal"], "UPGRADE TREE", settings.COLOR_TEXT,
                  (settings.CENTER_X, 34), anchor="center")

        for node in TREE_NODES:
            child = self.node_rects[node.key]
            color = settings.COLOR_INK if prog.is_node_unlocked(node.key) else settings.COLOR_BORDER_SOFT
            for req_key in node.requires:
                parent = self.node_rects[TREE_NODE_MAP[req_key].key]
                start = (parent.centerx, parent.bottom)
                end = (child.centerx, child.top)
                mid_y = (start[1] + end[1]) // 2
                pygame.draw.lines(surface, color, False,
                                  [start, (start[0], mid_y), (end[0], mid_y), end], 3)

        for node in TREE_NODES:
            self._draw_node(surface, fonts, node, mouse)

        draw_text(surface, fonts["tiny"], f"CORE OVERCLOCK (Cores: {prog.cores})", settings.COLOR_STAGE,
                  (settings.CENTER_X, settings.META_NODES_Y - 16), anchor="center")
        for node, rect in zip(META_NODES, self.meta_rects, strict=True):
            self._draw_meta(surface, fonts, node, rect, mouse)

        self.back_btn.draw(surface, fonts, mouse)
        draw_resources(surface, prog, fonts)

    def _draw_node(self, surface, fonts, node, mouse):
        prog = self.game.progression
        rect = self.node_rects[node.key]
        unlocked = prog.is_node_unlocked(node.key)
        maxed = prog.is_node_maxed(node.key)
        cost = prog.node_cost(node.key)
        affordable = prog.can_buy_node(node.key)
        hover = rect.collidepoint(mouse)

        if not unlocked:
            bg, border, shadow = settings.COLOR_PANEL_DARK, settings.COLOR_BORDER_SOFT, 0
        elif maxed:
            bg, border, shadow = settings.COLOR_SAGE, settings.COLOR_INK, 3
        elif hover and affordable:
            bg, border, shadow = settings.COLOR_MUSTARD, settings.COLOR_INK, 1
        elif node.unlocks_tower:
            bg, border, shadow = (236, 206, 186), settings.COLOR_INK, 4
        else:
            bg, border, shadow = settings.COLOR_PANEL, settings.COLOR_INK, 4

        if hover and affordable:
            rect = rect.move(3, 3)
        draw_card(surface, rect, bg, border, shadow=shadow, width=2)

        tiny = fonts["tiny"]
        draw_text(surface, tiny, node.title, settings.COLOR_TEXT if unlocked else settings.COLOR_TEXT_MUTED,
                  (rect.x + 9, rect.y + 7))
        stat = prog.node_stat_text(node.key) if unlocked else "???"
        draw_text(surface, tiny, stat, settings.COLOR_TEXT_DIM if unlocked else settings.COLOR_TEXT_MUTED,
                  (rect.x + 9, rect.bottom - 7), anchor="bottomleft")

        if not unlocked:
            cost_str, cost_color = "LOCKED", settings.COLOR_TEXT_MUTED
        elif maxed:
            cost_str, cost_color = "MAX", settings.COLOR_INK
        else:
            cost_str = f"{cost} exp"
            cost_color = settings.COLOR_GOOD if affordable else settings.COLOR_BAD
        draw_text(surface, tiny, cost_str, cost_color, (rect.right - 9, rect.bottom - 7),
                  anchor="bottomright")

    def _draw_meta(self, surface, fonts, node, rect, mouse):
        prog = self.game.progression
        level = prog.meta_levels[node.key]
        maxed = level >= node.max_level
        can_buy = prog.can_buy_meta(node)
        hover = rect.collidepoint(mouse)

        if maxed:
            bg = settings.COLOR_SAGE
        elif hover and can_buy:
            bg = settings.ACCENT_META
        else:
            bg = settings.COLOR_PANEL if can_buy else settings.COLOR_PANEL_DARK
        draw_card(surface, rect, bg, settings.COLOR_INK if can_buy or maxed else settings.COLOR_BORDER_SOFT,
                  shadow=4 if can_buy else 0, width=2)
        tiny = fonts["tiny"]
        draw_text(surface, tiny, f"{node.title} [{level}/{node.max_level}]", settings.COLOR_INK,
                  (rect.x + 10, rect.y + 6))
        draw_text(surface, tiny, "MAX" if maxed else f"{node.cost} core",
                  settings.COLOR_GOOD if can_buy else settings.COLOR_TEXT_MUTED,
                  (rect.x + 10, rect.bottom - 6), anchor="bottomleft")
