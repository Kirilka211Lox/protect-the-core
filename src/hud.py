import pygame
#HUD ?
from src import settings
from src.ui import draw_bar, draw_card, draw_panel, draw_text


def draw_hud(surface, world, highscores, fonts):
    prog = world.progression
    tiny = fonts["tiny"]
    small = fonts["small"]

    panel = pygame.Rect(16, 16, 330, 178)
    draw_panel(surface, panel)
    x = panel.x + 14
    y = panel.y + 10

    draw_text(surface, small, f"SCORE {world.score}", settings.COLOR_SCORE, (x, y))
    best = max(highscores.best_score, world.score)
    draw_text(surface, tiny, f"BEST {best}", settings.COLOR_TEXT_DIM, (panel.right - 14, y + 4),
              anchor="topright")

    y += 32
    draw_text(surface, tiny, f"CORE HP {max(0, round(world.core_health))}/{world.max_core_health}",
              settings.COLOR_HP, (x, y))
    draw_bar(surface, (x, y + 20, panel.width - 28, 10),
             world.core_health / max(1, world.max_core_health), settings.COLOR_HP)

    y += 40
    stage_label = "BOSS!" if world.boss_spawned else f"{world.stage_kills}/{settings.KILLS_PER_STAGE}"
    draw_text(surface, tiny, f"STAGE {world.stage}  ({stage_label})", settings.COLOR_STAGE, (x, y))
    fraction = 1.0 if world.boss_spawned else world.stage_kills / settings.KILLS_PER_STAGE
    bar_color = settings.COLOR_HP if world.boss_spawned else settings.COLOR_SAGE
    draw_bar(surface, (x, y + 20, panel.width - 28, 6), fraction, bar_color)

    y += 36
    draw_text(surface, tiny, f"EXP {prog.exp} ({prog.exp_mult:.2f}x)", settings.COLOR_EXP, (x, y))
    _interval, small_tier, big_tier = world.difficulty_scales()
    draw_text(surface, tiny, f"diff S{small_tier}/B{big_tier}", settings.COLOR_TEXT_MUTED,
              (panel.right - 14, y), anchor="topright")
    y += 20
    draw_text(surface, tiny, f"GEARS {prog.gears}   CORES {prog.cores}", settings.COLOR_GEARS, (x, y))


def draw_resources(surface, progression, fonts):
    tiny = fonts["tiny"]
    panel = pygame.Rect(16, 16, 260, 58)
    draw_panel(surface, panel, shadow=4)
    draw_text(surface, tiny, f"EXP {progression.exp} ({progression.exp_mult:.2f}x)",
              settings.COLOR_EXP, (panel.x + 12, panel.y + 9))
    draw_text(surface, tiny, f"GEARS {progression.gears} | CORES {progression.cores}",
              settings.COLOR_GEARS, (panel.x + 12, panel.y + 31))


def draw_build_cards(surface, world, fonts):
    tiny = fonts["tiny"]
    count = len(settings.TOWER_ORDER)
    card_w, card_h, gap = settings.BUILD_CARD_W, settings.BUILD_CARD_H, settings.BUILD_CARD_GAP
    margin = settings.BUILD_CARD_MARGIN
    start_y = settings.SCREEN_HEIGHT - margin - (count * (card_h + gap) - gap)
    x = settings.SCREEN_WIDTH - margin - card_w

    for idx, kind in enumerate(settings.TOWER_ORDER):
        spec = settings.TOWER_TYPES[kind]
        rect = pygame.Rect(x, start_y + idx * (card_h + gap), card_w, card_h)
        unlocked = world.stats.unlocked_towers.get(kind, False)
        remaining = world.build_cooldowns[kind]
        affordable = world.progression.gears >= spec["gear_cost"]
        ready = unlocked and remaining <= 0
        color = spec["card_color"]

        draw_card(surface, rect, settings.COLOR_PANEL if unlocked else settings.COLOR_PANEL_DARK,
                  settings.COLOR_INK if unlocked else settings.COLOR_BORDER_SOFT,
                  shadow=4 if ready and affordable else 0, width=2)
        if unlocked:
            pygame.draw.rect(surface, color, (rect.x + 2, rect.y + 2, 7, rect.height - 4))

        label = f"{spec['hotkey']} - {spec['label']} ({spec['gear_cost']}g)"
        label_color = (settings.COLOR_TEXT if ready else
                       settings.COLOR_TEXT_DIM if unlocked else settings.COLOR_TEXT_MUTED)
        draw_text(surface, tiny, label, label_color, (rect.x + 16, rect.y + 5))

        if not unlocked:
            status, status_color = "LOCKED", settings.COLOR_TEXT_MUTED
        elif not ready:
            status, status_color = f"{remaining / settings.FPS:.1f}s", settings.COLOR_GEARS
        elif not affordable:
            status, status_color = "NO GEARS", settings.COLOR_BAD
        else:
            status, status_color = "READY", settings.COLOR_GOOD
        draw_text(surface, tiny, status, status_color, (rect.right - 10, rect.y + 5), anchor="topright")

        line_y = rect.bottom - 8
        x0, x1 = rect.x + 16, rect.right - 10
        pygame.draw.line(surface, settings.COLOR_PANEL_DARK, (x0, line_y), (x1, line_y), 4)
        if unlocked:
            progress = 1.0 - remaining / spec["build_cooldown"]
            if progress > 0:
                pygame.draw.line(surface, settings.COLOR_INK if ready else settings.COLOR_TEXT_MUTED,
                                 (x0, line_y), (round(x0 + (x1 - x0) * progress), line_y), 4)


def draw_controls_hint(surface, fonts):
    text = "Q W E R T Y - build at cursor   P / Esc - pause   M - mute   F11 - fullscreen   F12 - screenshot"
    draw_text(surface, fonts["tiny"], text, settings.COLOR_TEXT_MUTED,
              (16, settings.SCREEN_HEIGHT - 28))
