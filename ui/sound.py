# ui/sound.py
# Plays our sound effects. If the computer has no sound device, the game
# still works: every function below just does nothing.

import os

import pygame

from ui import options
from utils import resource_path

SOUND_NAMES = ["click", "bat_hit", "crowd", "win", "lose"]
_sounds = {}


def init_sound():
    """Start the sound system and load every .wav file (called once at startup)."""
    try:
        pygame.mixer.init()
    except pygame.error:
        return  # no sound device: carry on silently
    for name in SOUND_NAMES:
        try:
            _sounds[name] = pygame.mixer.Sound(resource_path(os.path.join("assets", "sounds", name + ".wav")))
        except (pygame.error, FileNotFoundError):
            pass  # a missing file just means no sound for that name


def play(name):
    """Play one sound by name, unless the player muted the game."""
    if options.is_muted or name not in _sounds:
        return
    _sounds[name].play()
