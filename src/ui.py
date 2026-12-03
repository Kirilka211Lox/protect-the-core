import pygame

from src import settings


def draw_card(surface, rect, fill=settings.COLOR_PANEL, border=settings.COLOR_BORDER,
              shadow=settings.SHADOW_OFFSET, width=settings.BORDER_WIDTH):
    rect = pygame.Rect(rect)
    if shadow:
        pygame.draw.rect(surface, settings.COLOR_SHADOW, rect.move(shadow, shadow))
    pygame.draw.rect(surface, fill, rect)
    pygame.draw.rect(surface, border, rect, width)


class Button:
    def __init__(self, rect, text, accent=settings.ACCENT_INFO, font="normal"):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.accent = accent
        self.font = font
        self.disabled = False

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (not self.disabled and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and self.rect.collidepoint(event.pos))

    def draw(self, surface, fonts, mouse_pos):
        if self.disabled:
            draw_card(surface, self.rect, settings.COLOR_PANEL_DARK, settings.COLOR_BORDER_SOFT, shadow=0)
            color, rect = settings.COLOR_TEXT_MUTED, self.rect
        elif self.is_hovered(mouse_pos):
            rect = self.rect.move(3, 3)
            draw_card(surface, rect, self.accent, shadow=2)
            color = settings.COLOR_INK
        else:
            rect = self.rect
            draw_card(surface, rect)
            color = settings.COLOR_INK
        surf = fonts[self.font].render(self.text, True, color)
        surface.blit(surf, surf.get_rect(center=rect.center))


def draw_panel(surface, rect, fill=settings.COLOR_PANEL, border=settings.COLOR_BORDER, shadow=7):
    draw_card(surface, rect, fill, border, shadow=shadow)


def draw_text(surface, font, text, color, pos, anchor="topleft"):
    surf = font.render(text, True, color)
    rect = surf.get_rect(**{anchor: pos})
    surface.blit(surf, rect)
    return rect


def draw_tilted_text(surface, font, text, color, center, angle):
    surf = pygame.transform.rotate(font.render(text, True, color), angle)
    surface.blit(surf, surf.get_rect(center=center))


def draw_bar(surface, rect, fraction, color, back=settings.COLOR_PANEL_DARK):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, back, rect)
    fill_w = round(rect.width * max(0.0, min(1.0, fraction)))
    if fill_w > 0:
        pygame.draw.rect(surface, color, (rect.x, rect.y, fill_w, rect.height))
    pygame.draw.rect(surface, settings.COLOR_INK, rect, 2)


def make_dim_overlay(alpha=170):
    overlay = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((*settings.COLOR_BG, alpha))
    return overlay


def vertical_buttons(labels, top_y, width=settings.MENU_BUTTON_W, height=settings.MENU_BUTTON_H,
                     gap=settings.MENU_BUTTON_GAP):
    buttons = []
    x = settings.CENTER_X - width // 2
    for idx, (text, accent) in enumerate(labels):
        rect = (x, top_y + idx * (height + gap), width, height)
        buttons.append(Button(rect, text, accent))
    return buttons
