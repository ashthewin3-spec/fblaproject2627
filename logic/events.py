# logic/events.py
# Picks a random event and applies the player's choice.

import random

from data.events_data import EVENTS_DATA
from logic.training import SKILL_NAMES


def pick_event(season, rng=random):
    """Pick an event that has not been shown yet this season."""
    unused_events = [event for event in EVENTS_DATA if event["id"] not in season.used_event_ids]
    event = rng.choice(unused_events)
    season.used_event_ids.append(event["id"])
    return event


def worst_budget_change(choice):
    """The most money this choice could cost us (used to grey out choices we cannot afford)."""
    if "risk" in choice:
        return min(choice["risk"]["success"].get("budget", 0), choice["risk"]["fail"].get("budget", 0))
    return choice["effects"].get("budget", 0)


def can_afford(team, choice):
    return team.team_budget + worst_budget_change(choice) >= 0


def apply_effects(team, season, effects, rng=random):
    """Change the team using an effects dict. Returns a short text of what changed."""
    parts = []
    if effects.get("morale"):
        team.change_morale(effects["morale"])
        parts.append(f"Morale {effects['morale']:+d}")
    if effects.get("fitness"):
        team.change_fitness(effects["fitness"])
        parts.append(f"Fitness {effects['fitness']:+d}")
    if effects.get("budget"):
        team.change_budget(effects["budget"])
        parts.append(f"Budget {'+' if effects['budget'] > 0 else '-'}${abs(effects['budget'])}")
    if effects.get("tp"):
        season.training_points = max(0, season.training_points + effects["tp"])
        parts.append(f"Training points {effects['tp']:+d}")
    if effects.get("skill"):
        player = rng.choice(team.squad)
        skill_name = rng.choice(SKILL_NAMES)
        new_value = getattr(player, skill_name) + effects["skill"]
        new_value = max(1, min(player.hidden_potential, new_value))
        setattr(player, skill_name, new_value)
        parts.append(f"{player.name} {skill_name} {effects['skill']:+d}")
    if effects.get("injure"):
        player = rng.choice(team.squad)
        player.is_injured = True
        parts.append(f"{player.name} is injured")
    return ", ".join(parts) if parts else "Nothing changed"


def apply_choice(team, season, choice, rng=random):
    """Apply one choice (rolling the dice if it is risky). Returns the result text."""
    if "risk" in choice:
        risk = choice["risk"]
        if rng.random() < risk["chance"]:
            return "It worked! " + apply_effects(team, season, risk["success"], rng) + "."
        return "It backfired. " + apply_effects(team, season, risk["fail"], rng) + "."
    return apply_effects(team, season, choice["effects"], rng) + "."
