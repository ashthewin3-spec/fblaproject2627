# tools/simulate.py
# Plays many whole seasons with NO screen, to check the game is fair.
# Run from the project folder: python tools/simulate.py   (or: python tools/simulate.py 2000)
#
# Two kinds of players are tested:
#   "sensible" -- trains smartly, picks safe event choices, uses the match tactics well
#   "random"   -- clicks anything (this should rarely win the championship)
# Goal: sensible wins the title about 55% of the time, random about 10%.

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from game_state import Season, Team, make_opponents, update_forms
from logic import events, recruiting, season_flow, training
from logic.match_engine import Match, TOTAL_BALLS


def pick_recruits(candidates, is_sensible, rng):
    """Choose 2 candidates. Sensible players take the highest potential they can afford."""
    if is_sensible:
        ranked = sorted(candidates, key=lambda c: -c["player"].hidden_potential)
        return ranked[:2]
    return rng.sample(candidates, 2)


def weekly_actions(team, season, is_sensible, rng):
    """Spend the 3 training points."""
    for _ in range(3):
        if not is_sensible:
            action = rng.choice(["net", "gym", "bond", "scout", "talent", "fund", "physio"])
        elif team.team_fitness < 55:
            action = "gym" if team.team_fitness < 45 or team.team_budget < 75 else "physio"
        elif team.team_morale < 55:
            action = "bond" if team.team_budget >= 50 else "fund"
        elif team.team_budget < 100:
            action = "fund"
        elif not season.opponent_scouted and team.team_budget >= 300 and season.week_index >= 2:
            action = "scout"
        else:
            action = "net"

        if action == "net":
            player = rng.choice(team.squad) if not is_sensible else max(team.squad, key=lambda p: max(p.batting, p.bowling))
            # Sensible: train the player's best skill. Random: any skill.
            skill = rng.choice(training.SKILL_NAMES) if not is_sensible else (
                "batting" if player.batting >= player.bowling else "bowling")
            training.net_practice(team, season, player, skill)
        elif action == "gym":
            training.gym_conditioning(team, season)
        elif action == "bond":
            training.team_bonding(team, season)
        elif action == "scout":
            training.scout_opponent(team, season)
        elif action == "talent":
            training.scout_talent(team, season, rng)
        elif action == "fund":
            training.fundraiser(team, season)
        else:
            training.physio_rest(team, season)


def choose_event_option(team, season, event, is_sensible, rng):
    """Pick an affordable choice. Sensible players avoid risk and pick the best morale/fitness gain."""
    options = [choice for choice in event["choices"] if events.can_afford(team, choice)]
    if not is_sensible:
        return rng.choice(options)

    def score(choice):
        if "risk" in choice:
            return -1000 + 0  # skip risky choices unless nothing else
        effects = choice["effects"]
        return effects.get("morale", 0) + effects.get("fitness", 0) * 0.5 + effects.get("budget", 0) / 25 + effects.get("tp", 0) * 4

    return max(options, key=score)


def play_match(team, season, is_sensible, rng):
    opponent = season.current_opponent()
    order = sorted(team.squad, key=lambda p: -p.average_skill())[:6]
    order = sorted(order, key=lambda p: -p.batting) if is_sensible else rng.sample(order, 6)
    we_bat_first = False if is_sensible else rng.random() < 0.5
    match = Match(team, opponent, order, we_bat_first, season.home_bonus(), rng)

    while not match.is_over:
        over_number = match.current_over_number()
        if match.us_batting:
            if not is_sensible:
                match.play_over(rng.choice(["defensive", "balanced", "aggressive"]))
                continue
            if over_number == 3 and match.can_use_powerplay():
                match.request_powerplay()
            if over_number == 2 and match.can_use_timeout():
                match.request_timeout()
            needed_per_over = 99
            if match.target is not None:
                needed_per_over = (match.target - match.current_runs()) / max(1, (TOTAL_BALLS - match.balls[1]) / 6)
            if needed_per_over > 9:
                shot = "aggressive"
            elif needed_per_over < 5 or match.current_wickets() >= 4:
                shot = "defensive"
            else:
                shot = "balanced"
            match.play_over(shot)
        else:
            candidates = match.eligible_bowlers()
            if not is_sensible:
                match.play_over(rng.choice(["attack", "contain", "pitch_plan"]), rng.choice(candidates))
                continue
            bowler = max(candidates, key=lambda p: p.bowling)
            approach = "pitch_plan" if season.opponent_scouted else "attack"
            match.play_over(approach, bowler)
    return match


def play_season(is_sensible, rng):
    """Play one whole season. Returns (ending_key, matches_won, matches_played)."""
    team = Team()
    season = Season(make_opponents())
    recruiting.sign_recruits(team, pick_recruits(recruiting.make_candidates(), is_sensible, rng))
    update_forms(team, rng)
    while True:
        weekly_actions(team, season, is_sensible, rng)
        event = events.pick_event(season, rng)
        events.apply_choice(team, season, choose_event_option(team, season, event, is_sensible, rng), rng)
        if team.team_morale <= 0:
            return "fired", sum(r["won"] for r in season.results), len(season.results)
        match = play_match(team, season, is_sensible, rng)
        season_flow.record_match(team, season, match)
        ending = season_flow.ending_after_match(team, season)
        if ending:
            return ending, sum(r["won"] for r in season.results), len(season.results)
        season_flow.start_next_week(team, season, rng)


def run(label, is_sensible, seasons):
    rng = random.Random(2026)
    endings = {}
    wins = played = 0
    for _ in range(seasons):
        ending, won, total = play_season(is_sensible, rng)
        endings[ending] = endings.get(ending, 0) + 1
        wins += won
        played += total
    champions = endings.get("champion", 0) + endings.get("dynasty", 0)
    playoffs = seasons - endings.get("missed_playoffs", 0) - endings.get("fired", 0)
    print(f"{label}: title {100 * champions / seasons:.0f}%  playoffs {100 * playoffs / seasons:.0f}%  "
          f"match wins {100 * wins / played:.0f}%   endings {dict(sorted(endings.items()))}")
    return champions / seasons


if __name__ == "__main__":
    seasons = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    print(f"Simulating {seasons} seasons each...")
    run("sensible", True, seasons)
    run("random  ", False, seasons)
