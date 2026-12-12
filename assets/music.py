"""Render the three original Studio instrumentals. Optional, requires numpy and ffmpeg."""
from pathlib import Path
import subprocess
import numpy as np

RATE = 24000
SCORES = [
    (218, 80, 57, [0, -4, 3, -2, 0, -4, -5, -2], [0, 2, 4, 3, 2, 1, 3, 2]),
    (184, 96, 62, [0, -2, -4, -5, 0, 3, -2, -2], [4, 2, 0, 3, 2, 4, 1, 2]),
    (206, 68, 55, [0, 3, -4, -5, 3, -2, 0, 0], [0, 1, 3, 2, 1, 4, 2, 3]),
]

def render(index, score):
    seconds, bpm, key, progression, melody = score
    beat = 60 / bpm
    output = np.zeros(RATE * (seconds + 10))
    rng = np.random.default_rng(index)

    def note(start, pitch, duration, gain, soft=False):
        t = np.arange(int(duration * RATE)) / RATE
        phase = t * np.pi * 880 * 2 ** ((pitch - 69) / 12)
        if soft:
            env = np.sin(np.pi * t / duration) ** 2
            signal = np.sin(phase) + 0.5 * np.sin(phase * 1.004)
        else:
            env = (1 - np.exp(-120 * t)) * np.exp(-6 * t / duration)
            signal = np.sin(phase + 0.4 * np.sin(2.001 * phase) * np.exp(-4*t))
        offset = int(start * RATE)
        output[offset:offset + t.size] += gain * env * signal

    for bar in range(int(seconds / (beat * 4))):
        base = bar * beat * 4
        root = progression[bar % 8]
        chord = [key + root + k for k in (0, 3 if root in (0, -5) else 4, 7, 12, 14)]
        for pitch in chord[:4]:
            note(base, pitch, beat * 6, 0.042, True)
        note(base, chord[0] - 12, beat * 5, 0.13, True)
        for n, degree in enumerate(melody):
            if rng.random() < (0.65 if bar % 16 < 4 else 0.28):
                continue
            high = 12 if (bar // 8 + n) % 3 == 1 else 0
            note(base + beat * n / 2, chord[degree] + high, beat * 3, rng.uniform(.075,.16))
        if bar % 16 >= 6:
            for step in (0, 2, 3.5):
                t = np.arange(RATE // 3) / RATE
                kick = .2 * np.sin(2*np.pi*(52*t - 1.8*np.exp(-38*t))) * np.exp(-15*t)
                start = int((base + step * beat) * RATE)
                output[start:start + t.size] += kick
    samples = output[:seconds * RATE]
    for delay in (.75 * beat, 1.5 * beat, .07, .113):
        size = int(delay * RATE)
        samples[size:] += samples[:-size] * .22
    samples[-5 * RATE:] *= np.linspace(1, 0, 5 * RATE)
    path = Path(__file__).with_name(f"{index}.ogg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar",
                    str(RATE), "-ac", "1", "-i", "-", "-c:a", "libvorbis",
                    "-q:a", "2", str(path)], input=np.tanh(samples).astype("<f4").tobytes(), check=True)

if __name__ == "__main__":
    for number, score in enumerate(SCORES):
        render(number, score)
