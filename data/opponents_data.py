# data/opponents_data.py
# The five opponents, in the order we play them: three league matches,
# then the semifinal, then the state final. They get harder each week.
# Plain data lives here so a teammate can tune numbers without touching logic.
# Teams are fictional: no logos, no real students.

OPPONENTS_DATA = [
    {"name": "Stormvale",    "team_rating": 28, "strength": "bowling-weak", "pitch_type": "flat"},
    {"name": "Copperfield",   "team_rating": 35, "strength": "bat-heavy",    "pitch_type": "pace-friendly"},
    {"name": "Ironwood Prep",    "team_rating": 42, "strength": "spin-weak",    "pitch_type": "spin-friendly"},
    {"name": "Falcon Crest",    "team_rating": 48, "strength": "pace-weak",    "pitch_type": "pace-friendly"},
    {"name": "Lakemont",   "team_rating": 54, "strength": "bat-heavy",    "pitch_type": "flat"},
]
