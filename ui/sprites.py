# ui/sprites.py
# Little pictures drawn with code (no image files): people, a ball, stumps, a bat,
# a trophy and confetti. Every picture is made of rectangles, circles and lines.

import math
import random

import pygame

from ui import theme

SKIN_TONES = [(241, 194, 150), (224, 172, 125), (198, 134, 92), (141, 85, 54)]
HAIR_COLORS = [(35, 25, 20), (80, 50, 30), (150, 100, 50), (20, 20, 20), (200, 160, 70)]
OUTLINE = (20, 20, 20)


def _name_number(name):
    """Turn a name into a number so the same name always gets the same look.
    (Python's built-in hash() changes every run, so we add up letters ourselves.)"""
    return sum((index + 1) * ord(letter) for index, letter in enumerate(name))


def shirt_color_for_role(role):
    """Each kind of player wears a different shirt color (colors are color-blind friendly)."""
    if "Spin" in role:
        return (0, 114, 178)        # blue
    if "Fast" in role or "Pacer" in role:
        return (230, 159, 0)        # orange
    if "All" in role:
        return (0, 158, 115)        # green
    if "Wicket" in role:
        return (204, 121, 167)      # pink
    if "Bench" in role:
        return (130, 130, 130)      # grey
    return (190, 35, 35)            # red: batsmen


def draw_avatar(screen, x, y, size, name, role="", shirt_color=None):
    """Draw a pixel person in a size x size box with its top-left corner at (x, y)."""
    number = _name_number(name)
    skin = SKIN_TONES[number % len(SKIN_TONES)]
    hair = HAIR_COLORS[(number // 4) % len(HAIR_COLORS)]
    shirt = shirt_color or shirt_color_for_role(role)
    unit = size / 16   # the person is drawn on a 16 x 16 grid

    def block(column, row, width, height, color):
        pygame.draw.rect(screen, color, (x + column * unit, y + row * unit, width * unit + 1, height * unit + 1))

    block(2, 10, 12, 6, shirt)        # shirt and shoulders
    block(0, 11, 3, 4, skin)          # left arm
    block(13, 11, 3, 4, skin)         # right arm
    block(6, 9, 4, 2, skin)           # neck
    block(4, 2, 8, 8, skin)           # face
    block(3, 1, 10, 3, hair)          # hair on top
    block(3, 3, 1, 3, hair)           # sideburns
    block(12, 3, 1, 3, hair)
    block(6, 6, 1, 1, OUTLINE)        # eyes
    block(9, 6, 1, 1, OUTLINE)
    block(7, 8, 2, 1, (150, 70, 60))  # mouth
    pygame.draw.rect(screen, OUTLINE, (x + 2 * unit, y + 10 * unit, 12 * unit, 6 * unit), width=max(1, int(unit / 2)))


def draw_ball(screen, center_x, center_y, radius):
    """A red cricket ball with a white seam."""
    pygame.draw.circle(screen, (185, 30, 30), (center_x, center_y), radius)
    pygame.draw.circle(screen, OUTLINE, (center_x, center_y), radius, width=max(1, radius // 8))
    seam = pygame.Rect(center_x - radius // 2, center_y - radius, radius, radius * 2)
    pygame.draw.arc(screen, (250, 250, 250), seam, -1.2, 1.2, max(1, radius // 7))
    pygame.draw.arc(screen, (250, 250, 250), seam.move(-radius // 3, 0), -1.2, 1.2, max(1, radius // 7))


def draw_stumps(screen, center_x, bottom_y, height, knocked=False):
    """Three stumps with two bails on top. If knocked=True they lean over (bowled!)."""
    gap = max(6, height // 4)
    for number in (-1, 0, 1):
        stump_x = center_x + number * gap
        if knocked:
            top_x = stump_x + number * height // 3 + height // 6
            pygame.draw.line(screen, (240, 215, 150), (stump_x, bottom_y), (top_x, bottom_y - height + height // 5), max(3, height // 12))
        else:
            pygame.draw.rect(screen, (240, 215, 150), (stump_x - 2, bottom_y - height, max(4, height // 12), height))
    if not knocked:
        pygame.draw.rect(screen, (255, 255, 255), (center_x - gap, bottom_y - height - 3, gap * 2 + 4, 4))


def _rotate(points, center, degrees):
    """Spin a list of (x, y) points around a center point."""
    angle = math.radians(degrees)
    result = []
    for point_x, point_y in points:
        dx, dy = point_x - center[0], point_y - center[1]
        result.append((center[0] + dx * math.cos(angle) - dy * math.sin(angle),
                       center[1] + dx * math.sin(angle) + dy * math.cos(angle)))
    return result


def draw_bat(screen, center_x, center_y, length, degrees=35):
    """A cricket bat: a wide wooden blade and a thin handle, tilted by `degrees`."""
    width = length // 4
    blade = [(center_x - width // 2, center_y - length // 6), (center_x + width // 2, center_y - length // 6),
             (center_x + width // 2, center_y + length // 2), (center_x - width // 2, center_y + length // 2)]
    handle = [(center_x - width // 8, center_y - length // 2), (center_x + width // 8, center_y - length // 2),
              (center_x + width // 8, center_y - length // 6), (center_x - width // 8, center_y - length // 6)]
    for shape, color in ((blade, (222, 184, 115)), (handle, (110, 70, 40))):
        points = _rotate(shape, (center_x, center_y), degrees)
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, OUTLINE, points, 2)


def draw_trophy(screen, center_x, center_y, scale, color=(245, 190, 40)):
    """A trophy cup. Gold for champions, silver or bronze for other places."""
    dark = tuple(max(0, value - 70) for value in color)
    light = tuple(min(255, value + 50) for value in color)
    unit = scale / 10
    # Handles on both sides.
    for side in (-1, 1):
        pygame.draw.circle(screen, dark, (int(center_x + side * 5.2 * unit), int(center_y - 3 * unit)), int(2.6 * unit), width=max(2, int(unit)))
    # Cup bowl, stem, and base.
    bowl = [(center_x - 5 * unit, center_y - 7 * unit), (center_x + 5 * unit, center_y - 7 * unit),
            (center_x + 3 * unit, center_y + unit), (center_x - 3 * unit, center_y + unit)]
    pygame.draw.polygon(screen, color, bowl)
    pygame.draw.polygon(screen, OUTLINE, bowl, 2)
    pygame.draw.rect(screen, light, (center_x - 3.6 * unit, center_y - 6.2 * unit, 1.4 * unit, 5 * unit))  # shine
    pygame.draw.rect(screen, dark, (center_x - unit, center_y + unit, 2 * unit, 3 * unit))
    pygame.draw.rect(screen, color, (center_x - 4 * unit, center_y + 4 * unit, 8 * unit, 2 * unit))
    pygame.draw.rect(screen, OUTLINE, (center_x - 4 * unit, center_y + 4 * unit, 8 * unit, 2 * unit), 2)


class Confetti:
    """Falling coloured paper for happy moments. Call update() then draw() every frame."""

    COLORS = [(245, 190, 40), (190, 35, 35), (0, 114, 178), (0, 158, 115), (255, 255, 255)]

    def __init__(self, amount=90):
        self.pieces = [self._new_piece(random.randint(-720, 0)) for _ in range(amount)]

    def _new_piece(self, y):
        return [random.randint(0, 1280), y, random.uniform(-1, 1), random.uniform(2, 5),
                random.choice(self.COLORS), random.randint(5, 10)]

    def update(self):
        for piece in self.pieces:
            piece[0] += piece[2]
            piece[1] += piece[3]
            if piece[1] > 730:                      # fell off the bottom: restart at the top
                piece[:] = self._new_piece(-10)

    def draw(self, screen):
        for x, y, _, _, color, size in self.pieces:
            pygame.draw.rect(screen, color, (x, y, size, size))
