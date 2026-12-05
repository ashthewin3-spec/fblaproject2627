# data/events_data.py
# The random events. Each one has 2-3 choices. To add an event, copy one and change it.
#
# A choice has either:
#   "effects": things that always happen, or
#   "risk": {"chance": 0.5, "success": {...}, "fail": {...}}  (a dice roll)
# Effect keys: morale, fitness, budget (numbers to add), skill (+/- to a random player's
# random skill), tp (training points to add this week), injure (True = a random player is hurt).

EVENTS_DATA = [
    {"id": "star_injured", "title": "Star Player Injured",
     "text": "Your best batter twisted an ankle at practice. The big match is close.",
     "choices": [
         {"label": "Play through the pain", "risk": {"chance": 0.5, "success": {"morale": 5}, "fail": {"injure": True, "morale": -5}}},
         {"label": "See the physio (-$75)", "effects": {"budget": -75, "fitness": 5}},
         {"label": "Rest him", "effects": {"morale": -3}},
     ]},
    {"id": "poached", "title": "Rival Poaches a Player",
     "text": "A rival school is trying to steal one of your players with a big offer.",
     "choices": [
         {"label": "Offer a raise (-$150)", "effects": {"budget": -150, "morale": 3}},
         {"label": "Give a big speech", "risk": {"chance": 0.5, "success": {"morale": 8}, "fail": {"skill": -5, "morale": -5}}},
         {"label": "Let them decide", "effects": {"skill": -3, "morale": -3}},
     ]},
    {"id": "rainy", "title": "Rainy Week",
     "text": "Heavy rain has flooded the nets. Practice is a mess.",
     "choices": [
         {"label": "Train indoors (-$50)", "effects": {"budget": -50}},
         {"label": "Skip training", "effects": {"tp": -1}},
         {"label": "Team movie night", "effects": {"morale": 8, "tp": -1}},
     ]},
    {"id": "sponsor", "title": "Sponsor Offer",
     "text": "A local bakery wants to put its name on your team shirts.",
     "choices": [
         {"label": "Accept the deal", "effects": {"budget": 200, "morale": -5}},
         {"label": "Politely decline", "effects": {"morale": 3}},
         {"label": "Negotiate a better deal", "risk": {"chance": 0.5, "success": {"budget": 300}, "fail": {"morale": -3}}},
     ]},
    {"id": "viral", "title": "Viral Highlight",
     "text": "A video of your player's big six is going around school!",
     "choices": [
         {"label": "Enjoy the fame", "effects": {"morale": 10, "fitness": -3}},
         {"label": "Stay focused", "effects": {"skill": 2}},
         {"label": "Sell team merch", "effects": {"budget": 100}},
     ]},
    {"id": "exam_week", "title": "Exam Week",
     "text": "Big tests are coming up and the players look tired.",
     "choices": [
         {"label": "Cancel practice", "effects": {"fitness": 10, "tp": -1}},
         {"label": "Run a study group", "effects": {"morale": 3, "tp": -1}},
         {"label": "Push training anyway", "effects": {"morale": -8, "skill": 3}},
     ]},
    {"id": "equipment", "title": "Equipment Breaks",
     "text": "Your best bat just snapped in half.",
     "choices": [
         {"label": "Buy a new one (-$100)", "effects": {"budget": -100}},
         {"label": "Make do with old gear", "effects": {"morale": -5}},
         {"label": "Borrow from a rival", "risk": {"chance": 0.6, "success": {"morale": 2}, "fail": {"budget": -50, "morale": -3}}},
     ]},
    {"id": "captain_conflict", "title": "Captain Conflict",
     "text": "Two senior players are arguing about who should lead the team.",
     "choices": [
         {"label": "Hold a team meeting", "effects": {"morale": 5, "tp": -1}},
         {"label": "Pick a new captain", "effects": {"morale": -8}},
         {"label": "Ignore it", "risk": {"chance": 0.5, "success": {"morale": 0}, "fail": {"morale": -12}}},
     ]},
    {"id": "heat_wave", "title": "Heat Wave",
     "text": "It is boiling hot. Players are sweating just standing still.",
     "choices": [
         {"label": "Cut practice short", "effects": {"fitness": 5, "morale": -2, "tp": -1}},
         {"label": "Train through it", "effects": {"fitness": -12, "skill": 2}},
         {"label": "Buy ice and water (-$60)", "effects": {"budget": -60, "fitness": 3, "morale": 3}},
     ]},
    {"id": "parent_fundraiser", "title": "Parent Fundraiser",
     "text": "The parents want to hold a fundraiser for the team.",
     "choices": [
         {"label": "Accept a small one", "effects": {"budget": 150, "morale": -2}},
         {"label": "Politely decline", "effects": {}},
         {"label": "Plan a big charity match", "risk": {"chance": 0.5, "success": {"budget": 300}, "fail": {"budget": -50}}},
     ]},
    {"id": "news_feature", "title": "Local News Feature",
     "text": "A reporter wants to write about your team for the local news.",
     "choices": [
         {"label": "Do the interview", "effects": {"morale": 8}},
         {"label": "Decline", "effects": {"morale": -2}},
         {"label": "Show off a practice", "risk": {"chance": 0.5, "success": {"morale": 10}, "fail": {"morale": -5}}},
     ]},
    {"id": "umpire_call", "title": "Controversial Umpire Call",
     "text": "The players are still angry about a bad umpire call from the last game.",
     "choices": [
         {"label": "Complain loudly", "risk": {"chance": 0.5, "success": {"morale": 5}, "fail": {"morale": -8}}},
         {"label": "Accept it calmly", "effects": {"morale": 3}},
         {"label": "Use it as motivation", "effects": {"morale": 5, "fitness": -3}},
     ]},
    {"id": "bus_breaks", "title": "Team Bus Breaks Down",
     "text": "The bus will not start and practice is about to begin.",
     "choices": [
         {"label": "Pay for taxis (-$80)", "effects": {"budget": -80}},
         {"label": "Jog to the field", "effects": {"fitness": -8, "morale": 2}},
         {"label": "Skip the warm-up", "effects": {"morale": -3, "tp": -1}},
     ]},
    {"id": "alumni_visit", "title": "Alumni Visit",
     "text": "A former star player drops by to watch practice.",
     "choices": [
         {"label": "Ask for advice", "effects": {"skill": 3}},
         {"label": "Ask for a donation", "risk": {"chance": 0.5, "success": {"budget": 200}, "fail": {"morale": -3}}},
         {"label": "Give a tour", "effects": {"morale": 5}},
     ]},
    {"id": "cafeteria", "title": "Bad Cafeteria Food",
     "text": "Half the team felt sick after lunch.",
     "choices": [
         {"label": "Bring packed lunches (-$40)", "effects": {"budget": -40}},
         {"label": "Eat anyway", "effects": {"fitness": -10}},
         {"label": "Complain to the principal", "risk": {"chance": 0.5, "success": {"morale": 5}, "fail": {"morale": -3, "fitness": -5}}},
     ]},
    {"id": "bumpy_pitch", "title": "Bumpy Practice Pitch",
     "text": "The practice pitch is full of bumps and cracks.",
     "choices": [
         {"label": "Fix it yourselves", "effects": {"skill": 2, "tp": -1}},
         {"label": "Pay the groundskeeper (-$70)", "effects": {"budget": -70, "fitness": 3}},
         {"label": "Practice anyway", "risk": {"chance": 0.6, "success": {"skill": 2}, "fail": {"injure": True}}},
     ]},
    {"id": "fan_chant", "title": "Fans Start a Chant",
     "text": "The student section made up a chant for your team.",
     "choices": [
         {"label": "Lead the crowd", "effects": {"morale": 6}},
         {"label": "Ignore it", "effects": {}},
         {"label": "Film it for the school page", "risk": {"chance": 0.5, "success": {"budget": 80, "morale": 3}, "fail": {"morale": -2}}},
     ]},
    {"id": "rival_scouts", "title": "Rival Scouts You",
     "text": "Someone from another school is watching your practice with a notebook.",
     "choices": [
         {"label": "Practice in secret (-$50)", "effects": {"budget": -50, "morale": 2}},
         {"label": "Bluff with fake plays", "risk": {"chance": 0.5, "success": {"morale": 6}, "fail": {"morale": -4}}},
         {"label": "Ignore them", "effects": {}},
     ]},
    {"id": "late_night", "title": "Late-Night Video Games",
     "text": "The players stayed up late playing video games again.",
     "choices": [
         {"label": "Set a curfew", "effects": {"morale": -4, "fitness": 8}},
         {"label": "Join them for one game", "effects": {"morale": 8, "fitness": -8}},
         {"label": "Say nothing", "risk": {"chance": 0.5, "success": {}, "fail": {"fitness": -10}}},
     ]},
    {"id": "team_photo", "title": "Team Photo Day",
     "text": "The yearbook wants a team photo during practice time.",
     "choices": [
         {"label": "Pose proudly", "effects": {"morale": 4, "tp": -1}},
         {"label": "Do it fast", "effects": {"morale": 1}},
         {"label": "Sell prints (-$20 now)", "risk": {"chance": 0.6, "success": {"budget": 120}, "fail": {"budget": -20}}},
     ]},
]
