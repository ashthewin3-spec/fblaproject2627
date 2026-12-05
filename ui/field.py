# ui/field.py
# Draws the cricket field for the match screen: mowed rings, a pitch with stumps,
# the batter and bowler as pixel people, fielders, and an animated ball.

import pygame

from ui import theme
from ui.sprites import draw_avatar, draw_ball, draw_stumps

OUR_SHIRT = (190, 35, 35)       # red
THEIR_SHIRT = (0, 114, 178)     # blue


def draw_field(screen, rect, we_are_batting, batter=("Batter", ""), bowler=("Bowler", ""), ball_progress=None):
    """Draw the field inside `rect`.

    batter / bowler  -- (name, role) pairs so each person gets their own face
    ball_progress    -- None for no ball, or 0.0 to 1.0 for how far the ball has flown down the pitch
    """
    pygame.draw.rect(screen, (30, 80, 45), rect)
    # Mowed grass: oval rings in two greens.
    for ring in range(6):
        color = theme.COLOR_BACKGROUND_STRIPE if ring % 2 == 0 else theme.COLOR_BACKGROUND
        pygame.draw.ellipse(screen, color, rect.inflate(-14 - ring * 22, -14 - ring * 14))
    pygame.draw.ellipse(screen, (250, 250, 250), rect.inflate(-14, -14), width=4)   # boundary rope

    # The pitch: the tan strip in the middle, with white crease lines and stumps at both ends.
    pitch = pygame.Rect(0, 0, 46, rect.height - 130)
    pitch.center = rect.center
    pygame.draw.rect(screen, theme.COLOR_PANEL, pitch)
    pygame.draw.rect(screen, (190, 160, 105), pitch, width=2)
    for crease_y in (pitch.top + 22, pitch.bottom - 22):
        pygame.draw.line(screen, (255, 255, 255), (pitch.left - 8, crease_y), (pitch.right + 8, crease_y), 2)
    draw_stumps(screen, pitch.centerx, pitch.top + 22, 22)
    draw_stumps(screen, pitch.centerx, pitch.bottom - 22, 22)

    batting_shirt = OUR_SHIRT if we_are_batting else THEIR_SHIRT
    fielding_shirt = THEIR_SHIRT if we_are_batting else OUR_SHIRT

    # Fielders around the field (small faces, all the same shirt color).
    center_x, center_y = rect.center
    for number, (offset_x, offset_y) in enumerate([(-175, -55), (175, -55), (-195, 45), (195, 45), (-85, 95), (95, 98)]):
        _shadow(screen, center_x + offset_x + 13, center_y + offset_y + 38, 13)
        draw_avatar(screen, center_x + offset_x, center_y + offset_y, 26, f"Fielder{number}", shirt_color=fielding_shirt)

    # Bowler at the top end, batter at the bottom end. These two use the real players' faces.
    _shadow(screen, pitch.centerx + 40, pitch.top + 8 + 44, 18)
    draw_avatar(screen, pitch.centerx + 22, pitch.top + 8, 38, bowler[0], bowler[1], fielding_shirt)
    _shadow(screen, pitch.centerx - 38, pitch.bottom - 54 + 44, 18)
    draw_avatar(screen, pitch.centerx - 58, pitch.bottom - 62, 40, batter[0], batter[1], batting_shirt)

    if ball_progress is not None:
        ball_y = int(pitch.top + 40 + (pitch.height - 80) * ball_progress)
        _shadow(screen, pitch.centerx, ball_y + 12, 6)
        draw_ball(screen, pitch.centerx, ball_y - int(12 * (1 - abs(2 * ball_progress - 1))), 7)


def _shadow(screen, center_x, center_y, radius):
    """A dark flat oval under a person so they look like they stand on the grass."""
    pygame.draw.ellipse(screen, (20, 60, 30), (center_x - radius, center_y - radius // 3, radius * 2, radius * 2 // 3))
