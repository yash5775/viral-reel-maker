# viral-reel-maker

Makes Hinglish "outfit list" Instagram reels (9:16, about 21 seconds) in one fixed style. You bring a script, a voiceover and images. The tools do the whole edit and make two covers.

**See the target result first:** [haldi/output/haldi_outfits_reel.mp4](haldi/output/haldi_outfits_reel.mp4)

## What you need

- A Mac. macOS 26 or newer is needed for automatic word timings.
- [Homebrew](https://brew.sh) and [Claude Code](https://claude.com/claude-code)
- Your own logins for ElevenLabs (voice) and Gemini (images)

## Set up once

Install the basics (skip any you already have):

```bash
xcode-select --install
```

```bash
brew install ffmpeg
```

Then, inside this folder:

```bash
./setup.sh
```

Check that it works by rebuilding the Haldi reel. This overwrites the copy in `haldi/output/`:

```bash
.venv/bin/python -I tools/build_reel.py haldi
```

## Make a new reel

Open this folder in Claude Code and type, for example:

> Make a Sangeet reel, same as Haldi.

Claude reads [CLAUDE.md](CLAUDE.md) automatically, so you don't need to explain the project. The work is shared like this:

| Step | Who |
|---|---|
| 1. Write the Hinglish script | Claude writes it, you approve |
| 2. Make the voice in ElevenLabs | You paste the text and download the MP3 |
| 3. Make the images in Gemini | You paste Claude's prompts and download the images |
| 4. Time, edit and build the reel and covers | Claude |
| 5. Watch it, then post it | You |

## What's in here

| Path | What it is |
|---|---|
| `CLAUDE.md` | The full recipe: style, steps, prompts, timing rules, known problems |
| `haldi/` | A complete finished reel to copy from |
| `model/` | Reference photos of our AI model, to keep the same face |
| `tools/` | The scripts that edit the reel and make the covers |
