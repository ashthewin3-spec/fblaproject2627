# states/weekly_menu_state.py
# The management screen: spend 3 training points on actions, then finish the week.

import pygame

from logic import training
from ui import theme
from ui.background import draw_background
from ui.bar import draw_stat_bar
from ui.button import Button
from ui.panel import Panel, draw_heading
from ui.sprites import draw_avatar
from ui.text import draw_paragraph, draw_text


class WeeklyMenuState:
    def __init__(self, game):
        self.game = game
        self.right_panel = Panel(450, 100, 790, 590)
        self.left_buttons = []
        self.mode = "main"           # "main", "pick_player" or "pick_skill"
        self.chosen_player = None
        self.mode_buttons = []       # buttons for the player/skill pick steps
        self.message = ""

    def on_enter(self):
        season = self.game.season
        self.mode = "main"
        self.message = f"Week {season.week_index + 1}: you have 3 training points."
        team = self.game.team

        def run(action):
            """Run a training action, show its message, and check for being fired."""
            worked, message = action()
            self.message = message
            if team.team_morale <= 0:
                self.game.end_season("fired")

        actions = [
            ("Net Practice (-5 fit)", self.start_net_practice),
            ("Gym Conditioning", lambda: run(lambda: training.gym_conditioning(team, season))),
            ("Team Bonding (-$50)", lambda: run(lambda: training.team_bonding(team, season))),
            ("Scout Opponent (-$100)", lambda: run(lambda: training.scout_opponent(team, season))),
            ("Scout Talent (-$200)", lambda: run(lambda: training.scout_talent(team, season))),
            ("Fundraiser (+$150)", lambda: run(lambda: training.fundraiser(team, season))),
            ("Physio / Rest (-$75)", lambda: run(lambda: training.physio_rest(team, season))),
        ]
        self.left_buttons = []
        action_tips = ['Raise one skill of one player by 5. Costs 5 fitness.', 'Fitness +10, morale -2.', 'Morale +10 for $50.', "Reveal this week's opponent style and pitch. $100.", "Reveal a player's potential, or find a bench player. $200.", 'Earn $150, but morale -3.', 'Heal injuries and gain 20 fitness. $75.']
        for number, (label, function) in enumerate(actions):
            self.left_buttons.append(Button(40, 110 + number * 62, 390, 54, label, function,
                                            hotkey=pygame.K_1 + number, font_size=28, tooltip=action_tips[number]))
        self.finish_button = Button(40, 600, 390, 70, "Finish Week >", lambda: self.game.change_state("event"), tooltip="Move on to this week's random event.",
                                    hotkey=pygame.K_RETURN)

    # ----- Net practice: pick a player, then a skill -----

    def start_net_practice(self):
        self.mode = "pick_player"
        self.message = "Who should practice?"
        self.mode_buttons = []
        for number, player in enumerate(self.game.team.squad):
            button = Button(470, 250 + number * 44, 740, 40, f"{player.name} ({player.role})",
                            lambda p=player: self.pick_player(p), font_size=28)
            # Grey out players who cannot learn anything more (every skill is at their potential).
            button.is_enabled = any(getattr(player, skill) < player.hidden_potential for skill in training.SKILL_NAMES)
            self.mode_buttons.append(button)
        self.mode_buttons.append(Button(470, 250 + len(self.game.team.squad) * 44, 300, 40, "Cancel", self.cancel_mode, font_size=28))

    def pick_player(self, player):
        self.chosen_player = player
        self.mode = "pick_skill"
        self.message = f"Which skill for {player.name}?"
        self.mode_buttons = []
        for number, skill in enumerate(training.SKILL_NAMES):
            button = Button(470, 250 + number * 60, 500, 52, skill.capitalize(),
                            lambda s=skill: self.pick_skill(s), hotkey=pygame.K_1 + number)
            # A skill that is already at the player's potential cannot grow, so grey it out.
            button.is_enabled = getattr(player, skill) < player.hidden_potential
            self.mode_buttons.append(button)
        self.mode_buttons.append(Button(470, 250 + 3 * 60, 300, 46, "Cancel", self.cancel_mode, font_size=28))

    def pick_skill(self, skill):
        worked, message = training.net_practice(self.game.team, self.game.season, self.chosen_player, skill)
        self.message = message
        self.mode = "main"

    def cancel_mode(self):
        self.mode = "main"
        self.message = "Cancelled."

    def handle_event(self, event):
        if self.mode == "main":
            for button in self.left_buttons + [self.finish_button]:
                button.handle_event(event)
        else:
            for button in list(self.mode_buttons):
                button.handle_event(event)

    def update(self):
        pass

    def draw(self, screen):
        team, season = self.game.team, self.game.season
        opponent = season.current_opponent()
        draw_background(screen)
        title = f"Week {season.week_index + 1}: {season.week_name()} vs {opponent.name}"
        draw_heading(screen, title, 36, 40, 28)
        draw_text(screen, f"Training points: {season.training_points}", 32, theme.COLOR_TEXT, topleft=(40, 556))
        for button in self.left_buttons + [self.finish_button]:
            button.is_enabled = self.mode == "main"
            button.draw(screen)

        self.right_panel.draw(screen)
        draw_stat_bar(screen, 470, 115, 230, "Morale", team.team_morale, 100, theme.COLOR_BAR_MORALE)
        draw_stat_bar(screen, 725, 115, 230, "Fitness", team.team_fitness, 100, theme.COLOR_BAR_FITNESS)
        draw_stat_bar(screen, 980, 115, 230, "Budget $", team.team_budget, 1000, theme.COLOR_BAR_BUDGET)
        draw_paragraph(screen, self.message, 28, theme.COLOR_TEXT_DARK, 470, 190, 740)

        if self.mode == "main":
            self.draw_squad_table(screen)
        else:
            for button in self.mode_buttons:
                button.draw(screen)

    def draw_squad_table(self, screen):
        """A table of every player: skills, form, injury and (if scouted) potential."""
        draw_text(screen, "Name", 24, theme.COLOR_TEXT_DARK, topleft=(470, 245))
        for label, x in [("Bat", 740), ("Bowl", 800), ("Field", 870), ("Pot", 950), ("Form", 1000), ("Status", 1120)]:
            draw_text(screen, label, 24, theme.COLOR_TEXT_DARK, topleft=(x, 245))
        for number, player in enumerate(self.game.team.squad):
            y = 285 + number * 48
            draw_avatar(screen, 470, y - 4, 42, player.name, player.role)
            draw_text(screen, player.name, 28, theme.COLOR_TEXT_DARK, topleft=(522, y))
            draw_text(screen, player.role, 22, theme.COLOR_TEXT_DARK, topleft=(522, y + 23))
            potential = str(player.hidden_potential) if player.is_potential_revealed else "??"
            for value, x in [(player.batting, 740), (player.bowling, 800), (player.fielding, 870),
                             (potential, 950), (player.form, 1000), ("HURT" if player.is_injured else "ok", 1120)]:
                draw_text(screen, str(value), 28, theme.COLOR_TEXT_DARK, topleft=(x, y))
