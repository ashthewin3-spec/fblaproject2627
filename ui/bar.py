# ui/bar.py
# A stat bar: a label with a filled bar under it (used for morale, fitness, budget).

import pygame

from ui import theme
from ui.text import draw_text


def draw_stat_bar(screen, x, y, width, label, value, max_value, color):
    """Draw "label value" above a bar that is filled by value / max_value."""
    draw_text(screen, f"{label}: {value}", 28, theme.COLOR_TEXT_DARK, topleft=(x, y))
    bar_rect = pygame.Rect(x, y + 30, width, 22)
    pygame.draw.rect(screen, (245, 235, 210), bar_rect)  # empty part of the bar
    filled_width = int(width * max(0, min(value, max_value)) / max_value)
    pygame.draw.rect(screen, color, (x, y + 30, filled_width, 22))
    pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, bar_rect, width=3)
