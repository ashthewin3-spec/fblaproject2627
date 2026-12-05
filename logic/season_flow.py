# logic/season_flow.py
# The season rules: what happens after a match, when the season ends, and the final score.

import random

from game_state import update_forms

WIN_MORALE = 8
LOSS_MORALE = -8
MATCH_FITNESS_COST = 8
WIN_SPONSOR_BONUS = 100
WEEKLY_REST_FITNESS = 10

ENDING_BONUS = {"dynasty": 600, "champion": 500, "runner_up": 250, "semifinal_exit": 100,
                "missed_playoffs": 0, "fired": 0}


def record_match(team, season, match):
    """Save the match result and change morale, fitness and money. Returns lines of text to show."""
    won = match.we_won()
    season.results.append({"opponent": season.current_opponent().name, "won": won,
                           "our_runs": match.our_runs(), "their_runs": match.their_runs()})
    team.change_fitness(-MATCH_FITNESS_COST)
    if won:
        team.change_morale(WIN_MORALE)
        team.change_budget(WIN_SPONSOR_BONUS)
        return ["Morale +8, fitness -8.", f"Sponsor bonus: +${WIN_SPONSOR_BONUS}!"]
    team.change_morale(LOSS_MORALE)
    return ["Morale -8, fitness -8."]


def ending_after_match(team, season):
    """Return an ending key if the season is over now, or None if there is another week to play."""
    if team.team_morale <= 0:
        return "fired"
    last_won = season.results[-1]["won"]
    week = season.week_index
    if week == 2 and season.league_wins() < 2:
        return "missed_playoffs"
    if week == 3 and not last_won:
        return "semifinal_exit"
    if week == 4:
        if not last_won:
            return "runner_up"
        return "dynasty" if team.team_morale > 80 and team.team_budget > 500 else "champion"
    return None


def final_score(team, season, ending):
    """Season score: 100 per win, plus morale, fitness, budget, and a bonus for the ending."""
    wins = sum(1 for result in season.results if result["won"])
    return wins * 100 + team.team_morale + team.team_fitness + team.team_budget // 10 + ENDING_BONUS[ending]


def start_next_week(team, season, rng=random):
    """Move to the next week: new training points, a little rest, new player forms."""
    season.week_index += 1
    season.training_points = 3
    season.opponent_scouted = False
    team.change_fitness(WEEKLY_REST_FITNESS)
    update_forms(team, rng)
