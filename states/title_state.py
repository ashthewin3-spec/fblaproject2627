# states/title_state.py
# The first screen: a scoreboard with the game name, three buttons, and some cricket gear.

import pygame

from ui import theme
from ui.background import draw_background
from ui.button import Button
from ui.sprites import draw_ball, draw_bat, draw_stumps, draw_trophy
from ui.text import draw_text


class TitleState:
    def __init__(self, game):
        # `game` is the main Game object. We use it to change screens or quit.
        self.game = game
        self.buttons = [
            Button(480, 330, 320, 70, "Play", self.start_game, hotkey=pygame.K_p, tooltip="Start a new season."),
            Button(480, 425, 320, 70, "Instructions", lambda: game.change_state("instructions"), hotkey=pygame.K_i,
                   tooltip="Learn the rules."),
            Button(480, 520, 320, 70, "Quit", game.quit_game, hotkey=pygame.K_q, tooltip="Close the game."),
        ]

    def start_game(self):
        """Begin a new season: fresh team, then the preseason tryouts."""
        self.game.new_game()
        self.game.change_state("recruit")

    def handle_event(self, event):
        for button in self.buttons:
            button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        draw_background(screen)
        # The scoreboard: a dark green board on two posts, like a real ground has.
        board = pygame.Rect(240, 40, 800, 250)
        for post_x in (board.left + 90, board.right - 100):
            pygame.draw.rect(screen, (60, 45, 30), (post_x, board.bottom - 5, 14, 40))
        pygame.draw.rect(screen, theme.COLOR_SHADOW, board.move(8, 8))
        pygame.draw.rect(screen, theme.COLOR_BOARD, board)
        pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, board, width=6)
        pygame.draw.rect(screen, (230, 210, 160), board.inflate(-20, -20), width=2)
        draw_text(screen, "CRICKET", 64, theme.COLOR_BOARD_TEXT, center=(640, 110))
        draw_text(screen, "ACADEMY", 64, theme.COLOR_BOARD_TEXT, center=(640, 180))
        draw_text(screen, "Road to the Championship", 32, theme.COLOR_HIGHLIGHT, center=(640, 250))

        # One plain sentence so a stranger knows what the game is about.
        draw_text(screen, "Coach a cricket team to win the state championship.", 26, theme.COLOR_TEXT,
                  center=(640, 305))

        # Cricket gear on both sides of the buttons.
        draw_bat(screen, 250, 460, 190, degrees=-25)
        draw_stumps(screen, 330, 560, 90)
        draw_ball(screen, 1020, 540, 26)
        draw_trophy(screen, 1030, 440, 70)

        for button in self.buttons:
            button.draw(screen)
        draw_text(screen, "ESC quits at any time", 24, theme.COLOR_TEXT, center=(640, 650))
