# Handoff: Cricket Academy: Road to the Championship

For the next Claude session. Read this file first, then `CLAUDE.md` (project rules) and `PLAN.md` (original design). Everything below was true when this handoff was written.

## 1. What this is
A button-driven cricket coaching game for the FBLA 2026-2027 event **Computer Game & Simulation Programming** (topic: "Road to the Championship"). Two high school beginners, Ashwin (Mac) and Yuvan (Windows), must present and explain it to judges. The game is Python + `pygame-ce` only, fully offline, 1280x720.

## 2. Where things live
- **This repo** (`ashthewin3-spec/fblaproject2627`, private) is the source of truth. The files were copied byte for byte from the repo below (every blob hash was checked), except `README.md` (clone name updated) and this file.
- `ashthewin3-spec/fblaproject26-27`: the earlier copy of the same project. Safe to delete once this repo is confirmed good.
- `ashwinkumarprogrammer/fblaproject26-27`: abandoned. That account was suspended. Do not use it.
- Git history was not preserved. Files were uploaded through the GitHub API, so the history is a handful of upload commits.
- GitHub access in previous sessions went through **Composio** (connected account `ashthewin3-spec`), not `git push`. `CLAUDE.md` now allows pushing to a session branch, so a session with GitHub access should push to its branch and open a pull request.

## 3. State of the game (all 15 plan phases are built)
Playable start to finish: title screen (Play, Instructions, Quit), 4-page How to Play, preseason tryouts (pick 2 of 5), weekly loop (3 training points, 7 actions, random event from 20, lineup with bench up to 8, match), 6 endings with a report card. One choice per over in matches. Commentary reveals line by line. Stadium scene, pixel avatars, trophies, confetti, tooltips, hotkeys, big-text and mute buttons on every screen, 5 original sounds.

Folders: `states/` one file per screen, `logic/` rules with no drawing (`match_engine.py` holds `resolve_ball`), `ui/` widgets and drawing, `data/` plain data (events, players, recruits, opponents, endings, bench), `tools/` helper scripts, `assets/sounds/`.

Balance: opponent ratings 33, 35, 42, 48, 54 (Stormvale, Copperfield, Ironwood Prep, Falcon Crest, Lakemont, all invented). `tools/simulate.py` gives a sensible bot about 55% title wins and random clicking about 7%.

## 4. How to run and test
- Run: `python3 main.py` (Mac) or `python main.py` (Windows) after `pip install -r requirements.txt`. Or double-click `run.command` / `run.bat`.
- Tests and helpers: `python tools/print_squad.py`, `python tools/play_match_text.py`, `python tools/simulate.py`, `python tools/make_sounds.py`.
- A headless test (set `SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`) can drive the whole UI by sending fake mouse and key events. It worked in the cloud container.

## 5. NOT verified (be honest about this)
- Nobody has run the game on a real Mac or Windows screen yet. Screenshots came from a headless render.
- The sounds have never been heard.
- `build_windows.bat` and `build_mac.command` (PyInstaller one-file builds) are untested. PyInstaller may not support Python 3.14, which is what Yuvan has installed. The rules say Python 3.12.
- No playtesting with other people. No testing with color-blind players.
- `run.command` lost its executable bit when uploaded. Run `chmod +x run.command` once if double-click fails.
- The code was written to be beginner-readable and heavily commented, but the team has not yet read it all. They must be able to explain every file in the 3-minute Q&A.

## 6. FBLA requirements (from the event guidelines PDF)
Rating sheet is 110 points: concept and design 30, implementation 20, user experience 20, presentation delivery 30, protocols 10.
- Timing: 3 minutes set-up (no talking to judges), 7 minute presentation, 3 minute Q&A. Every team member must speak.
- Up to 3 personal devices. No projector of your own. No external speakers (sound must come from the laptop). Electricity is NOT provided, so charge the laptop. Venue internet may be unreliable, so present from a downloaded file. Links and QR codes may be shown but not clicked. No recording of the presentation. Photo ID and dress code are required, and missing the dress code costs 5 points.
- Anything copyrighted or trademarked must be documented. This is why `CREDITS.md` exists and why opponent schools have invented names.
- Judges look for: clear concept, multiple outcomes, well-defined rules, innovation, explained tools with an evaluation and possible improvements, consistent graphics and audio, a title screen, accessible controls, and intuitive mechanics.

## 7. Presentation status
- Canva deck: "Yuvan Balakrishnan and Ashwin Kumar - Computer Game and Simulation Programming", 11 slides. Text was filled in by Claude in Chrome (a different tool, run by the user). Slide 1 still reads "Road to Champs" because the template boxes are small. Slide 12 (resources) was deleted.
- Planned talk: about 6:40 total. Ashwin: slides 1 to 5 and 10. Yuvan: slides 6 to 9 and 11. A live demo of about 1 minute goes between slides 9 and 10, so the game must be open in another window. Keep screenshots as a backup.
- To do: download the deck as PDF or PPTX as an offline backup, and rehearse with a timer.
- Via Composio, a session can read the Canva design list and page thumbnails but cannot edit slides (the edit tools do not exist there).
- `UX.md` explains the user journey, design rationale and accessibility features. Use it for the slides and Q&A.

## 8. Preferences and rules from the user
- The game is called "Cricket Academy: Road to the Championship". The school name "Marvin Ridge" was removed on purpose. Do not put it back.
- Follow `CLAUDE.md`: Python 3.12 and pygame-ce only, ESC closes the game on every screen, three title buttons, heavy beginner-friendly comments, descriptive names, `resource_path()` for every file, offline only, original work, everything listed in `CREDITS.md`, one phase at a time, and a `DEVLOG.md` entry after each piece of work.
- The user likes short, direct answers with the next action first. Earlier sessions used terse "caveman", ADHD-friendly and "lazy senior dev" styles at their request. Check if they still want that.
- The user decided the plan file is loose guidance, and that per-over choices (not per-ball) are the match design.

## 9. Lessons learned
- Never retype binary or long repetitive data by hand into a tool call. It silently corrupts. Generate the data in the Composio workbench (`COMPOSIO_REMOTE_WORKBENCH`) or copy it server side, then compare git blob hashes (`git hash-object`) with the expected values.
- Claude in Chrome tools and local machine access are not available in cloud sessions. The user can run Claude in Chrome themselves.
- The "unpushed commits" Stop hook comes from the cloud environment itself and cannot be removed from inside a session. Pushing to the session branch makes it stop.
- Fonts could not be downloaded in the cloud container (network blocked), so the built-in pygame font is used.

## 10. Suggested next steps
1. Run the game on both computers. Play a full season. Fix whatever breaks.
2. Test `build_windows.bat` on Yuvan's PC and run the result on a second laptop with Wi-Fi off. If PyInstaller fails on 3.14, try Python 3.12.
3. Have 2 or 3 classmates play without help. Note where they get stuck.
4. Read through the code together so both teammates can explain every file.
5. Final slide tweaks, download the backup, rehearse the 7-minute talk and the Q&A.
6. Nice-to-have: a real pixel font (list it in `CREDITS.md`), ball animations, more events, a settings screen.
