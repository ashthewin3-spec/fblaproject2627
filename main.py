# main.py
# This is the file you run: `python main.py`
# It opens the window and runs the game loop. The loop repeats until we quit.

import sys

import pygame

import settings
from game_state import Season, Team, make_opponents
from states.event_state import EventState
from states.instructions_state import InstructionsState
from states.match_state import MatchState
from states.prematch_state import PrematchState
from states.recruit_state import RecruitState
from states.result_state import ResultState
from states.season_end_state import SeasonEndState
from states.title_state import TitleState
from states.weekly_menu_state import WeeklyMenuState
from ui import options, sound, tooltip
from ui.button import Button


class Game:
    """Holds the window, the team, the season, and knows which screen ("state") is showing."""

    def __init__(self):
        # Start pygame and make the window.
        pygame.init()
        sound.init_sound()
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.display.set_caption(settings.WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.is_running = True

        self.team = None            # made by new_game()
        self.season = None
        self.current_match = None
        self.new_game()

        # Every screen lives in this dictionary under a short name.
        self.states = {
            "title": TitleState(self),
            "instructions": InstructionsState(self),
            "recruit": RecruitState(self),
            "weekly_menu": WeeklyMenuState(self),
            "event": EventState(self),
            "prematch": PrematchState(self),
            "match": MatchState(self),
            "result": ResultState(self),
            "season_end": SeasonEndState(self),
        }
        self.current_state = self.states["title"]

        # Two small buttons in the top-right corner of EVERY screen: sound and text size.
        self.sound_button = Button(975, 8, 145, 36, "", self.toggle_sound, font_size=24, tooltip="Turn sound on or off.")
        self.text_button = Button(1125, 8, 145, 36, "", options.toggle_large_text, font_size=24,
                                  tooltip="Switch between standard and big text.")

    def new_game(self):
        """Start a fresh season with a new team."""
        self.team = Team()
        self.season = Season(make_opponents())
        self.current_match = None

    def toggle_sound(self):
        options.toggle_mute()

    def change_state(self, state_name):
        """Switch to another screen. If the screen has an on_enter(), run it first."""
        state = self.states[state_name]
        if hasattr(state, "on_enter"):
            state.on_enter()
        self.current_state = state

    def end_season(self, ending_key):
        """Finish the season with one of the six endings."""
        self.season.ending = ending_key
        self.change_state("season_end")

    def quit_game(self):
        """Ask the main loop to stop. The Quit button calls this."""
        self.is_running = False

    def run(self):
        while self.is_running:
            # 1. Look at everything the player did since the last frame.
            for event in pygame.event.get():
                # Closing the window with the X button quits.
                if event.type == pygame.QUIT:
                    self.quit_game()
                # ESC quits instantly. The check is here in the main loop,
                # so it works on every screen (hard rule #2).
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.quit_game()
                else:
                    self.sound_button.handle_event(event)
                    self.text_button.handle_event(event)
                    # Anything else goes to the current screen to handle.
                    self.current_state.handle_event(event)

            # 2. Let the screen update, then 3. paint it.
            self.current_state.update()
            self.current_state.draw(self.screen)
            self.sound_button.label = "Sound OFF" if options.is_muted else "Sound ON"
            self.text_button.label = "Text: Big" if options.text_scale > 1 else "Text: Std"
            self.sound_button.draw(self.screen)
            self.text_button.draw(self.screen)
            tooltip.draw(self.screen)   # always last, so tips sit on top of everything
            pygame.display.flip()  # show the finished frame

            # Wait so we run at about 60 frames per second.
            self.clock.tick(settings.FRAMES_PER_SECOND)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
