# tools/make_sounds.py
# Makes our five sound effects from scratch with math, so they are 100% original.
# Run once from the project folder: python tools/make_sounds.py
# It writes .wav files into assets/sounds/.

import math
import os
import random
import struct
import wave

SAMPLE_RATE = 11025   # small files: 11 kHz and 8-bit still sound fine for retro effects
OUTPUT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sounds")


def save_wav(name, samples):
    """Write a list of numbers (-1.0 to 1.0) to a .wav file."""
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    with wave.open(os.path.join(OUTPUT_FOLDER, name + ".wav"), "wb") as wav_file:
        wav_file.setnchannels(1)       # mono
        wav_file.setsampwidth(1)       # 8-bit (0 to 255, silence is 128)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(b"".join(struct.pack("B", int(128 + max(-1, min(1, s)) * 100)) for s in samples))


def tone(frequency, seconds, volume=0.6, square=True):
    """A beep that fades out. Square waves sound like an old video game."""
    samples = []
    for i in range(int(SAMPLE_RATE * seconds)):
        fade = 1 - i / (SAMPLE_RATE * seconds)
        wave_value = math.sin(2 * math.pi * frequency * i / SAMPLE_RATE)
        if square:
            wave_value = 1 if wave_value >= 0 else -1
        samples.append(wave_value * volume * fade)
    return samples


def noise(seconds, volume=0.5, fade_in=False):
    """Random hiss. A short burst sounds like a bat hit, a long one like a crowd."""
    samples = []
    total = int(SAMPLE_RATE * seconds)
    for i in range(total):
        envelope = i / total if fade_in else 1 - i / total
        samples.append(random.uniform(-1, 1) * volume * envelope)
    return samples


random.seed(1)  # same sounds every time
save_wav("click", tone(900, 0.04, 0.4))
save_wav("bat_hit", [a + b for a, b in zip(noise(0.1, 0.7), tone(180, 0.1, 0.7, square=False))])
crowd_noise = noise(0.4, 0.35, fade_in=True)
save_wav("crowd", [(crowd_noise[i] + crowd_noise[i - 1]) / 2 for i in range(len(crowd_noise))])  # smoothed = softer
save_wav("win", sum([tone(f, 0.1) for f in (523, 659, 784, 1047)], []))
save_wav("lose", sum([tone(f, 0.12) for f in (392, 330, 262, 196)], []))
print("Sounds written to", os.path.abspath(OUTPUT_FOLDER))
