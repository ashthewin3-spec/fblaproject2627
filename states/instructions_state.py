# states/instructions_state.py
# The How to Play screen: five pages that explain every rule. Prev and Next flip the pages.

import pygame

from ui import theme
from ui.background import draw_background
from ui.button import Button
from ui.panel import Panel
from ui.text import draw_paragraph, draw_text

# Each page is (heading, list of paragraphs). Add or edit text here to change the rules screen.
PAGES = [
    ("The Goal", [
        "You are head coach of a high school cricket team. Your goal is to win the state championship.",
        "Before the season, sign 2 players at the tryouts. Their fees come out of your budget ($500 to start).",
        "The season lasts 5 weeks. Weeks 1-3 are league matches: win 2 of 3 to reach the playoffs. "
        "Week 4 is the semifinal and week 5 is the state final. Lose a playoff match and your season ends.",
        "Each week you will: 1) train your team, 2) face a random event, 3) set your lineup, 4) play the match.",
    ]),
    ("Managing Your Team", [
        "Morale (0-100): if it hits 0 you are fired! High morale also helps in the last 2 overs of a match.",
        "Fitness (0-100): below 40 your team plays worse. Gym and Physio raise it, and matches tire the team.",
        "Budget ($0-1000): pays for recruits and training actions. Every win earns a $100 sponsor bonus.",
        "Each week you have 3 training points and every action uses 1: Net Practice, Gym, Team Bonding, "
        "Scout Opponent, Scout Talent, Fundraiser or Physio.",
        "A player can never train past their hidden potential. Scout Talent reveals it, or finds a bench player.",
    ]),
    ("Playing a Match", [
        "Each match has 2 innings of 5 overs (30 balls). A team is out after 5 wickets. The team with more runs wins.",
        "You make ONE choice per over. Batting: Defensive is safe, Balanced is steady, Aggressive scores fast but risks wickets.",
        "Bowling: pick a bowler (2 overs each, never twice in a row), then choose Attack, Contain or Pitch Plan.",
        "Pitch Plan works best when your bowler suits the pitch or the opponent's weakness. Scout the opponent to find out!",
        "Once per match you can use Powerplay (more boundaries for one over) and Timeout (a boost for 2 overs).",
    ]),
    ("Controls and Tips", [
        "Click any button with the mouse. Keys: 1, 2, 3 pick choices, Enter continues, P is Powerplay, T is Timeout, B picks bat or bowl first.",
        "ESC closes the game at any time. The two buttons in the top-right corner turn sound off and switch to big text. "
        "Hover over a button to see a tip.",
        "Tips: scout before big matches, use the Physio for injured players, and keep morale healthy.",
        "All teams, schools and players in this game are fictional.",
    ]),
    ("How We Built It", [
        "Language and tools: Python 3.12 and pygame-ce. We chose them because they are free, work on Mac and Windows, "
        "and are easy for beginners to read. PyInstaller packs the game into one app that runs offline.",
        "Design: every screen is its own file in states/, the rules are in logic/ with no drawing, and the data is in data/. "
        "All art is drawn with code and the 5 sounds are made by our own script, so there is nothing to license.",
        "Our evaluation: a tuning script plays whole seasons. A sensible player wins the title about 55% of the time "
        "and random clicking about 7%, so skill matters and the game can be won.",
        "Possible improvements: a pixel font, hit animations, more events and endings, and more playtesting "
        "with color-blind players.",
    ]),
]


class InstructionsState:
    def __init__(self, game):
        self.game = game
        self.page_number = 0
        self.panel = Panel(40, 60, 1200, 630)
        self.prev_button = Button(90, 625, 240, 55, "< Prev", self.go_prev, hotkey=pygame.K_LEFT,
                                  font_size=32, tooltip="Go to the previous page.")
        self.back_button = Button(520, 625, 240, 55, "Back", lambda: game.change_state("title"),
                                  hotkey=pygame.K_RETURN, font_size=32, tooltip="Return to the title screen.")
        self.next_button = Button(950, 625, 240, 55, "Next >", self.go_next, hotkey=pygame.K_RIGHT,
                                  font_size=32, tooltip="Go to the next page.")
        self.update_buttons()

    def on_enter(self):
        self.page_number = 0
        self.update_buttons()

    def go_prev(self):
        self.page_number = max(0, self.page_number - 1)
        self.update_buttons()

    def go_next(self):
        self.page_number = min(len(PAGES) - 1, self.page_number + 1)
        self.update_buttons()

    def update_buttons(self):
        """Grey out Prev on the first page and Next on the last page."""
        self.prev_button.is_enabled = self.page_number > 0
        self.next_button.is_enabled = self.page_number < len(PAGES) - 1

    def handle_event(self, event):
        for button in (self.prev_button, self.back_button, self.next_button):
            button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        draw_background(screen)
        self.panel.draw(screen)
        heading, paragraphs = PAGES[self.page_number]
        draw_text(screen, heading, 52, theme.COLOR_TEXT_DARK, center=(640, 112))
        y_position = 160
        for paragraph in paragraphs:
            y_position = draw_paragraph(screen, "- " + paragraph, 30, theme.COLOR_TEXT_DARK, 85, y_position, 1100) + 12
        draw_text(screen, f"Page {self.page_number + 1} of {len(PAGES)}", 24, theme.COLOR_TEXT_DARK, center=(640, 600))
        for button in (self.prev_button, self.back_button, self.next_button):
            button.draw(screen)
