"""Synthesised UI 'tik-tik' double click, shaped after the reference reel's SFX:
two broadband snaps ~80 ms apart, each ~10 ms, energy from ~1.5 kHz up to the top of the band.
No external samples: pure noise + damped sines.
"""
import math
import random
import struct
import wave

SR = 44100


def _snap(amp, tone, seed):
    rnd = random.Random(seed)
    n = int(0.022 * SR)
    out = []
    prev_in = prev_out = 0.0
    for i in range(n):
        t = i / SR
        env = (1 - math.exp(-t / 0.0003)) * math.exp(-t / 0.0026)
        noise = rnd.uniform(-1, 1)
        hp = 0.86 * (prev_out + noise - prev_in)  # one-pole high-pass, ~1 kHz corner
        prev_in, prev_out = noise, hp
        body = (0.55 * math.sin(2 * math.pi * tone * t) * math.exp(-t / 0.0035)
                + 0.30 * math.sin(2 * math.pi * tone * 0.43 * t) * math.exp(-t / 0.005))
        out.append(amp * (0.75 * hp * env + body * env * 1.6))
    return out


def double_click(peak_db=-8.0):
    """Returns float samples of one 'tik-tik'."""
    a = _snap(1.0, 2300, 1)
    b = _snap(0.85, 2800, 2)
    gap = int(0.080 * SR)
    buf = [0.0] * (gap + len(b))
    for i, v in enumerate(a):
        buf[i] += v
    for i, v in enumerate(b):
        buf[gap + i] += v
    pk = max(abs(v) for v in buf)
    g = 10 ** (peak_db / 20) / pk
    return [v * g for v in buf]


def write_track(path, duration, times, peak_db=-8.0):
    """Mono 44.1 kHz wav of length `duration` with a double click starting at each time."""
    dc = double_click(peak_db)
    n = int(duration * SR)
    buf = [0.0] * n
    for t in times:
        s = int(t * SR)
        for i, v in enumerate(dc):
            if 0 <= s + i < n:
                buf[s + i] += v
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(v * 32767)))) for v in buf))


if __name__ == "__main__":
    import sys
    write_track(sys.argv[1], 0.6, [0.1])
