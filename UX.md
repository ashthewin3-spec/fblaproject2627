# UX Design Notes

For the judges: the player's journey, why we designed it this way, and our accessibility features.

## User journey
1. **Title screen.** Three big buttons: Play, Instructions, Quit. A new player can read the rules first (4 pages) or jump straight in.
2. **Preseason tryouts.** Pick 2 of 5 players. This teaches budget limits right away (fees come out of the money).
3. **Weekly loop (5 weeks).** Management screen (3 training points) -> random event with choices -> lineup screen -> match -> result.
4. **Matches.** One choice per over, so every click matters and a match lasts a few minutes.
5. **Ending.** One of 6 endings with a report card showing how each player grew. "Play Again" starts a new season.

## Design rationale
- **Choices, not reflexes.** The topic is about strategic decisions, so everything is button-driven and nothing needs fast hands.
- **Trade-offs everywhere.** Every action costs something (money, fitness, morale or a training point), so there is no "best" button.
- **Show, don't hide.** Stat bars, form, injuries and a live scoreboard keep the state of the team visible. Hidden information (potential, opponent style) is revealed by scouting, which gives money a purpose.
- **Feedback on everything.** Buttons change color on hover and press, the commentary reveals line by line, big call-outs flash for fours, sixes and wickets, and sounds play for hits and results.
- **One look.** Stadium scene, scoreboard panels, red buttons and pixel people appear on every screen so the game feels like one product.
- **Short, plain words.** Instructions and tooltips use short sentences with no cricket jargon where possible.

## Accessibility features
- **Color-blind-safe palette.** Blue, orange and teal (the Okabe-Ito set) for the bars and shirts. Button states also change brightness, not only color.
- **High contrast text.** Dark text on tan panels, white text on red buttons, cream text on dark scoreboards.
- **Big text switch.** A button on every screen toggles standard and larger text.
- **Sound switch.** A mute button on every screen. The game is playable with no sound.
- **Keyboard and mouse.** Every button has a mouse click, and the main ones have keys (1, 2, 3, Enter, P, T, B, arrows). ESC always quits.
- **Tooltips.** Hover over a button for a one-sentence tip.
- **Disabled buttons are grey**, so players can see what they cannot do right now (for example, not enough money).

## Not tested yet
We have not tested these features with players who are color-blind or who use screen magnifiers. We plan to ask classmates to try the game and report problems.
