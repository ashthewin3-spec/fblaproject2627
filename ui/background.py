# ui/background.py
# Draws the stadium scene behind every screen: sky, drifting clouds, a crowd in the stands,
# and a mowed grass field. The still parts are painted once and reused (it is faster).

import pygame

from ui import theme

STRIPE_WIDTH = 80
SKY_HEIGHT = 96
STANDS_HEIGHT = 78

_still_picture = None   # sky + stands + grass, painted once


def _make_still_picture(width, height):
    picture = pygame.Surface((width, height))
    # Sky: bands of blue getting lighter toward the horizon.
    for band in range(8):
        shade = (70 + band * 12, 150 + band * 9, 215 + band * 4)
        pygame.draw.rect(picture, shade, (0, band * SKY_HEIGHT // 8, width, SKY_HEIGHT // 8 + 1))
    pygame.draw.circle(picture, (255, 235, 150), (1150, 52), 26)   # the sun
    # Stands: a dark concrete block.
    pygame.draw.rect(picture, (70, 70, 85), (0, SKY_HEIGHT, width, STANDS_HEIGHT))
    pygame.draw.rect(picture, (50, 50, 62), (0, SKY_HEIGHT + STANDS_HEIGHT - 6, width, 6))
    # Grass with mowed stripes.
    grass_top = SKY_HEIGHT + STANDS_HEIGHT
    pygame.draw.rect(picture, theme.COLOR_BACKGROUND, (0, grass_top, width, height - grass_top))
    for stripe_x in range(0, width, STRIPE_WIDTH * 2):
        pygame.draw.rect(picture, theme.COLOR_BACKGROUND_STRIPE, (stripe_x, grass_top, STRIPE_WIDTH, height - grass_top))
    return picture


def _draw_clouds(screen, ticks):
    """Three fluffy clouds that drift slowly to the right and wrap around."""
    for number, (start_x, y_position) in enumerate([(100, 20), (520, 48), (860, 14)]):
        x_position = (start_x + ticks // (40 + number * 15)) % 1500 - 150
        for offset_x, offset_y, radius in [(0, 0, 14), (18, -6, 18), (40, 0, 14), (20, 6, 12)]:
            pygame.draw.circle(screen, (255, 255, 255), (x_position + offset_x, y_position + offset_y), radius)


def _draw_crowd(screen, ticks):
    """Rows of little spectators. Every other one hops up and down."""
    bounce_phase = (ticks // 350) % 2
    shirt_colors = [(190, 35, 35), (245, 190, 40), (240, 240, 240), (0, 114, 178), (0, 158, 115)]
    for row in range(5):
        row_y = SKY_HEIGHT + 6 + row * 14
        for column in range(0, screen.get_width(), 11):
            hop = -3 if (column // 11 + row + bounce_phase) % 2 == 0 else 0
            color = shirt_colors[(column // 11 * 7 + row * 3) % len(shirt_colors)]
            pygame.draw.rect(screen, color, (column + 2, row_y + 6 + hop, 7, 7))          # body
            pygame.draw.rect(screen, (241, 194, 150), (column + 3, row_y + 1 + hop, 5, 5))  # head


def draw_background(screen):
    """Paint the whole stadium scene."""
    global _still_picture
    if _still_picture is None or _still_picture.get_size() != screen.get_size():
        _still_picture = _make_still_picture(*screen.get_size())
    ticks = pygame.time.get_ticks()
    screen.blit(_still_picture, (0, 0))
    _draw_clouds(screen, ticks)
    _draw_crowd(screen, ticks)
