# states/match_state.py
# The match screen. You make ONE choice per over; the engine plays the 6 balls.

import pygame

from ui import sound, theme
from ui.background import draw_background
from ui.button import Button
from ui.field import draw_field
from ui.panel import Panel
from ui.text import draw_text

LOG_LINES_SHOWN = 9
REVEAL_DELAY_MS = 320   # time between commentary lines after an over


class MatchState:
    def __init__(self, game):
        self.game = game
        self.score_panel = Panel(40, 56, 1200, 96)
        self.field_rect = pygame.Rect(40, 170, 560, 320)
        self.log_panel = Panel(620, 170, 620, 320)
        self.controls_panel = Panel(40, 510, 1200, 190)

    def on_enter(self):
        self.match = self.game.current_match
        self.selected_bowler = None
        self.revealed = len(self.match.log)       # how many log lines are visible so far
        self.last_reveal_time = 0
        self.score_snapshot = self.take_snapshot()  # the scoreboard shown while lines reveal
        self.finish_button = Button(480, 580, 320, 70, "See Result", lambda: self.game.change_state("result"),
                                    hotkey=pygame.K_RETURN)
        self.refresh_controls()

    def refresh_controls(self):
        """Rebuild the buttons for the current situation (batting or bowling)."""
        match = self.match
        self.buttons = []
        self.hint = ""
        if match.is_over:
            return
        if match.us_batting:
            self.hint = "We are BATTING. Pick a style for this over."
            shot_tips = ["Safe: few runs and few wickets.", "A steady mix of runs and risk.", "Fast runs, but more wickets."]
            for number, (shot, label) in enumerate([("defensive", "1 Defensive"), ("balanced", "2 Balanced"),
                                                    ("aggressive", "3 Aggressive")]):
                self.buttons.append(Button(70 + number * 230, 560, 215, 60, label, lambda s=shot: self.play(s),
                                           hotkey=pygame.K_1 + number, font_size=30, tooltip=shot_tips[number]))
            self.powerplay_button = Button(780, 560, 215, 60,
                                           "Powerplay ON" if match.powerplay_requested else "Powerplay",
                                           match.request_powerplay, hotkey=pygame.K_p, font_size=26,
                                           tooltip="More boundaries for one over. Once per match.")
            self.powerplay_button.is_enabled = match.can_use_powerplay()
            self.buttons.append(self.powerplay_button)
        else:
            self.hint = "We are BOWLING. Pick a bowler, then an approach."
            bowlers = match.eligible_bowlers()
            if self.selected_bowler not in bowlers:
                self.selected_bowler = max(bowlers, key=lambda player: player.bowling)
            for number, player in enumerate(match.players):
                button = Button(70 + number * 190, 540, 180, 44,
                                f"{player.name.split()[0]} {2 - match.overs_bowled[player.name]}",
                                lambda p=player: self.pick_bowler(p), font_size=24,
                                tooltip="Pick this bowler. The number is overs left.")
                button.is_enabled = player in bowlers
                self.buttons.append(button)
            approach_tips = ["More wickets, but more boundaries.", "Fewer runs and fewer wickets.",
                             "Strong if your bowler suits the pitch or the opponent."]
            for number, (approach, label) in enumerate([("attack", "1 Attack"), ("contain", "2 Contain"),
                                                        ("pitch_plan", "3 Pitch Plan")]):
                self.buttons.append(Button(70 + number * 230, 625, 215, 55, label, lambda a=approach: self.play(a),
                                           hotkey=pygame.K_1 + number, font_size=30, tooltip=approach_tips[number]))
        self.timeout_button = Button(1010, 560 if match.us_batting else 625, 215, 55,
                                     "Timeout ON" if match.timeout_requested else "Timeout",
                                     match.request_timeout, hotkey=pygame.K_t, font_size=26,
                                     tooltip="Boost the team for 2 overs. Once per match.")
        self.timeout_button.is_enabled = match.can_use_timeout()
        self.buttons.append(self.timeout_button)

    def pick_bowler(self, player):
        self.selected_bowler = player
        self.refresh_controls()

    def play(self, choice):
        """Play one over with the player's choice, then update sounds and buttons."""
        match = self.match
        self.score_snapshot = self.take_snapshot()   # keep the old score on screen while lines reveal
        results = match.play_over(choice, self.selected_bowler if not match.us_batting else None)
        if "6" in results:
            sound.play("crowd")
        if "6" in results or "4" in results or "wicket" in results:
            sound.play("bat_hit")
        self.refresh_controls()

    def take_snapshot(self):
        """Copy the scoreboard numbers, so we can show the OLD score while commentary reveals."""
        match = self.match
        return {"innings": match.innings, "batting": match.us_batting, "runs": match.current_runs(),
                "wickets": match.current_wickets(), "overs": match.overs_text(),
                "target": match.target, "balls_left": 30 - match.balls[1]}

    def is_revealing(self):
        """True while commentary lines are still appearing one by one."""
        return self.revealed < len(self.match.log)

    def handle_event(self, event):
        if self.is_revealing():
            # Enter or Space skips the reveal.
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.revealed = len(self.match.log)
            return
        if self.match.is_over:
            self.finish_button.handle_event(event)
            return
        for button in list(self.buttons):
            button.handle_event(event)
        # Refresh labels (like "Powerplay ON") right after a click.
        if event.type in (pygame.MOUSEBUTTONUP, pygame.KEYDOWN) and not self.match.is_over:
            self.refresh_controls()

    def update(self):
        """Show one more commentary line every 0.3 seconds until all are visible."""
        now = pygame.time.get_ticks()
        if self.is_revealing() and now - self.last_reveal_time > REVEAL_DELAY_MS:
            self.revealed += 1
            self.last_reveal_time = now

    def draw(self, screen):
        match = self.match
        draw_background(screen)
        self.draw_scoreboard(screen)
        now = pygame.time.get_ticks()
        ball_progress = None
        if self.is_revealing():   # the ball flies down the pitch once per commentary line
            ball_progress = min(1.0, (now - self.last_reveal_time) / REVEAL_DELAY_MS)
        draw_field(screen, self.field_rect, match.us_batting, self.current_batter(), self.current_bowler(), ball_progress)
        self.draw_callout(screen)

        self.log_panel.draw(screen)
        for number, line in enumerate(match.log[:self.revealed][-LOG_LINES_SHOWN:]):
            draw_text(screen, line, 26, theme.COLOR_TEXT_DARK, topleft=(640, 185 + number * 33))

        self.controls_panel.draw(screen)
        if self.is_revealing():
            draw_text(screen, "(Enter to skip)", 26, theme.COLOR_TEXT_DARK, center=(640, 600))
            return
        if match.is_over:
            result = "YOU WIN!" if match.we_won() else "YOU LOSE"
            draw_text(screen, f"Match over: {result}", 44, theme.COLOR_TEXT_DARK, center=(640, 545))
            self.finish_button.draw(screen)
            return
        draw_text(screen, self.hint, 28, theme.COLOR_TEXT_DARK, topleft=(70, 520))
        for button in self.buttons:
            button.draw(screen)

    def current_batter(self):
        """(name, role) of the batter at the crease right now."""
        match = self.match
        if match.us_batting:
            player = match.batting_order[min(match.current_wickets(), len(match.batting_order) - 1)]
            return player.name, player.role
        return f"Their batter {match.current_wickets() + 1}", ""

    def current_bowler(self):
        """(name, role) of the bowler."""
        if self.match.us_batting or self.selected_bowler is None:
            return "Their bowler", ""
        return self.selected_bowler.name, self.selected_bowler.role

    def draw_callout(self, screen):
        """Flash a big word on the field for fours, sixes and wickets."""
        if not self.is_revealing() or self.revealed == 0:
            return
        line = self.match.log[self.revealed - 1]
        word = next((text for start, text in (("FOUR", "FOUR!"), ("SIX", "SIX!"), ("OUT", "OUT!"),
                                              ("WICKET", "WICKET!"), ("BOWLED", "BOWLED!")) if line.startswith(start)), None)
        if word:
            draw_text(screen, word, 64, theme.COLOR_HIGHLIGHT, center=(self.field_rect.centerx, self.field_rect.top + 60))

    def draw_scoreboard(self, screen):
        match = self.match
        snap = self.score_snapshot if self.is_revealing() else self.take_snapshot()
        self.score_panel.draw(screen)
        side = "BATTING" if snap["batting"] else "BOWLING"
        draw_text(screen, f"Innings {snap['innings']}: We are {side} vs {match.opponent.name}", 30,
                  theme.COLOR_TEXT_DARK, topleft=(65, 72))
        draw_text(screen, f"Score {snap['runs']}/{snap['wickets']}   Overs {snap['overs']}/5",
                  38, theme.COLOR_TEXT_DARK, topleft=(65, 108))
        if snap["target"] is not None and not (match.is_over and not self.is_revealing()):
            needed = snap["target"] - snap["runs"]
            text = f"Target {snap['target']}: need {needed} from {snap['balls_left']} balls"
            draw_text(screen, text, 30, theme.COLOR_TEXT_DARK, topleft=(700, 108))
