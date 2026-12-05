# ui/tooltip.py
# Small help boxes that appear when the mouse rests on a button.
# Buttons call set_hover() while drawing; main.py calls draw() last so the box is on top.

import pygame

from ui import theme
from ui.text import draw_text, line_height, text_width

_pending = None   # (text, button rectangle) for the button under the mouse, if any


def set_hover(text, button_rect):
    """A button says: "the mouse is on me, show this tip"."""
    global _pending
    _pending = (text, button_rect)


def draw(screen):
    """Draw the tip (if any) near its button, then forget it until next frame."""
    global _pending
    if _pending is None:
        return
    text, button_rect = _pending
    _pending = None
    width = text_width(text, 24) + 28
    height = line_height(24) + 16
    x = max(8, min(button_rect.centerx - width // 2, screen.get_width() - width - 8))
    y = button_rect.bottom + 10
    if y + height > screen.get_height() - 8:   # no room below: show above the button
        y = button_rect.top - height - 10
    box = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, theme.COLOR_BOARD, box)
    pygame.draw.rect(screen, theme.COLOR_HIGHLIGHT, box, width=3)
    draw_text(screen, text, 24, theme.COLOR_BOARD_TEXT, topleft=(box.left + 14, box.top + 8))
