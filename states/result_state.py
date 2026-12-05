# states/result_state.py
# Shows who won, applies the match effects, and decides what comes next.

import pygame

from logic import season_flow
from ui import sound, theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel
from ui.sprites import Confetti, draw_ball, draw_trophy
from ui.text import draw_text


class ResultState:
    def __init__(self, game):
        self.game = game
        self.panel = Panel(240, 80, 800, 580)
        self.continue_button = Button(480, 585, 320, 65, "Continue", self.continue_season, hotkey=pygame.K_RETURN)

    def on_enter(self):
        game = self.game
        self.match = game.current_match
        self.won = self.match.we_won()
        # Work out the reasons first, because record_match changes morale and fitness.
        self.reason_lines = season_flow.explain_result(game.team, game.season, self.match)
        self.effect_lines = season_flow.record_match(game.team, game.season, self.match)
        self.ending = season_flow.ending_after_match(game.team, game.season)
        self.confetti = Confetti(70) if self.won else None
        sound.play("win" if self.won else "lose")

    def continue_season(self):
        if self.ending:
            self.game.end_season(self.ending)
        else:
            season_flow.start_next_week(self.game.team, self.game.season)
            self.game.change_state("weekly_menu")

    def handle_event(self, event):
        self.continue_button.handle_event(event)

    def update(self):
        if self.confetti:
            self.confetti.update()

    def draw(self, screen):
        season = self.game.season
        draw_background(screen)
        self.panel.draw(screen)
        draw_text(screen, "VICTORY!" if self.won else "DEFEAT", 72, theme.COLOR_TEXT_DARK, center=(640, 150))
        if self.won:
            draw_trophy(screen, 380, 150, 46)
            draw_trophy(screen, 900, 150, 46)
        else:
            draw_ball(screen, 380, 150, 24)
            draw_ball(screen, 900, 150, 24)
        # A little scoreboard with the final score.
        board = pygame.Rect(340, 205, 600, 70)
        pygame.draw.rect(screen, theme.COLOR_BOARD, board)
        pygame.draw.rect(screen, theme.COLOR_PANEL_BORDER, board, width=4)
        draw_text(screen, f"Academy {self.match.our_runs()}  -  {season.results[-1]['opponent']} {self.match.their_runs()}",
                  36, theme.COLOR_BOARD_TEXT, center=(640, 240))
        for number, line in enumerate(self.effect_lines):
            draw_text(screen, line, 28, theme.COLOR_TEXT_DARK, center=(640, 305 + number * 36))
        # Why did it go this way? This teaches the player that their choices matter.
        draw_text(screen, "Why?", 30, theme.COLOR_TEXT_DARK, center=(640, 395))
        for number, line in enumerate(self.reason_lines):
            draw_text(screen, line, 25, theme.COLOR_TEXT_DARK, center=(640, 427 + number * 30))
        record = f"League: {season.league_wins()} won, {min(len(season.results), 3)} played"
        draw_text(screen, record, 28, theme.COLOR_TEXT_DARK, center=(640, 525))
        if self.ending:
            draw_text(screen, "The season is over...", 30, theme.COLOR_TEXT_DARK, center=(640, 560))
        else:
            next_opponent = season.opponents[season.week_index + 1]
            draw_text(screen, f"Next: {next_opponent.name}", 30, theme.COLOR_TEXT_DARK, center=(640, 560))
        self.continue_button.draw(screen)
        if self.confetti:
            self.confetti.draw(screen)
