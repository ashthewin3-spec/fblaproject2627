# logic/recruiting.py
# Preseason tryouts: pick 2 of 5 candidates without going over budget.

from data.recruits_data import TRYOUT_CANDIDATES_DATA
from game_state import Player

RECRUITS_TO_SIGN = 2


def make_candidates():
    """Build the five candidates. Each is a dict with a Player and a signing cost."""
    candidates = []
    for data in TRYOUT_CANDIDATES_DATA:
        player_data = {key: value for key, value in data.items() if key != "cost"}
        candidates.append({"player": Player(**player_data), "cost": data["cost"]})
    return candidates


def total_cost(selected_candidates):
    """Add up the signing fees of the chosen candidates."""
    return sum(candidate["cost"] for candidate in selected_candidates)


def can_sign(team, selected_candidates):
    """True only if exactly 2 are chosen and we can afford them."""
    return len(selected_candidates) == RECRUITS_TO_SIGN and total_cost(selected_candidates) <= team.team_budget


def sign_recruits(team, selected_candidates):
    """Add the chosen players to the squad and pay their fees."""
    team.change_budget(-total_cost(selected_candidates))
    for candidate in selected_candidates:
        team.squad.append(candidate["player"])
    team.batting_order = list(team.squad)
