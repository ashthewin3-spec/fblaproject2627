# tools/print_squad.py
# A test script. Run it from the project folder: python tools/print_squad.py
# It prints the starting team and the opponents, and checks the number limits.

import os
import sys

# Let this script find game_state.py, which lives one folder up.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from game_state import Team, make_opponents

team = Team()
print(f"Morale {team.team_morale} | Fitness {team.team_fitness} | Budget ${team.team_budget}")
print("\nSQUAD")
for player in team.squad:
    print(f"  {player.name:<12} {player.role:<16} bat {player.batting}  bowl {player.bowling}  field {player.fielding}")

print("\nOPPONENTS (in match order)")
for opponent in make_opponents():
    print(f"  {opponent.name:<12} rating {opponent.team_rating}  {opponent.strength:<13} {opponent.pitch_type}")

# Checks: if a limit is broken, the script stops with an error.
team.change_morale(500)
team.change_budget(-5000)
assert team.team_morale == 100 and team.team_budget == 0
print("\nAll checks passed.")
