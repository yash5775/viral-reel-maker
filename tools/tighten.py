"""Shorten pauses in a voiceover, then time-stretch (pitch kept) to a target length.

usage: .venv/bin/python -I tools/tighten.py <in.mp3> <out.mp3> <target_seconds>
"""
import re
import subprocess
import sys

src, dst, target = sys.argv[1], sys.argv[2], float(sys.argv[3])
LONG_KEEP, SHORT_KEEP, LONG_PAUSE = 0.14, 0.08, 0.40  # seconds
FADE = 0.004

dur = float(subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
    capture_output=True, text=True, check=True).stdout.strip())

log = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", src, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"],
    capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
silences = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))

# keep-intervals: speech plus a trimmed slice of each pause (half on each side)
keep, cur = [], 0.0
for s, e in silences:
    k = LONG_KEEP if (e - s) >= LONG_PAUSE else SHORT_KEEP
    if e >= dur - 0.01:  # trailing silence
        keep.append((cur, min(dur, s + 0.10)))
        cur = dur
        break
    if s <= 0.01:  # leading silence
        cur = max(cur, e - 0.03)
        continue
    keep.append((cur, s + k / 2))
    cur = e - k / 2
if cur < dur:
    keep.append((cur, dur))

tight = sum(b - a for a, b in keep)
tempo = tight / target
parts, labels = [], []
for i, (a, b) in enumerate(keep):
    d = b - a
    parts.append(
        f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:d={FADE},afade=t=out:st={max(0, d - FADE):.4f}:d={FADE}[s{i}]")
    labels.append(f"[s{i}]")
graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v=0:a=1,atempo={tempo:.4f}[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", graph,
                "-map", "[out]", "-ar", "44100", "-b:a", "192k", dst], check=True)
print(f"pauses={len(silences)} original={dur:.2f}s tightened={tight:.2f}s tempo={tempo:.3f}x target={target}s")
