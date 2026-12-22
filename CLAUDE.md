# Viral reel maker: instructions for Claude

The user makes a series of Hinglish Instagram reels, one per Indian wedding function, showing men's outfits. Every reel must look, sound and feel **exactly like the Haldi reel** in `haldi/`. Only the function, outfits and words change. Shaadi and Haldi are done.

Before starting a new reel, read `haldi/script.md` and `haldi/reel.json`. They are the worked example for everything below. If `.venv/` is missing, run `./setup.sh` first.

Talk to the user in simple, short English. Don't ask them to explain the project; it is all here. If they haven't named the function, ask only that.

## Fixed: do not change unless the user asks

- **Format:** 1080x1920, 30 fps, about 21.5 s. 6 outfits, a twist, then a "comment for links" ending.
- **Voice:** ElevenLabs "Viraj - Rich and Soft", voice ID `P1bg08DkjqiVEzOn76yG`, model Eleven v4, stability 50, similarity 75.
- **Model:** the same young man every time: curly dark hair, clean-shaven, warm smile. Reference photos are in `model/`. Always show his face; a faceless version was tried and rejected.
- **Background:** plain warm cream studio (#F3EBDD), except the two mirror selfies.
- **Editing:** built into `tools/build_reel.py`, measured from the viral reference reel. Do not restyle it, retune it or rewrite it in another tool:
  - each outfit slides up from below, then holds still
  - a red label (#C50808, white Impact) slides in from the right edge, and out just before the cut
  - a double "tik-tik" click on each arrival and label
  - the twist shot rises and fades in; a zoom-blur leads into the mirror selfies
  - white COMMENT with the keyword in orange script under it
- **No background music** and no subtitles.
- **Originality:** the format is borrowed, but lines and visuals must be our own. Copied content can lose reach on Instagram.

## Steps

Work in a new folder named after the function, in lowercase, e.g. `sangeet/`, with `images/` and `audio/` inside. Never edit `haldi/`.

### 1. Script: get approval before going on

Write `<reel>/script.md` with the same sections as `haldi/script.md`: voiceover table, ElevenLabs text, image prompts, caption. Aim for 70-75 words in 9 lines:

1. Hook: "Agar aap <function> ke liye outfit dhoondh rahe ho, to ye dekho." The best outfit is already on screen.
2. to 6. "Ye <outfit>, <2-4 word reason>." One outfit per line.
7. "Aur ye <best outfit>, <function> ka hero." The same outfit as the hook.
8. Twist: "Aur best part? ..." A benefit that suits this function, ending on budget.
9. "Follow karke comment mein "<FUNCTION>" likho, saare links DM kar dunga."

Label text is 1-2 words per outfit, in English letters.

### 2. Voice: the user does this in ElevenLabs

Give them the text to paste, **in Devanagari**, English words included (आउटफिट, बजट), because pronunciation is better. They log in, generate and download it themselves. Never ask for passwords or keys.

The raw voice is slow, around 30 s. That is normal: do not regenerate it. Save the chosen take as `<reel>/audio/voice_raw.mp3` and fit it to 21 s:

```bash
.venv/bin/python -I tools/tighten.py <reel>/audio/voice_raw.mp3 <reel>/audio/voiceover_21s.mp3 21
```

The printed `tempo` should be about 1.2x or less (the finished Haldi reel is 1.21x). If it is higher, it may sound rushed: use a target of 22, or shorten the script.

### 3. Images: the user does this in Gemini

Gemini, Images mode, 9:16, all in one chat. They upload `model/model3_navy_suit.jpg` with the first prompt to lock the face. Adapt the prompts in `haldi/script.md`; keep the wording about the face, background, framing and pose. Ask for empty space above the head, because the label goes there.

Ten images, saved as `<reel>/images/<name>.png`:

| Name | Shot |
|---|---|
| `01_...` to `05_...` | outfits 1 to 5 |
| `06_...` | the best outfit (used for the hook, outfit 6 and the hero cover) |
| `07_twist_...` | twist: laughing, something fun from the function happening |
| `07b_...` | second twist shot: carefree, on the "tension nahi / budget" words |
| `08_mirror_a` | full-body mirror selfie in the best outfit, phone in front of the face |
| `09_mirror_b` | full-body mirror selfie in another outfit |

New files usually land in `~/Downloads`: look there first, then copy and rename them. Open every image and check the face matches, the outfit is right, and the hands and any text look normal. Ask for a redo of any that fail. Leave Gemini's corner sparkle alone: the builder removes it.

### 4. Timings

```bash
tools/transcribe <reel>/audio/voiceover_21s.mp3 en-IN
```

This prints `[seconds]word`. It mishears Hindi and sometimes skips words, so match by sound and order against the script. For a skipped spot, find the pause with `ffmpeg -i <file> -af silencedetect=n=-40dB:d=0.06 -f null -`. If transcribe isn't available (macOS older than 26), use those pauses to find each line's start.

Copy `haldi/reel.json` to `<reel>/reel.json` and fill it in. Each shot is `[image, start, arrival, label or null, label time or null]`:

| Item | Time to use |
|---|---|
| First shot | start 0.0, label at 0.5, label text "<Function> Ke Liye" |
| Outfit start | 0-0.1 s before its line begins ("Ye...") |
| Label time | when the outfit's name is spoken |
| `07_twist` (`rise`) | just before "Aur best part" |
| `07b` (`slide`) | just before "tension nahi", or the matching words |
| `08_mirror_a` (`zoomblur`) | about 0.1 s before "Follow" |
| `cta.at` | about 0.1 s before "comment" |
| `09_mirror_b` (`cut`) | just before "saare links" |
| `duration` | voiceover length + 0.5 |

Other settings:
- `name`: output file name, e.g. `sangeet_outfits_reel`. `voiceover`: path inside the reel folder.
- `cta.word`: the keyword with its quotes, e.g. `"\"Sangeet\""`. It must match the word spoken in line 9.
- `full_frame`: the two mirror selfies.
- `zoom`: per-image crop, default 1.14. Use about 0.86 when the lower half matters (dhoti, lungi). Remove Haldi's entry if it isn't needed.
- `cover`: `tab` "<FUNCTION> KE LIYE", `title` "6 OUTFITS", `line` "sab budget mein", `hero` the best outfit's image.

### 5. Build

```bash
.venv/bin/python -I tools/build_reel.py <reel>
```

```bash
.venv/bin/python -I tools/make_cover.py <reel>
```

### 6. Check before saying it's done

Pull frames with ffmpeg and look at them: one from the middle of every shot, one during a slide-up, and the ending. Compare with the same moments in `haldi/output/haldi_outfits_reel.mp4`.

- every label is on the right outfit, spelled correctly, and not covering the face
- no Gemini sparkle, no visible join or streaks in the wall
- the outfit's key part is visible (change `zoom` if not)
- COMMENT and the keyword are easy to read
- length is about 21.5 s and the file has sound
- both covers read well, with everything inside the middle 1080x1440 (the profile grid crop)

You can't hear the audio, so ask the user to listen once. Then give them the reel, both covers and the caption with hashtags. They post it themselves.

## Sharing work

Commit or push only when the user asks. Keep every file under 100 MB (GitHub's limit). Never commit passwords, keys or recovery codes.
