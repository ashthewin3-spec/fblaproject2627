# states/prematch_state.py
# Before the match: see the opponent, set the batting order, pick bat or bowl first.

import pygame

from logic import season_flow
from logic.match_engine import Match
from ui import theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel, draw_heading
from ui.sprites import draw_avatar
from ui.text import draw_text


class PrematchState:
    def __init__(self, game):
        self.game = game
        self.info_panel = Panel(40, 100, 480, 480)
        self.order_panel = Panel(550, 100, 690, 480)

    def on_enter(self):
        team = self.game.team
        # Best 6 players (by average skill) play, ordered by batting. The rest go on the bench.
        # Healthy players come first, so a hurt player only plays if we have no one else.
        best_six = sorted(team.squad, key=lambda player: (player.is_injured, -player.average_skill()))[:6]
        bench = [player for player in team.squad if player not in best_six]
        team.batting_order = sorted(best_six, key=lambda player: -player.batting) + bench
        self.we_bat_first = True
        self.toss_button = Button(40, 610, 480, 70, "", self.toggle_bat_first, hotkey=pygame.K_b,
                              tooltip="Choose whether we bat or bowl first.")
        self.start_button = Button(550, 610, 690, 70, "Start Match", self.start_match, hotkey=pygame.K_RETURN,
                                  tooltip="Begin the match with the top 6 players.")
        self.up_buttons = [Button(1130, 163 + row * 50, 90, 40, "Up", lambda r=row: self.move_up(r),
                                  font_size=28, tooltip="Move this player earlier in the batting order.")
                           for row in range(1, len(team.squad))]
        self.update_labels()

    def update_labels(self):
        self.toss_button.label = "We BAT first  (B to change)" if self.we_bat_first else "We BOWL first  (B to change)"

    def toggle_bat_first(self):
        self.we_bat_first = not self.we_bat_first
        self.update_labels()

    def move_up(self, row):
        """Swap this player with the one above, so they bat earlier."""
        order = self.game.team.batting_order
        order[row - 1], order[row] = order[row], order[row - 1]

    def start_match(self):
        game = self.game
        game.current_match = Match(game.team, game.season.current_opponent(), game.team.batting_order,
                                   self.we_bat_first, game.season.home_bonus())
        game.change_state("match")

    def handle_event(self, event):
        for button in [self.toss_button, self.start_button] + self.up_buttons:
            button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        game = self.game
        season, opponent = game.season, game.season.current_opponent()
        draw_background(screen)
        draw_heading(screen, f"Week {season.week_index + 1}: {season.week_name()} vs {opponent.name}", 36, 40, 28)

        self.info_panel.draw(screen)
        draw_text(screen, "Scouting report", 36, theme.COLOR_TEXT_DARK, topleft=(70, 120))
        draw_text(screen, f"Rating: {opponent.team_rating}  (ours: {season_flow.team_strength(game.team)})",
                  32, theme.COLOR_TEXT_DARK, topleft=(70, 180))
        draw_text(screen, f"Danger: {season_flow.danger_label(game.team, opponent)}", 28,
                  theme.COLOR_TEXT_DARK, topleft=(70, 375))
        if season.opponent_scouted:
            draw_text(screen, f"Style: {opponent.strength}", 32, theme.COLOR_TEXT_DARK, topleft=(70, 230))
            draw_text(screen, f"Pitch: {opponent.pitch_type}", 32, theme.COLOR_TEXT_DARK, topleft=(70, 280))
            draw_text(screen, "Tip: use Pitch Plan!", 28, theme.COLOR_TEXT_DARK, topleft=(70, 340))
        else:
            draw_text(screen, "Style: unknown", 32, theme.COLOR_TEXT_DARK, topleft=(70, 230))
            draw_text(screen, "Pitch: unknown", 32, theme.COLOR_TEXT_DARK, topleft=(70, 280))
            draw_text(screen, "(Scout Opponent next time)", 24, theme.COLOR_TEXT_DARK, topleft=(70, 340))
        team = game.team
        draw_text(screen, f"Morale {team.team_morale}  Fitness {team.team_fitness}", 28,
                  theme.COLOR_TEXT_DARK, topleft=(70, 420))
        if team.team_fitness < 40:
            draw_text(screen, "Team is tired! Weaker play.", 26, theme.COLOR_TEXT_DARK, topleft=(70, 470))

        self.order_panel.draw(screen)
        draw_text(screen, "Top 6 play. Use Up to move players.", 34, theme.COLOR_TEXT_DARK, topleft=(575, 120))
        for number, player in enumerate(team.batting_order):
            y = 165 + number * 50
            status = " HURT" if player.is_injured else ""
            label = f"{number + 1}." if number < 6 else "Bench"
            draw_avatar(screen, 575, y - 2, 40, player.name, player.role)
            draw_text(screen, f"{label} {player.name}{status}", 28, theme.COLOR_TEXT_DARK, topleft=(628, y))
            draw_text(screen, f"{player.role}  bat {player.batting}  bowl {player.bowling}", 22,
                      theme.COLOR_TEXT_DARK, topleft=(628, y + 23))
        for button in self.up_buttons:
            button.draw(screen)
        self.toss_button.draw(screen)
        self.start_button.draw(screen)
