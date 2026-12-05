# ui/button.py
# A Button you can hover over and click. It shows feedback for both.

import pygame

from ui import sound, theme, tooltip
from ui.text import draw_text


class Button:
    def __init__(self, x, y, width, height, label, on_click, hotkey=None, font_size=None, tooltip=None):
        """Make a button.

        label     -- the words shown on the button
        on_click  -- a function to run when the player clicks it
        hotkey    -- optional keyboard key (like pygame.K_1) that does the same as a click
        font_size -- optional text size (default is the normal size)
        tooltip   -- optional short help sentence shown when the mouse rests on the button
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.on_click = on_click
        self.hotkey = hotkey
        self.font_size = font_size or theme.FONT_SIZE_NORMAL
        self.tooltip_text = tooltip
        self.is_enabled = True    # a disabled button is grey and ignores clicks
        self.is_hovered = False   # is the mouse over the button right now?
        self.is_pressed = False   # is the mouse button held down on it?

    def click(self):
        """Do what the button does, with a click sound."""
        sound.play("click")
        self.on_click()

    def handle_event(self, event):
        """Look at one mouse or keyboard event and update the button."""
        if not self.is_enabled:
            return
        if event.type == pygame.KEYDOWN and self.hotkey is not None and event.key == self.hotkey:
            self.click()
        elif event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Left click started on the button: remember it.
            self.is_pressed = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            # A click counts only if the mouse is released on the same button.
            # This lets players change their mind by sliding away first.
            was_pressed = self.is_pressed
            self.is_pressed = False
            if was_pressed and self.rect.collidepoint(event.pos):
                self.click()

    def draw(self, screen):
        """Pick a color for the current state, then draw shadow, box, border and label."""
        if self.is_hovered and self.is_enabled and self.tooltip_text:
            tooltip.set_hover(self.tooltip_text, self.rect)
        if not self.is_enabled:
            color = theme.COLOR_BUTTON_DISABLED
        elif self.is_pressed:
            color = theme.COLOR_BUTTON_PRESSED
        elif self.is_hovered:
            color = theme.COLOR_BUTTON_HOVER
        else:
            color = theme.COLOR_BUTTON
        # A pressed button moves down onto its shadow, like pushing a real button.
        draw_rect = self.rect.move(theme.SHADOW_OFFSET, theme.SHADOW_OFFSET) if self.is_pressed else self.rect
        if not self.is_pressed:
            pygame.draw.rect(screen, theme.COLOR_SHADOW, self.rect.move(theme.SHADOW_OFFSET, theme.SHADOW_OFFSET))
        pygame.draw.rect(screen, color, draw_rect)
        pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, draw_rect, width=theme.BORDER_WIDTH)
        # Bevel: a light line on the top and left, a dark line on the bottom and right.
        inner = draw_rect.inflate(-theme.BORDER_WIDTH * 2, -theme.BORDER_WIDTH * 2)
        light = tuple(min(255, value + 55) for value in color)
        dark = tuple(max(0, value - 60) for value in color)
        pygame.draw.line(screen, light, inner.topleft, inner.topright, 3)
        pygame.draw.line(screen, light, inner.topleft, inner.bottomleft, 3)
        pygame.draw.line(screen, dark, inner.bottomleft, inner.bottomright, 3)
        pygame.draw.line(screen, dark, inner.topright, inner.bottomright, 3)
        # White text on the red button, dark text on every other color.
        text_color = theme.COLOR_TEXT if color == theme.COLOR_BUTTON else theme.COLOR_TEXT_DARK
        draw_text(screen, self.label, self.font_size, text_color, center=draw_rect.center)
