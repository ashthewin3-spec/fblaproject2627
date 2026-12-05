# Cricket Academy: Road to the Championship

FBLA 2026-2027 Computer Game & Simulation Programming (topic: "Road to the Championship").
You are head coach of a high school cricket team. Recruit, train, manage morale,
fitness and money, survive random events, and pick tactics to win the state championship.
The game is fully offline and runs on one laptop.

## Setup (one time, Mac and Windows)

1. Install **Python 3.12** from https://www.python.org/downloads/
   (Windows: tick "Add Python to PATH" in the installer.)
2. Get the project with GitHub Desktop (clone `fblaproject2627`) or unzip it.

## Run the game

Pick **one** option.

**Option 1: Terminal.** Open a terminal in the project folder.
- Mac: `pip3 install -r requirements.txt` (first time only), then `python3 main.py`
- Windows: `pip install -r requirements.txt` (first time only), then `python main.py`

**Option 2: Double-click launcher.** It installs the library if needed and starts the game.
- Windows: double-click `run.bat`
- Mac: double-click `run.command`. If Mac blocks it, right-click, choose Open, then Open again.

## How to play

- **Title screen:** Play, Instructions, Quit.
- **Preseason:** sign 2 of 5 tryout players (they cost money). Scout Talent can add bench players later (squad max 8, top 6 play).
- **Each week:** spend 3 training points, handle a random event, set your batting order, play the match.
- **In a match:** pick one choice per over. Batting: Defensive, Balanced or Aggressive. Bowling: pick a bowler (2 overs max each) and Attack, Contain or Pitch Plan. Use Powerplay and Timeout once each.
- **Season:** 3 league matches (win 2 to reach the playoffs), a semifinal, then the state final.
- **Six endings:** Champion, Dynasty, Runner-Up, Semifinal Exit, Missed Playoffs, Fired.
- **Keys:** ESC quits at any time. 1 2 3 pick choices. Enter continues. Two buttons in the top-right corner switch sound and text size.

## Project map

| Folder / file | What it does |
|---|---|
| `main.py` | Game loop, screen switching, ESC check |
| `settings.py`, `utils.py` | Window numbers, `resource_path()` for file loading |
| `game_state.py` | Team, Player, Opponent, Season |
| `states/` | One file per screen (title, recruit, weekly menu, event, prematch, match, result, season end) |
| `logic/` | Rules with no drawing: match engine, training, events, recruiting, season flow |
| `ui/` | Buttons, panels, text, stat bars, field art, sound |
| `data/` | Plain lists: events, players, recruits, opponents, endings |
| `tools/` | Test and helper scripts (below) |
| `assets/sounds/` | Sound effects made by `tools/make_sounds.py` |

## Test and helper scripts

```
python tools/print_squad.py       # prints the squad and checks number limits
python tools/play_match_text.py   # plays one whole match in text
python tools/simulate.py          # plays 1000 seasons to check difficulty
python tools/make_sounds.py       # remakes the sound files
```

## Build a standalone game (no Python needed to run it)

- Windows: double-click `build_windows.bat`, then find `dist\CricketAcademy.exe`.
- Mac: double-click `build_mac.command`, then find the game in `dist/`.
- Test the build on a different computer with Wi-Fi off.

See `DEVLOG.md` for what we built and why, `UX.md` for our design and accessibility notes, and `CREDITS.md` for every asset.
