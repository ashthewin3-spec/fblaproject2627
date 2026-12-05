# states/season_end_state.py
# The ending screen with a season report card: score and player growth charts.

import pygame

from data.endings_data import ENDINGS_DATA
from logic import season_flow
from ui import sound, theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel
from ui.sprites import Confetti, draw_avatar, draw_stumps, draw_trophy
from ui.text import draw_paragraph, draw_text


class SeasonEndState:
    def __init__(self, game):
        self.game = game
        self.panel = Panel(40, 56, 1200, 640)
        self.again_button = Button(300, 625, 320, 55, "Play Again", self.play_again, hotkey=pygame.K_RETURN, font_size=32)
        self.menu_button = Button(660, 625, 320, 55, "Main Menu", lambda: game.change_state("title"), font_size=32)

    def on_enter(self):
        game = self.game
        self.ending = ENDINGS_DATA[game.season.ending]
        game.season.final_score = season_flow.final_score(game.team, game.season, game.season.ending)
        happy = game.season.ending in ("champion", "dynasty")
        self.confetti = Confetti(110) if happy else None
        sound.play("win" if happy else "lose")

    def play_again(self):
        self.game.new_game()
        self.game.change_state("recruit")

    def handle_event(self, event):
        self.again_button.handle_event(event)
        self.menu_button.handle_event(event)

    def update(self):
        if self.confetti:
            self.confetti.update()

    def draw(self, screen):
        game = self.game
        team, season = game.team, game.season
        draw_background(screen)
        self.panel.draw(screen)
        draw_text(screen, self.ending["title"], 64, theme.COLOR_TEXT_DARK, center=(640, 105))
        self.draw_badge(screen, 130, 105)
        self.draw_badge(screen, 1150, 105)
        draw_paragraph(screen, self.ending["text"], 28, theme.COLOR_TEXT_DARK, 80, 150, 1120)
        wins = sum(1 for result in season.results if result["won"])
        draw_text(screen, f"Matches won: {wins}/{len(season.results)}   Season score: {season.final_score}",
                  34, theme.COLOR_TEXT_DARK, topleft=(80, 235))

        # Report card chart: for each player, a grey bar (start of season) and a blue bar (now).
        draw_text(screen, "Player growth (average skill)", 32, theme.COLOR_TEXT_DARK, topleft=(80, 290))
        # With 8 players the rows must be closer together, or they run into the buttons.
        row_height = min(43, 270 // len(team.squad))
        for number, player in enumerate(team.squad):
            y = 335 + number * row_height
            draw_avatar(screen, 80, y - 3, min(34, row_height - 2), player.name, player.role)
            draw_text(screen, player.name, 26, theme.COLOR_TEXT_DARK, topleft=(122, y))
            start_width = int(500 * player.starting_average / 100)
            now_width = int(500 * player.average_skill() / 100)
            pygame.draw.rect(screen, (140, 130, 110), (330, y, start_width, 14))
            pygame.draw.rect(screen, theme.COLOR_BAR_FITNESS, (330, y + 16, now_width, 14))
            growth = player.average_skill() - player.starting_average
            draw_text(screen, f"{player.average_skill():.0f} ({growth:+.0f})", 24, theme.COLOR_TEXT_DARK,
                      topleft=(845, y + 4))
        draw_text(screen, "grey = start, blue = now", 22, theme.COLOR_TEXT_DARK, topleft=(930, 335))
        draw_text(screen, f"Morale {team.team_morale}", 26, theme.COLOR_TEXT_DARK, topleft=(930, 400))
        draw_text(screen, f"Fitness {team.team_fitness}", 26, theme.COLOR_TEXT_DARK, topleft=(930, 435))
        draw_text(screen, f"Budget ${team.team_budget}", 26, theme.COLOR_TEXT_DARK, topleft=(930, 470))
        self.again_button.draw(screen)
        self.menu_button.draw(screen)
        if self.confetti:
            self.confetti.draw(screen)

    def draw_badge(self, screen, x, y):
        """A trophy for the top endings (gold, silver, bronze), or fallen stumps for the sad ones."""
        colors = {"dynasty": (245, 190, 40), "champion": (245, 190, 40), "runner_up": (205, 210, 220),
                  "semifinal_exit": (200, 130, 70)}
        ending = self.game.season.ending
        if ending in colors:
            draw_trophy(screen, x, y, 60, colors[ending])
        else:
            draw_stumps(screen, x, y + 30, 70, knocked=True)
