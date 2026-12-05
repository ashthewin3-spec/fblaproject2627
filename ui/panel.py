# ui/panel.py
# A Panel is a square box that groups things together, with a retro hard shadow.

import pygame

from ui import theme


class Panel:
    def __init__(self, x, y, width, height):
        # A Rect remembers a position and a size.
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, screen):
        """Draw shadow first, then the box, then its thick border on top."""
        shadow_rect = self.rect.move(theme.SHADOW_OFFSET, theme.SHADOW_OFFSET)
        pygame.draw.rect(screen, theme.COLOR_SHADOW, shadow_rect)
        pygame.draw.rect(screen, theme.COLOR_PANEL, self.rect)
        pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, self.rect, width=theme.BORDER_WIDTH)
        # A thin inner line and four little bolts make it look like a metal sign.
        pygame.draw.rect(screen, (190, 160, 105), self.rect.inflate(-14, -14), width=2)
        for corner_x in (self.rect.left + 9, self.rect.right - 10):
            for corner_y in (self.rect.top + 9, self.rect.bottom - 10):
                pygame.draw.circle(screen, (120, 100, 70), (corner_x, corner_y), 3)


def draw_heading(screen, text, size, left, top):
    """A heading on a dark scoreboard strip, so it is easy to read on top of the sky."""
    from ui.text import draw_text, line_height, text_width  # imported here to avoid a circular import
    strip = pygame.Rect(left, top, text_width(text, size) + 40, line_height(size) + 16)
    pygame.draw.rect(screen, theme.COLOR_SHADOW, strip.move(4, 4))
    pygame.draw.rect(screen, theme.COLOR_BOARD, strip)
    pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, strip, width=3)
    draw_text(screen, text, size, theme.COLOR_BOARD_TEXT, topleft=(strip.left + 20, strip.top + 8))
