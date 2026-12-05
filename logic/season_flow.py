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


def team_strength(team):
    """Our team rating: the average skill of our best 6 players (the ones who play)."""
    best_six = sorted(team.squad, key=lambda player: -player.average_skill())[:6]
    return round(sum(player.average_skill() for player in best_six) / len(best_six))


def danger_label(team, opponent):
    """Tell the player how tough the opponent is compared with our team."""
    gap = opponent.team_rating - team_strength(team)
    if gap >= 8:
        return "Tough"
    if gap <= -8:
        return "Easy"
    return "Fair"


def explain_result(team, season, match):
    """Return up to 3 short lines saying WHY we won or lost, so the player can learn from it.
    Call this BEFORE record_match, because record_match changes morale and fitness."""
    won = match.we_won()
    reasons = []
    # Our own choices in the match come first, because they are what the player can change.
    if match.pitch_plan_hits:
        reasons.append(f"Pitch Plan worked {match.pitch_plan_hits} time(s) against their weakness.")
    if match.pitch_plan_misses and not won:
        reasons.append("Pitch Plan missed. Pick a bowler that suits the pitch.")
    if match.aggressive_overs >= 3 and not won:
        reasons.append(f"{match.aggressive_overs} aggressive overs cost wickets. Mix in Balanced.")
    if not match.powerplay_used and not won:
        reasons.append("You never used Powerplay. It is free once a match.")
    if team.team_morale >= 70:
        reasons.append(f"High morale ({team.team_morale}) lifted the team.")
    elif team.team_morale <= 30:
        reasons.append(f"Low morale ({team.team_morale}) hurt the team.")
    if team.team_fitness < 40:
        reasons.append(f"The team was tired (fitness {team.team_fitness}) and played worse.")
    if season.opponent_scouted:
        reasons.append("Scouting the opponent gave you an edge." if won else "You scouted them, but the dice were harsh.")
    elif not won:
        reasons.append("You did not scout them. Scouting shows their weak spot.")
    gap = season.current_opponent().team_rating - team_strength(team)
    if gap >= 8:
        reasons.append("They had a stronger team than ours." if not won else "You beat a stronger team!")
    elif gap <= -8 and not won:
        reasons.append("We were the stronger team, so train more and use better tactics.")
    margin = abs(match.our_runs() - match.their_runs())
    if won and margin >= 25:
        reasons.append(f"A big win by {margin} runs. Your team outplayed them.")
    if won and match.aggressive_overs >= 2:
        reasons.append("Aggressive batting scored fast. It is risky, so it paid off this time.")
    if margin <= 8:
        reasons.append(f"A close match, decided by only {margin} runs.")
    if not reasons:
        reasons.append("A balanced match. Your choices each over decided it.")
    return reasons[:3]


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
