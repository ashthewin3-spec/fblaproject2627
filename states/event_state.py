# states/event_state.py
# One random event per week. The player picks a choice, then sees what happened.

import pygame

from logic import events
from ui import theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel
from ui.text import draw_paragraph, draw_text


class EventState:
    def __init__(self, game):
        self.game = game
        self.panel = Panel(140, 80, 1000, 600)

    def on_enter(self):
        """Pick a new event and build one button per choice."""
        self.event = events.pick_event(self.game.season)
        self.result_text = None
        self.choice_buttons = []
        for number, choice in enumerate(self.event["choices"]):
            label = f"{number + 1}. {choice['label']}" + ("  (risky)" if "risk" in choice else "")
            button = Button(200, 330 + number * 85, 880, 70, label,
                            lambda c=choice: self.choose(c), hotkey=pygame.K_1 + number, font_size=32)
            button.is_enabled = events.can_afford(self.game.team, choice)
            self.choice_buttons.append(button)
        self.continue_button = Button(480, 560, 320, 70, "Continue", self.continue_to_match, hotkey=pygame.K_RETURN)

    def choose(self, choice):
        self.result_text = events.apply_choice(self.game.team, self.game.season, choice)

    def continue_to_match(self):
        if self.game.team.team_morale <= 0:
            self.game.end_season("fired")
        else:
            self.game.change_state("prematch")

    def handle_event(self, event):
        if self.result_text is None:
            for button in self.choice_buttons:
                button.handle_event(event)
        else:
            self.continue_button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        draw_background(screen)
        self.panel.draw(screen)
        draw_text(screen, self.event["title"], 52, theme.COLOR_TEXT_DARK, center=(640, 135))
        draw_paragraph(screen, self.event["text"], 32, theme.COLOR_TEXT_DARK, 190, 190, 900)
        if self.result_text is None:
            for button in self.choice_buttons:
                button.draw(screen)
        else:
            draw_text(screen, "What happened:", 36, theme.COLOR_TEXT_DARK, topleft=(190, 340))
            draw_paragraph(screen, self.result_text, 32, theme.COLOR_TEXT_DARK, 190, 390, 900)
            self.continue_button.draw(screen)
