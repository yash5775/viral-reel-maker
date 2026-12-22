# Reel Script: "Haldi ke liye 6 outfits" (men, Hinglish, ~21s, 9:16)

The format is the same as the Shaadi reel: the same model, the same Viraj voice and the same editing (slide-up arrivals, red side labels, tik-tik clicks, twist shot, mirror selfies, then COMMENT). Only the function changes: **Haldi**, for men.

The list builds up to the most "haldi" look, the **Bandi Jacket set**, as the finale. That outfit also opens the reel. The twist line suits Haldi: haldi stains clothes, so cheap outfits mean no tension.

---

## Voiceover (Hinglish, to read and approve)

| # | Voiceover | Visual | On-screen text |
|---|---|---|---|
| 1 | **Agar aap haldi ke liye outfit dhoondh rahe ho, to ye dekho.** | Bandi Jacket set already on screen at frame 0 | Label: **Haldi Ke Liye** |
| 2 | Ye hai **Yellow Kurta**, classic haldi look. | Solid marigold-yellow kurta, white pyjama | Label: **Yellow Kurta** |
| 3 | Ye **Chikankari Kurta**, halka aur classy. | White Lucknowi chikankari kurta | Label: **Chikankari Kurta** |
| 4 | Ye **Floral Kurta**, photos ke liye best. | Pastel-yellow kurta with a small marigold print | Label: **Floral Kurta** |
| 5 | Ye **Dhoti Kurta**, ekdum desi swag. | Short mustard kurta with ivory dhoti pants | Label: **Dhoti Kurta** |
| 6 | Ye **Linen Co-ord**, comfy aur cool. | Lemon-yellow linen shirt with matching trousers | Label: **Linen Co-ord** |
| 7 | Aur ye **Bandi Jacket** set, haldi ka hero. | Ivory kurta with an embroidered mustard bandi jacket | Label: **Bandi Jacket** |
| 8 | Aur best part? Haldi lag bhi jaaye, tension nahi, sab **budget** mein. | Twist: laughing, haldi on his cheeks, marigold petals falling | n/a |
| 9 | Follow karke comment mein **"HALDI"** likho, saare links DM kar dunga. | Two mirror selfies (Bandi set, then Yellow Kurta) | **COMMENT "Haldi"** |

About 75 words, two more than the Shaadi script, so it will need slightly more speed-up to land at 21s.

---

## ElevenLabs version (paste this)

Voice: **Viraj - Rich and Soft** (`P1bg08DkjqiVEzOn76yG`), Eleven v4, the same as last time.

```
अगर आप हल्दी के लिए आउटफिट ढूंढ रहे हो, तो ये देखो।
ये है येलो कुर्ता, क्लासिक हल्दी लुक।
ये चिकनकारी कुर्ता, हल्का और क्लासी।
ये फ्लोरल कुर्ता, फोटोज़ के लिए बेस्ट।
ये धोती कुर्ता, एकदम देसी स्वैग।
ये लिनन को-ऑर्ड, कम्फी और कूल।
और ये बंडी जैकेट सेट, हल्दी का हीरो।
और बेस्ट पार्ट? हल्दी लग भी जाए, टेंशन नहीं, सब बजट में।
फॉलो करके कमेंट में "हल्दी" लिखो, सारे लिंक्स डीएम कर दूंगा।
```

---

## Images (Gemini, 9:16): 9 shots

Upload `model/model3_navy_suit.jpg` with the first prompt so Gemini keeps the same face. After that, continue in the same chat.

**First image (06_bandi):**
> Use the man in this reference photo: exact same face, same soft curly dark hair, same warm smile, clean-shaven, age 20. Photorealistic menswear lookbook photo, vertical 9:16 portrait. Plain warm cream seamless studio background (#F3EBDD), soft even studio light, no props, no text. Framed from the top of his head to mid-thigh, centred, with empty cream space above his head. One hand adjusting his kurta cuff, the other relaxed at his side. He wears an ivory silk kurta pyjama with a mustard-yellow silk bandi (Nehru) jacket with fine gold floral embroidery and a small marigold flower brooch. High-end fashion campaign look, sharp fabric detail.

**The other outfits.** Each prompt starts with *"Same young man, same face and curly hair, same cream studio background, same framing and pose style, vertical 9:16, no text. He now wears…"*:

| File | Outfit |
|---|---|
| 01_yellow_kurta | a solid marigold-yellow cotton-silk straight kurta with a mandarin collar and small self-coloured buttons, white churidar pyjama |
| 02_chikankari | a white Lucknowi chikankari kurta with fine white floral thread embroidery all over, white straight pyjama |
| 03_floral | a soft pastel-yellow kurta with a small all-over marigold and leaf print, white pyjama |
| 04_dhoti | a short hip-length mustard-yellow kurta with ivory draped dhoti pants and a thin marigold-yellow cotton dupatta over one shoulder |
| 05_linen_coord | a lemon-yellow linen co-ord set: relaxed short-sleeve camp-collar shirt, top button open, matching linen trousers |
| 07_twist_haldi | the same bandi jacket outfit, laughing joyfully and looking up, bright yellow haldi paste smeared on both cheeks, marigold petals falling around him (on "haldi lag bhi jaaye") |
| 07b_carefree | the same yellow kurta, with a few haldi stains, tossing a handful of marigold petals up into the air, big carefree laugh (on "tension nahi, sab budget mein") |

**Mirror selfies (08_mirror_a in the Bandi set, 09_mirror_b in the Yellow Kurta):**
> Same young man, same curly hair and build, now a realistic phone mirror selfie, vertical 9:16, no text. He stands in front of a tall full-length mirror in a bright, modern, clean bedroom with white walls, a potted plant and framed posters, natural daylight. He wears [outfit] with brown kolhapuri sandals. He holds a white iPhone up in front of his face, so the phone covers most of his face, with his curly hair visible above it. Full body visible, head to feet, casual authentic try-on photo feel.

---

## Edit

The edit is automatic. Once the voice is final, I take the word timings and fill in `haldi/reel.json`. Then one command builds the reel and another builds the two covers ("HALDI KE LIYE / 6 OUTFITS"):

```
.venv/bin/python -I tools/build_reel.py haldi
.venv/bin/python -I tools/make_cover.py haldi
```

---

## Caption (suggestion)

Haldi pe kya pehnu? Sorted 💛
Tumhara favourite kaunsa? 1–6 comment karo 👇
Links chahiye? Comment "HALDI" 📩

#haldi #haldioutfit #haldiceremony #kurtaformen #mensethnicwear #weddingoutfit #indianwedding #mensfashion
