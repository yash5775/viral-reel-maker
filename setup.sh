#!/bin/bash
# One-time setup on a new Mac. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"

[ "$(uname)" = "Darwin" ] || { echo "This project needs a Mac: it uses macOS fonts and Apple's speech recognition."; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing. Install it, then run ./setup.sh again:  brew install ffmpeg"; exit 1; }
command -v python3 >/dev/null || { echo "python3 is missing. Run:  xcode-select --install"; exit 1; }
for f in "/System/Library/Fonts/Supplemental/Impact.ttf" "/System/Library/Fonts/Avenir Next.ttc" "/System/Library/Fonts/Supplemental/Brush Script.ttf"; do
  [ -f "$f" ] || { echo "Missing macOS font: $f"; exit 1; }
done

python3 -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt

if [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 26 ]; then
  echo "NOTE: macOS 26 or newer is needed for tools/transcribe (word timings). Reels still build without it."
elif command -v swiftc >/dev/null; then
  swiftc -O -parse-as-library tools/transcribe.swift -o tools/transcribe
else
  echo "NOTE: Swift is missing, so tools/transcribe was not built. Run:  xcode-select --install"
fi
echo "Setup done. Test it with:  .venv/bin/python -I tools/build_reel.py haldi"
