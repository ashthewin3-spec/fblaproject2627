# tools/play_match_text.py
# A text-only test: plays one full match with simple automatic choices.
# Run from the project folder: python tools/play_match_text.py

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from game_state import Season, Team, make_opponents
from logic import recruiting
from logic.match_engine import Match

rng = random.Random(7)
team = Team()
recruiting.sign_recruits(team, recruiting.make_candidates()[:2])
season = Season(make_opponents())
match = Match(team, season.current_opponent(), team.batting_order, we_bat_first=True, rng=rng)

while not match.is_over:
    if match.us_batting:
        match.play_over("balanced")
    else:
        bowler = max(match.eligible_bowlers(), key=lambda player: player.bowling)
        match.play_over("attack", bowler)

for line in match.log:
    print(line)
print(f"\nFINAL: us {match.our_runs()} vs them {match.their_runs()}  ->  {'WIN' if match.we_won() else 'LOSS'}")
assert match.is_over and max(match.balls) <= 30 and max(match.wickets) <= 5
print("Match test passed.")
