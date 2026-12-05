# logic/match_engine.py
# The cricket match brain. No drawing in here, only numbers and rules,
# so we can test and tune it on its own (tools/play_match_text.py, tools/simulate.py).
#
# Rules: 5 overs per innings (30 balls), 5 wickets, both innings are played.
# The player picks ONE choice per over. Each ball is then rolled by resolve_ball().

import random

from game_state import clamp

BALLS_PER_OVER = 6
OVERS_PER_INNINGS = 5
TOTAL_BALLS = BALLS_PER_OVER * OVERS_PER_INNINGS
MAX_WICKETS = 5
MAX_OVERS_PER_BOWLER = 2

# Possible results of one ball. "dot" = no run.
OUTCOMES = ["dot", "1", "2", "4", "6", "wicket"]
RUNS_FOR = {"dot": 0, "1": 1, "2": 2, "4": 4, "6": 6, "wicket": 0}

# Starting chance (in percent) of each result for each batting style.
SHOT_TABLE = {
    "defensive":  {"dot": 40, "1": 35, "2": 15, "4": 5,  "6": 2,  "wicket": 3},
    "balanced":   {"dot": 25, "1": 30, "2": 12, "4": 16, "6": 8,  "wicket": 9},
    "aggressive": {"dot": 18, "1": 15, "2": 5,  "4": 24, "6": 20, "wicket": 18},
}

# How each bowling approach changes the chances (multiplied).
APPROACH_MULTIPLIERS = {
    "attack":     {"wicket": 1.3, "4": 1.15, "6": 1.15, "dot": 0.95},
    "contain":    {"wicket": 0.8, "4": 0.8,  "6": 0.8,  "dot": 1.2},
    "pitch_hit":  {"wicket": 1.35, "4": 0.9, "6": 0.9,  "dot": 1.1},   # Pitch Plan that matched
    "pitch_miss": {"wicket": 0.9,  "4": 1.1, "6": 1.0,  "dot": 1.0},   # Pitch Plan that did not match
}

# Tuning numbers (change these to make the game easier or harder).
EDGE_DIVISOR = 5          # rating difference / this = percentage points moved to boundaries
MAX_SHIFT = 10            # the most points that can move
INJURY_PENALTY = 25       # injured players are this much worse
FORM_BONUS = {"cold": -8, "normal": 0, "hot": 8}
TIMEOUT_BOOST = 4         # rating bonus for 2 overs after a timeout
FLAT_PITCH_BATTING_BONUS = 3


def resolve_ball(batting_rating, bowling_rating, shot, bowling_approach, rng, powerplay=False):
    """Roll the dice for ONE ball and return "dot", "1", "2", "4", "6" or "wicket".

    batting_rating / bowling_rating -- already include form, fitness, pitch and so on.
    shot -- "defensive", "balanced" or "aggressive"
    bowling_approach -- "attack", "contain", "pitch_hit" or "pitch_miss"
    """
    weights = dict(SHOT_TABLE[shot])

    # A better batter moves chances from dots/wickets to boundaries. A better bowler does the reverse.
    shift = clamp((batting_rating - bowling_rating) / EDGE_DIVISOR, -MAX_SHIFT, MAX_SHIFT)
    if shift > 0:
        from_dot = min(weights["dot"], shift * 0.5)
        from_wicket = min(weights["wicket"], shift * 0.5)
        weights["dot"] -= from_dot
        weights["wicket"] -= from_wicket
        weights["4"] += (from_dot + from_wicket) * 0.6
        weights["6"] += (from_dot + from_wicket) * 0.4
    else:
        amount = -shift
        from_four = min(weights["4"], amount * 0.3)
        from_six = min(weights["6"], amount * 0.2)
        weights["4"] -= from_four
        weights["6"] -= from_six
        weights["dot"] += (from_four + from_six) * 0.6
        weights["wicket"] += (from_four + from_six) * 0.4

    # The bowling approach changes the chances again.
    for outcome, multiplier in APPROACH_MULTIPLIERS[bowling_approach].items():
        weights[outcome] *= multiplier

    # Powerplay: boundaries are more likely (and so are wickets, it is risky).
    if powerplay:
        weights["4"] *= 1.5
        weights["6"] *= 1.5
        weights["wicket"] *= 1.2

    return rng.choices(OUTCOMES, weights=[weights[outcome] for outcome in OUTCOMES])[0]


# ---------- Ratings (who is how good right now) ----------

def player_rating(player, skill_name, team_fitness):
    """A player's skill after form, injury and tiredness."""
    value = getattr(player, skill_name) + FORM_BONUS[player.form]
    if player.is_injured:
        value -= INJURY_PENALTY
    if team_fitness < 40:
        value -= (40 - team_fitness) // 2   # tired teams play worse
    return value


def bowler_type(player):
    """"spin", "pace" or None (everyone else)."""
    if "Spin" in player.role:
        return "spin"
    if "Fast" in player.role:
        return "pace"
    return None


def pitch_bowling_bonus(player, pitch_type):
    """Bowlers like pitches that suit them."""
    kind = bowler_type(player)
    if kind == "spin":
        return 6 if pitch_type == "spin-friendly" else -3 if pitch_type == "pace-friendly" else 0
    if kind == "pace":
        return 6 if pitch_type == "pace-friendly" else -3 if pitch_type == "spin-friendly" else 0
    return 0


def is_pitch_plan_good(player, opponent):
    """Pitch Plan works if the bowler suits the pitch OR the opponent is weak against that type."""
    kind = bowler_type(player)
    if kind == "spin":
        return opponent.pitch_type == "spin-friendly" or opponent.strength == "spin-weak"
    if kind == "pace":
        return opponent.pitch_type == "pace-friendly" or opponent.strength == "pace-weak"
    return False


def opponent_batting_rating(opponent):
    return opponent.team_rating + (8 if opponent.strength == "bat-heavy" else 0)


def opponent_bowling_rating(opponent):
    return opponent.team_rating - (10 if opponent.strength == "bowling-weak" else 0)


# ---------- Commentary ----------

COMMENTARY = {
    "dot":    ["{batter} blocks it. No run.", "Dot ball! {bowler} keeps it tight.", "Nothing doing. {batter} defends.", "Good length. {batter} leaves it.", "{batter} plays and misses!"],
    "1":      ["{batter} nudges a single.", "One run. Good running!", "{batter} works it for one.", "A quick single to the off side."],
    "2":      ["{batter} finds the gap. Two runs!", "Two runs, great running.", "{batter} pushes it for a brace."],
    "4":      ["FOUR! {batter} drives it away!", "FOUR! Cracked to the rope!", "FOUR! What a shot by {batter}!", "FOUR! Races past the fielder!"],
    "6":      ["SIX! {batter} smashes it out!", "SIX! That is out of here!", "SIX! {batter} sends it flying!", "SIX! Into the crowd!"],
    "wicket": ["OUT! {bowler} gets {batter}!", "WICKET! {batter} is gone!", "OUT! {batter} is caught!", "BOWLED! {bowler} hits the stumps!"],
}


class Match:
    """One full match: two innings, one batting side and one bowling side at a time."""

    def __init__(self, team, opponent, batting_order, we_bat_first, home_bonus=0, rng=None):
        self.team = team
        self.opponent = opponent
        self.batting_order = list(batting_order)[:6]   # the 6 who play, in batting order (the rest are on the bench)
        self.players = self.batting_order
        self.we_bat_first = we_bat_first
        self.home_bonus = home_bonus
        self.rng = rng or random.Random()

        self.innings = 1                 # 1 or 2
        self.us_batting = we_bat_first   # are WE batting right now?
        self.runs = [0, 0]               # runs in innings 1 and 2
        self.wickets = [0, 0]
        self.balls = [0, 0]
        self.target = None               # runs needed to win (set after innings 1)
        self.is_over = False
        self.log = []                    # commentary lines, newest last

        self.overs_bowled = {player.name: 0 for player in self.players}
        self.last_bowler_name = None
        self.timeout_used = False
        self.powerplay_used = False
        self.timeout_requested = False
        self.powerplay_requested = False
        self.boost_overs_left = 0
        # Counters for the "Why?" box on the result screen: which of OUR choices were made.
        self.aggressive_overs = 0
        self.pitch_plan_hits = 0
        self.pitch_plan_misses = 0

    # ----- Simple questions the screens ask -----

    @property
    def index(self):
        """0 for innings 1, 1 for innings 2."""
        return self.innings - 1

    def current_runs(self):
        return self.runs[self.index]

    def current_wickets(self):
        return self.wickets[self.index]

    def overs_text(self):
        """Overs as the cricket style "2.3" (2 overs and 3 balls)."""
        balls = self.balls[self.index]
        return f"{balls // BALLS_PER_OVER}.{balls % BALLS_PER_OVER}"

    def current_over_number(self):
        return self.balls[self.index] // BALLS_PER_OVER   # 0 to 4

    def eligible_bowlers(self):
        """Our bowlers allowed this over: under 2 overs each, and not the same one twice in a row."""
        return [player for player in self.players
                if self.overs_bowled[player.name] < MAX_OVERS_PER_BOWLER and player.name != self.last_bowler_name]

    def can_use_timeout(self):
        return not self.timeout_used and not self.timeout_requested

    def can_use_powerplay(self):
        return self.us_batting and not self.powerplay_used and not self.powerplay_requested

    def request_timeout(self):
        if self.can_use_timeout():
            self.timeout_requested = True

    def request_powerplay(self):
        if self.can_use_powerplay():
            self.powerplay_requested = True

    # ----- Results -----

    def our_index(self):
        return 0 if self.we_bat_first else 1

    def our_runs(self):
        return self.runs[self.our_index()]

    def their_runs(self):
        return self.runs[1 - self.our_index()]

    def we_won(self):
        """More runs wins. A tie goes to the side that lost fewer wickets, then to us."""
        if self.our_runs() != self.their_runs():
            return self.our_runs() > self.their_runs()
        our_wickets = self.wickets[self.our_index()]
        their_wickets = self.wickets[1 - self.our_index()]
        return our_wickets <= their_wickets

    # ----- Playing -----

    def play_over(self, choice, bowler=None):
        """Play one over (up to 6 balls). Returns the list of ball results.

        When WE bat:  choice is "defensive", "balanced" or "aggressive".
        When WE bowl: choice is "attack", "contain" or "pitch_plan", and bowler is a Player.
        """
        if self.is_over:
            return []

        use_powerplay = self.powerplay_requested and self.us_batting
        if use_powerplay:
            self.powerplay_used = True
        self.powerplay_requested = False
        if self.timeout_requested:
            self.timeout_used = True
            self.timeout_requested = False
            self.boost_overs_left = 2
            self.log.append("TIMEOUT! The coach rallies the team.")
        boost = TIMEOUT_BOOST if self.boost_overs_left > 0 else 0

        if self.us_batting and choice == "aggressive":
            self.aggressive_overs += 1
        if not self.us_batting and choice == "pitch_plan":
            if is_pitch_plan_good(bowler, self.opponent):
                self.pitch_plan_hits += 1
            else:
                self.pitch_plan_misses += 1
        if not self.us_batting:
            self.overs_bowled[bowler.name] += 1
            self.last_bowler_name = bowler.name
            their_shot = self._opponent_shot()
        over_number = self.current_over_number()
        clutch = (self.team.team_morale - 50) / 10 if over_number >= 3 else 0   # morale matters late

        results = []
        for _ in range(BALLS_PER_OVER):
            if self.us_batting:
                batter = self.batting_order[self.current_wickets()]
                batting_rating = player_rating(batter, "batting", self.team.team_fitness) + boost + clutch + self.home_bonus
                if self.opponent.pitch_type == "flat":
                    batting_rating += FLAT_PITCH_BATTING_BONUS
                bowling_rating = opponent_bowling_rating(self.opponent)
                approach = self.rng.choice(["attack", "contain"])
                shot = choice
                batter_name, bowler_name = batter.name, "Their bowler"
            else:
                batting_rating = opponent_batting_rating(self.opponent) - self._fielding_bonus()
                bowling_rating = (player_rating(bowler, "bowling", self.team.team_fitness)
                                  + pitch_bowling_bonus(bowler, self.opponent.pitch_type) + boost + clutch + self.home_bonus)
                if choice == "pitch_plan":
                    approach = "pitch_hit" if is_pitch_plan_good(bowler, self.opponent) else "pitch_miss"
                else:
                    approach = choice
                shot = their_shot
                batter_name, bowler_name = f"Their batter {self.current_wickets() + 1}", bowler.name

            outcome = resolve_ball(batting_rating, bowling_rating, shot, approach, self.rng,
                                   powerplay=use_powerplay)
            self._record_ball(outcome, batter_name, bowler_name)
            results.append(outcome)
            if self._innings_finished():
                break

        if self.boost_overs_left > 0:
            self.boost_overs_left -= 1
        self._change_innings_if_needed()
        return results

    def _fielding_bonus(self):
        """Good fielders make the other team's batting harder."""
        average_fielding = sum(player.fielding for player in self.players) / len(self.players)
        return (average_fielding - 50) / 4

    def _opponent_shot(self):
        """Simple opponent AI: hit harder when behind in a chase, play safe when ahead."""
        if self.innings == 2 and self.target is not None:
            balls_left = TOTAL_BALLS - self.balls[1]
            runs_needed = self.target - self.runs[1]
            required_per_over = runs_needed / max(1, balls_left) * BALLS_PER_OVER
            if required_per_over > 8:
                return "aggressive"
            if required_per_over < 4:
                return "defensive"
            return "balanced"
        return "aggressive" if self.rng.random() < 0.25 else "balanced"

    def _record_ball(self, outcome, batter_name, bowler_name):
        """Update the score and add a commentary line."""
        i = self.index
        self.balls[i] += 1
        if outcome == "wicket":
            self.wickets[i] += 1
        else:
            self.runs[i] += RUNS_FOR[outcome]
        line = self.rng.choice(COMMENTARY[outcome]).format(batter=batter_name, bowler=bowler_name)
        self.log.append(line)

    def _innings_finished(self):
        i = self.index
        return (self.wickets[i] >= MAX_WICKETS or self.balls[i] >= TOTAL_BALLS
                or (self.innings == 2 and self.runs[1] >= self.target))

    def _change_innings_if_needed(self):
        """When an innings ends: start innings 2, or finish the match."""
        if not self._innings_finished():
            return
        if self.innings == 1:
            self.target = self.runs[0] + 1
            self.innings = 2
            self.us_batting = not self.us_batting
            self.log.append(f"INNINGS BREAK. Target: {self.target} runs.")
        else:
            self.is_over = True
            self.log.append("MATCH OVER!")
