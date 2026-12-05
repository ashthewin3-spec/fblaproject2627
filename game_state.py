# game_state.py
# The main "things" in our game, as classes.
# A class is a blueprint. Player is the blueprint for every player,
# and we make one real Player from it for each person on the team.

import random

from data.opponents_data import OPPONENTS_DATA
from data.players_data import CORE_PLAYERS_DATA


def clamp(value, lowest, highest):
    """Keep a number between lowest and highest.
    Why: morale can never go below 0 or above 100, and so on."""
    return max(lowest, min(highest, value))


class Player:
    def __init__(self, name, role, batting, bowling, fielding, hidden_potential):
        self.name = name
        self.role = role
        self.batting = batting      # 1-100
        self.bowling = bowling      # 1-100
        self.fielding = fielding    # 1-100
        self.form = "normal"        # "cold", "normal" or "hot"
        self.hidden_potential = hidden_potential  # how good they could become
        self.is_potential_revealed = False        # true after we scout them
        self.is_injured = False                   # injured players play worse until the physio fixes them
        # Remember the starting average so the season report can show how much the player grew.
        self.starting_average = (batting + bowling + fielding) / 3

    def average_skill(self):
        """The average of batting, bowling and fielding."""
        return (self.batting + self.bowling + self.fielding) / 3


class Opponent:
    def __init__(self, name, team_rating, strength, pitch_type):
        self.name = name
        self.team_rating = team_rating  # overall strength, higher is harder
        self.strength = strength        # for example "bat-heavy" or "spin-weak"
        self.pitch_type = pitch_type    # "spin-friendly", "pace-friendly" or "flat"


class Team:
    def __init__(self):
        self.team_morale = 60     # 0-100. At 0 the coach is fired.
        self.team_fitness = 80    # 0-100. Below 40 hurts match performance.
        self.team_budget = 500    # dollars, 0-1000
        self.season_score = 0
        # The squad starts with the 4 core players. Recruits join in Phase 5.
        self.squad = [Player(**player_data) for player_data in CORE_PLAYERS_DATA]
        self.batting_order = list(self.squad)  # who bats first, second... (set on the pre-match screen)

    def change_morale(self, amount):
        """Add (or subtract, if negative) morale, staying between 0 and 100."""
        self.team_morale = clamp(self.team_morale + amount, 0, 100)

    def change_fitness(self, amount):
        """Same idea for fitness."""
        self.team_fitness = clamp(self.team_fitness + amount, 0, 100)

    def change_budget(self, amount):
        """Same idea for money, staying between $0 and $1000."""
        self.team_budget = clamp(self.team_budget + amount, 0, 1000)


def make_opponents():
    """Build the list of the five opponents, in the order we play them."""
    return [Opponent(**opponent_data) for opponent_data in OPPONENTS_DATA]


# The week names, in order. Weeks 1-3 are league matches, then the playoffs.
WEEK_NAMES = ["League", "League", "League", "Semifinal", "State Final"]


class Season:
    """Keeps track of where we are in the five-week season."""

    def __init__(self, opponents):
        self.opponents = opponents
        self.week_index = 0           # 0 to 4 (week 1 to week 5)
        self.training_points = 3      # actions left this week
        self.opponent_scouted = False # did we scout this week's opponent?
        self.used_event_ids = []      # events already shown, so none repeat
        self.results = []             # one dict per finished match
        self.ending = None            # the ending key once the season is over
        self.final_score = 0

    def current_opponent(self):
        return self.opponents[self.week_index]

    def week_name(self):
        return WEEK_NAMES[self.week_index]

    def league_wins(self):
        """How many of the first three (league) matches we won."""
        return sum(1 for result in self.results[:3] if result["won"])

    def home_bonus(self):
        """A small bonus in the playoffs for a good league record (0, 2 or 4 rating points)."""
        if self.week_index < 3:
            return 0
        return max(0, self.league_wins() - 1) * 2


def update_forms(team, rng=random):
    """Give every player a new form for the week.
    Higher team morale makes "hot" form more likely and "cold" less likely."""
    hot_chance = 0.1 + team.team_morale / 400
    cold_chance = 0.3 - team.team_morale / 400
    for player in team.squad:
        roll = rng.random()
        if roll < hot_chance:
            player.form = "hot"
        elif roll < hot_chance + cold_chance:
            player.form = "cold"
        else:
            player.form = "normal"
