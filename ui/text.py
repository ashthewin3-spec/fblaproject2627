# ui/text.py
# Easy functions to write words on the screen.
# Retro trick: we draw the text at half size with no smoothing, then
# scale it up 2x. The letters end up chunky, like an old arcade game.

import pygame

from ui import options

PIXEL_SCALE = 2          # big titles are drawn small and blown up 2x for a chunky arcade look
BIG_TEXT_SIZE = 44       # sizes below this stay sharp and easy to read


def _blow_up_for(size):
    """How much we enlarge text of this size (2 for titles, 1 for everything else)."""
    return PIXEL_SCALE if size >= BIG_TEXT_SIZE else 1

# Making a font is slow, so we make each size once and remember it here.
_font_cache = {}


def get_font(size):
    """Return a font for the given size (and current text-size setting)."""
    key = (size, options.text_scale)
    if key not in _font_cache:
        # None means "use pygame's built-in font", so we need no font file.
        real_size = max(8, int(size * options.text_scale) // _blow_up_for(size))
        _font_cache[key] = pygame.font.Font(None, real_size)
    return _font_cache[key]


def text_width(text, size):
    """How many pixels wide this text will be on screen."""
    return get_font(size).size(text)[0] * _blow_up_for(size)


def line_height(size):
    """How many pixels tall one line of text is."""
    return get_font(size).get_linesize() * _blow_up_for(size)


def draw_text(screen, text, size, color, center=None, topleft=None):
    """Draw text. Give either `center` or `topleft` as an (x, y) pair."""
    # False = no smoothing, so edges stay sharp and blocky.
    small_picture = get_font(size).render(text, False, color)
    blow_up = _blow_up_for(size)
    if blow_up == 1:
        text_picture = small_picture
    else:
        big_size = (small_picture.get_width() * blow_up, small_picture.get_height() * blow_up)
        text_picture = pygame.transform.scale(small_picture, big_size)  # scale() keeps hard edges
    text_rect = text_picture.get_rect()
    if center is not None:
        text_rect.center = center
    elif topleft is not None:
        text_rect.topleft = topleft
    screen.blit(text_picture, text_rect)


def wrap_text(text, size, max_width):
    """Cut a long sentence into lines that each fit inside max_width pixels."""
    lines = []
    current_line = ""
    for word in text.split(" "):
        try_line = word if current_line == "" else current_line + " " + word
        if text_width(try_line, size) <= max_width:
            current_line = try_line
        else:
            if current_line != "":   # a single word wider than the box stays on its own line
                lines.append(current_line)
            current_line = word
    lines.append(current_line)
    return lines


def draw_paragraph(screen, text, size, color, x, y, max_width):
    """Draw a wrapped paragraph. Returns the y position just below it."""
    for line in wrap_text(text, size, max_width):
        draw_text(screen, line, size, color, topleft=(x, y))
        y += line_height(size)
    return y
