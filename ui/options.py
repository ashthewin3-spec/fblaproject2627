# ui/options.py
# Settings the player can change while playing. Other files read them.
# They live in memory only (the game is offline and saves nothing).

text_scale = 1.0   # 1.0 = normal text, 1.15 = large text
is_muted = False   # True = no sound


def toggle_large_text():
    """Switch between normal and large text."""
    global text_scale
    text_scale = 1.15 if text_scale == 1.0 else 1.0


def toggle_mute():
    """Switch sound on or off."""
    global is_muted
    is_muted = not is_muted
