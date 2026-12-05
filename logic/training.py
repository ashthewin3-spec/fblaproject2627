# logic/training.py
# The weekly management actions. Every action uses 1 training point.
# Each function returns (worked, message): worked is True or False,
# and message is a sentence we show to the player.

import random

from data.bench_data import BENCH_PLAYERS_DATA
from game_state import Player

MAX_SQUAD_SIZE = 8

SKILL_NAMES = ["batting", "bowling", "fielding"]


def _can_do(team, season, cost):
    """Check we have a training point and enough money. Returns (ok, message)."""
    if season.training_points < 1:
        return False, "No training points left this week."
    if team.team_budget < cost:
        return False, f"Not enough money. That costs ${cost}."
    return True, ""


def _use_point(season):
    season.training_points -= 1


def net_practice(team, season, player, skill_name):
    """+5 to one skill of one player (up to their hidden potential), -5 fitness."""
    ok, message = _can_do(team, season, 0)
    if not ok:
        return False, message
    current_value = getattr(player, skill_name)
    if current_value >= player.hidden_potential:
        player.is_potential_revealed = True
        return False, f"{player.name} has reached their potential ({player.hidden_potential})."
    gain = min(5, player.hidden_potential - current_value)
    setattr(player, skill_name, current_value + gain)
    team.change_fitness(-5)
    _use_point(season)
    return True, f"{player.name}'s {skill_name} went up by {gain}. Fitness -5."


def gym_conditioning(team, season):
    ok, message = _can_do(team, season, 0)
    if not ok:
        return False, message
    team.change_fitness(10)
    team.change_morale(-2)
    _use_point(season)
    return True, "Gym session done. Fitness +10, morale -2."


def team_bonding(team, season):
    ok, message = _can_do(team, season, 50)
    if not ok:
        return False, message
    team.change_morale(10)
    team.change_budget(-50)
    _use_point(season)
    return True, "Pizza night! Morale +10, -$50."


def scout_opponent(team, season):
    ok, message = _can_do(team, season, 100)
    if not ok:
        return False, message
    if season.opponent_scouted:
        return False, "You already scouted this opponent."
    season.opponent_scouted = True
    team.change_budget(-100)
    _use_point(season)
    opponent = season.current_opponent()
    return True, f"Scouted {opponent.name}: {opponent.strength}, {opponent.pitch_type} pitch. -$100."


def scout_talent(team, season, rng=random):
    """Scout Talent either reveals one player's potential, or finds a new bench player."""
    ok, message = _can_do(team, season, 200)
    if not ok:
        return False, message
    unknown_players = [player for player in team.squad if not player.is_potential_revealed]
    squad_names = [player.name for player in team.squad]
    bench_choices = [data for data in BENCH_PLAYERS_DATA if data["name"] not in squad_names]
    has_room = len(team.squad) < MAX_SQUAD_SIZE and bench_choices

    # 40% of the time (or always, if we know everyone already) we find a bench player.
    if has_room and (not unknown_players or rng.random() < 0.4):
        new_player = Player(**rng.choice(bench_choices))
        new_player.is_potential_revealed = True
        team.squad.append(new_player)
        team.batting_order.append(new_player)
        team.change_budget(-200)
        _use_point(season)
        return True, f"{new_player.name} joins the bench! Potential {new_player.hidden_potential}. -$200."
    if not unknown_players:
        return False, "You already know every player's potential and the squad is full."
    chosen_player = rng.choice(unknown_players)
    chosen_player.is_potential_revealed = True
    team.change_budget(-200)
    _use_point(season)
    return True, f"{chosen_player.name} can reach {chosen_player.hidden_potential}. -$200."


def fundraiser(team, season):
    ok, message = _can_do(team, season, 0)
    if not ok:
        return False, message
    team.change_budget(150)
    team.change_morale(-3)
    _use_point(season)
    return True, "Bake sale raised money. +$150, morale -3."


def physio_rest(team, season):
    ok, message = _can_do(team, season, 75)
    if not ok:
        return False, message
    for player in team.squad:
        player.is_injured = False
    team.change_fitness(20)
    team.change_budget(-75)
    _use_point(season)
    return True, "Physio visit. Fitness +20, injuries healed, -$75."
