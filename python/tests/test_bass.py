import math
import random
import wave

import numpy as np

from engine.audio import decode, spectro
from engine.bass import base
from engine.model import Grid


def _beat(path, sr=44100, secs=16):
    """Kick on every half second, a noise hit on every second one, digital quiet between: no bass line, plenty of near-silent frames."""
    random.seed(1)
    buf = [0.0] * (sr * secs)
    for i in range(secs * 2):
        t = int(i * 0.5 * sr)
        for n in range(int(sr * 0.12)):
            buf[t + n] += 0.8 * math.sin(2 * math.pi * (55 + 60 * math.exp(-n / 600)) * n / sr) * math.exp(-n / 1500)
        if i % 2:
            for n in range(int(sr * 0.09)):
                buf[t + n] += 0.45 * (random.random() * 2 - 1) * math.exp(-n / 900)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(np.array(buf, dtype=np.float32), -1, 1) * 32000).astype("<i2").tobytes())


def test_a_near_silent_frame_does_not_break_the_bass_analysis(tmp_path):
    # a frame whose three values around the first allowed lag are all but equal sent the refined lag to -20161
    # ("index -20162 is out of bounds for axis 0 with size 788"), and the whole track got no bass at all
    _beat(tmp_path / "beat.wav")
    y = decode.decode(str(tmp_path / "beat.wav"), spectro.SR, mono=True)
    notes = base.default_analyzer().analyze(y, Grid(120.0, 0.487, 4, [120.0], 1.0), 16, from_stem=False)
    assert all(20 <= n.midi <= 66 for n in notes)
