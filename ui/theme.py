# ui/theme.py
# One place for every color and font size, so the whole game looks the same.
# Colors are (red, green, blue). Retro cricket look: mowed grass, pitch tan,
# cricket-ball red and scoreboard cream. Text is always high contrast, and
# buttons also change brightness (not only color) so color-blind players can tell states apart.

COLOR_BACKGROUND = (30, 110, 45)        # grass green
COLOR_BACKGROUND_STRIPE = (38, 125, 52) # lighter green for the mowed stripes
COLOR_PANEL = (222, 196, 140)           # pitch tan
COLOR_PANEL_BORDER = (20, 20, 20)       # thick dark outline, like old pixel games
COLOR_SHADOW = (15, 60, 25)             # hard shadow under panels and buttons

COLOR_TEXT = (255, 255, 255)            # white text for dark/red areas
COLOR_TEXT_DARK = (25, 20, 15)          # near-black text for tan/cream areas

COLOR_BUTTON = (190, 35, 35)            # cricket-ball red
COLOR_BUTTON_HOVER = (255, 244, 205)    # bright scoreboard cream when hovered
COLOR_BUTTON_PRESSED = (245, 190, 40)   # gold flash while pressed
COLOR_BUTTON_DISABLED = (160, 150, 130) # grey: this button cannot be used right now

# Colors for the stat bars (blue, gold and teal are easy to tell apart for color-blind players).
COLOR_BAR_MORALE = (230, 159, 0)
COLOR_BAR_FITNESS = (0, 114, 178)
COLOR_BAR_BUDGET = (0, 158, 115)
COLOR_HIGHLIGHT = (245, 190, 40)        # gold outline for the selected thing

# Font sizes. The game draws text small and blows it up 2x, so letters look like pixels.
FONT_SIZE_TITLE = 64
FONT_SIZE_NORMAL = 36
FONT_SIZE_SMALL = 36

# Pixel look settings.
BORDER_WIDTH = 4
SHADOW_OFFSET = 6

# Scoreboard look (dark green board with cream text).
COLOR_BOARD = (16, 52, 34)
COLOR_BOARD_TEXT = (255, 244, 205)
