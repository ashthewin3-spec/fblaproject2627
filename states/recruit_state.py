# states/recruit_state.py
# Preseason tryouts: pick 2 of 5 candidates. Their signing fees come out of the budget.

import pygame

from logic import recruiting
from ui import theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel, draw_heading
from ui.sprites import draw_avatar
from ui.text import draw_text

CARD_WIDTH = 230
CARD_GAP = 10


class RecruitState:
    def __init__(self, game):
        self.game = game

    def on_enter(self):
        """Called each time this screen opens: make fresh candidates and buttons."""
        self.candidates = recruiting.make_candidates()
        self.selected = []   # the candidates the player ticked
        self.cards = []      # (panel, select button) for each candidate
        for number, candidate in enumerate(self.candidates):
            x = 40 + number * (CARD_WIDTH + CARD_GAP)
            panel = Panel(x, 105, CARD_WIDTH, 400)
            button = Button(x + 20, 440, CARD_WIDTH - 40, 50, "Select",
                            lambda c=candidate: self.toggle(c), hotkey=pygame.K_1 + number, font_size=28,
                            tooltip="Pick this player. The fee comes from your budget.")
            self.cards.append((panel, button))
        self.sign_button = Button(480, 610, 320, 60, "Sign Players", self.sign, hotkey=pygame.K_RETURN,
                                  tooltip="Sign the 2 chosen players.")
        self.update_buttons()

    def toggle(self, candidate):
        """Tick or un-tick a candidate (never more than 2)."""
        if candidate in self.selected:
            self.selected.remove(candidate)
        elif len(self.selected) < recruiting.RECRUITS_TO_SIGN:
            self.selected.append(candidate)
        self.update_buttons()

    def update_buttons(self):
        """Refresh button words, and only allow signing when the choice is valid."""
        for candidate, (panel, button) in zip(self.candidates, self.cards):
            button.label = "Selected" if candidate in self.selected else "Select"
        self.sign_button.is_enabled = recruiting.can_sign(self.game.team, self.selected)

    def sign(self):
        recruiting.sign_recruits(self.game.team, self.selected)
        self.game.change_state("weekly_menu")

    def handle_event(self, event):
        for panel, button in self.cards:
            button.handle_event(event)
        self.sign_button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        team = self.game.team
        draw_background(screen)
        draw_heading(screen, "Preseason Tryouts: pick 2 players", 40, 40, 28)
        for candidate, (panel, button) in zip(self.candidates, self.cards):
            panel.draw(screen)
            if candidate in self.selected:   # gold outline on chosen cards
                pygame.draw.rect(screen, theme.COLOR_HIGHLIGHT, panel.rect, width=8)
            player = candidate["player"]
            x = panel.rect.x + 15
            draw_avatar(screen, panel.rect.centerx - 32, 122, 64, player.name, player.role)
            draw_text(screen, player.name, 28, theme.COLOR_TEXT_DARK, center=(panel.rect.centerx, 205))
            draw_text(screen, player.role, 24, theme.COLOR_TEXT_DARK, center=(panel.rect.centerx, 233))
            draw_text(screen, f"Batting:  {player.batting}", 28, theme.COLOR_TEXT_DARK, topleft=(x, 262))
            draw_text(screen, f"Bowling:  {player.bowling}", 28, theme.COLOR_TEXT_DARK, topleft=(x, 292))
            draw_text(screen, f"Fielding: {player.fielding}", 28, theme.COLOR_TEXT_DARK, topleft=(x, 322))
            draw_text(screen, "Potential: ???", 28, theme.COLOR_TEXT_DARK, topleft=(x, 358))
            draw_text(screen, f"Fee: ${candidate['cost']}", 32, theme.COLOR_TEXT_DARK, topleft=(x, 388))
            button.draw(screen)
        cost = recruiting.total_cost(self.selected)
        status = f"Budget ${team.team_budget}   Cost ${cost}   Left ${team.team_budget - cost}"
        draw_text(screen, status, 32, theme.COLOR_TEXT, center=(640, 540))
        hint = "Choose exactly 2 players you can afford." if not self.sign_button.is_enabled else "Ready to sign!"
        draw_text(screen, hint, 28, theme.COLOR_TEXT, center=(640, 580))
        self.sign_button.draw(screen)
