"""Assemble the YouTube upload kit.  python3 make_youtube_kit.py KIT_DIR
Reads timing.json (lyrics + times) and the attribution block already produced by make_credits.py."""
import sys, os, re, json, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUTROOT = os.path.abspath(os.path.join(HERE, "..", "output"))
KIT = sys.argv[1]
T = json.load(open(os.path.join(HERE, "timing.json")))
OFF = 8.0                                   # the film's own intro is 8 s: song time + 8 = video time
TITLE = "മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ"
FILM_LEN = 377.5

def ts(sec, h=False):
    sec = int(round(sec)); m, s = divmod(sec, 60)
    return f"{m}:{s:02d}"
def srt_time(x):
    ms = int(round(x * 1000)); h, r = divmod(ms, 3600000); m, r = divmod(r, 60000); s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w", encoding="utf-8").write(text.strip() + "\n")

# ------------------------------------------------------------------ lyrics (by section) and chapters
SECTIONS = [  # (label, first line, last line, chapter name or None)
    ("", 0, 3, None), ("", 7, 14, None), ("", 15, 17, None), ("", 18, 24, None), ("", 26, 33, None), ("", 34, 39, None),
    ("", 40, 47, None), ("", 48, 53, None), ("", 54, 61, None), ("", 66, 77, None), ("", 78, 81, None)]
lyrics_blocks = []
for _, a, b, _ in SECTIONS:
    lyrics_blocks.append("\n".join(T[i]["text"] for i in range(a, b + 1) if T[i]["kind"] in ("ml", "ar") and not T[i].get("echo")))
LYRICS = "\n\n".join(lyrics_blocks) + "\n\n(വരികൾ ആവർത്തിക്കുന്നു: ആരും കൂടെ വരില്ല… ആരും കൂടെ നിൽക്കില്ല… മണ്ണിലേക്ക് മടങ്ങുന്ന വഴിയിൽ… നീയും ഒറ്റക്കല്ലേ…)"

CHAPTERS = [
    (0.0, "Miraya Studio presents"),
    (T[0]["s"] + OFF, "ആരും കൂടെ വരില്ല"),
    (T[7]["s"] + OFF, "ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി"),
    (T[15]["s"] + OFF, "ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല"),
    (T[18]["s"] + OFF, "ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും"),
    (T[26]["s"] + OFF, "നീ സ്വന്തമെന്ന് പറഞ്ഞതെല്ലാം"),
    (T[34]["s"] + OFF, "ഓ ഹൃദയമേ… ഈ ഭൂമി നിന്റെ വീടല്ല"),
    (T[40]["s"] + OFF, "ഈ ശ്വാസം നിശബ്ദമാകും"),
    (T[48]["s"] + OFF, "يا رب — ദുആ"),
    (T[54]["s"] + OFF, "അവസാന ശ്വാസം… സജ്ദയിൽ വീണ കണ്ണുനീർ"),
    (T[62]["s"] + OFF, "ആരും കൂടെ വരില്ല… നീയും ഒറ്റക്കല്ലേ"),
    (T[66]["s"] + OFF, "ഒരു ദിവസം… അമലുകൾ മാത്രം"),
    (T[78]["s"] + OFF, "മണ്ണിന് താഴെ എല്ലാവരും ഒരുപോലെ"),
]
chap_txt = "\n".join(f"{ts(t)} {n}" for t, n in CHAPTERS)
for (t0, _), (t1, _) in zip(CHAPTERS, CHAPTERS[1:]): assert t1 - t0 >= 10, (t0, t1)

# ------------------------------------------------------------------ attribution (compact; full version in credits_full.txt)
old = open(os.path.join(OUTROOT, "YouTube_Title_and_Description.txt"), encoding="utf-8").read()
photo_lines = [l for l in old.splitlines() if l.startswith('- "')]
compact = []
for l in photo_lines:
    m = re.match(r'^- (".*?" by .*?) — (CC [A-Z\-]+ [0-9.]+) \(', l)
    if m: compact.append(f"{m.group(1)} — {m.group(2)}")
pd_line = [l for l in old.splitlines() if l.startswith("- CC0")]
pd_names = "Bembety, Ahmad Ali Karim, Rtr PK, Kerina yin, Habib M'henni, U.S. Navy (public domain / CC0)"
full_credits = "\n".join(l for l in old.splitlines() if l.startswith("Stock footage") or l.startswith("Photographs via") or l.startswith("- ") or l.startswith("Photographs were"))

HASH = "#മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #മലയാളംഇസ്ലാമിക്ഗാനം #MalayalamIslamicSong #Akhirah #MirayaStudio"
DESC = f"""ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി…
മരണത്തെയും ഖബറിനെയും ആഖിറത്തെയും ഓർമ്മപ്പെടുത്തുന്ന ഒരു മലയാളം ഇസ്ലാമിക ഗാനം — മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ.

A Malayalam Islamic song on death, the grave and the Hereafter — a reminder before we return to the soil. Lyric film with hand-written (pen) Malayalam & Arabic calligraphy.

Chapters
{chap_txt}

Presented by: Miraya Studio — A Reflection for the Heart
Lyrics: Jabir Varikkodan
Sung by: Miraya
Editing: Jabir Varikkodan

പൂർണ്ണ വരികൾ പിൻ ചെയ്ത കമന്റിൽ (full lyrics in the pinned comment). Subtitles: Malayalam.

Visuals — stock footage: Mixkit (mixkit.co, Mixkit Stock Video Free License).
Photographs via Wikimedia Commons (graded, cropped and animated for this film):
""" + "\n".join(compact) + f"""
Also CC0/public domain: {pd_names}.
Licences: CC BY 4.0 creativecommons.org/licenses/by/4.0 · CC BY-SA 4.0 creativecommons.org/licenses/by-sa/4.0 · CC BY 2.0 creativecommons.org/licenses/by/2.0 · CC BY-SA 2.0 creativecommons.org/licenses/by-sa/2.0 · CC BY-SA 3.0 creativecommons.org/licenses/by-sa/3.0. Source links for every photo: see the "Photo credits" comment below.

{HASH}"""
assert len(DESC) < 4900, len(DESC)

TAGS = ["മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ", "malayalam islamic song", "malayalam nasheed", "malayalam islamic song lyrics", "മലയാളം ഇസ്ലാമിക ഗാനം",
        "ഇസ്ലാമിക ഗാനം", "മരണം ഓർമ്മപ്പെടുത്തൽ", "ആഖിറത്ത്", "ഖബർ", "death reminder malayalam", "akhirah reminder", "islamic reminder malayalam",
        "emotional islamic song", "dua nasheed", "yarabb dua", "miraya studio", "mirayastudio", "jabir varikkodan", "lyric video malayalam", "islamic lyric video", "calligraphy lyric video"]
tags_txt = ", ".join(TAGS)
assert len(tags_txt) <= 480, len(tags_txt)

PIN1 = f"""📌 വരികൾ / Lyrics — {TITLE}\n\n{LYRICS}\n\nലിറിക്സ്: ജാബിർ വരിക്കോടൻ · മിറായ സ്റ്റുഡിയോ\n\nيا رب… إنا ضعفاء… فارحم قلوبنا — ആമീൻ എന്ന് കമന്റ് ചെയ്യൂ 🤲""".replace("📌 ", "").replace(" 🤲", "")

# ------------------------------------------------------------------ subtitles (Malayalam lyric track, video time)
srt = []; n = 0
for i, l in enumerate(T):
    if l["text"].strip(". ") in ("ആ", ""): continue
    s = l["s"] + OFF; e = l["e"] + OFF
    nxt = T[i + 1]["s"] + OFF if i + 1 < len(T) else FILM_LEN
    e = min(e + 0.4, nxt - 0.05) if nxt - e > 0.1 else e
    n += 1; srt.append(f"{n}\n{srt_time(s)} --> {srt_time(e)}\n{l['text']}\n")

# ------------------------------------------------------------------ shorts text
SHORTS = [
    ("Short1_ഇന്നലെ ചിരിച്ച മുഖം", "ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി… #Shorts",
     "ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി…\nഇന്നലെ സംസാരിച്ച ശബ്ദം… ഇന്ന് നിശബ്ദമായി…",
     "#മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #Shorts #MalayalamIslamicSong #Akhirah #MirayaStudio"),
    ("Short2_ഓ മനുഷ്യാ", "ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല… #Shorts",
     "ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല…\nഒരു ദിവസം ഈ കണ്ണുകൾ അടയും…",
     "#മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #Shorts #IslamicReminder #Akhirah #MirayaStudio"),
    ("Short3_യാ റബ്ബ്", "يا رب… لا تتركنا في ظلمة القبور | Dua Nasheed #Shorts",
     "يا رب… إنا ضعفاء… فارحم قلوبنا\nيا الله… لا تتركنا في ظلمة القبور\n\nസജ്ദയിൽ വീണ കണ്ണുനീർ മാത്രം നിന്നെ ചേർത്ത് നിൽക്കും…",
     "#യാറബ്ബ് #Dua #Shorts #MalayalamIslamicSong #MirayaStudio"),
]
SHORT_FOOT = "\n\nപൂർണ്ണ ഗാനം (full song): [PASTE FULL VIDEO LINK HERE]\nമണ്ണിലേക്ക് മടങ്ങും മുമ്പേ — Miraya Studio\nLyrics: Jabir Varikkodan · Sung by: Miraya · Editing: Jabir Varikkodan\nAnimated lyric reel — no stock footage or photographs."

# ------------------------------------------------------------------ write everything
if os.path.exists(KIT): shutil.rmtree(KIT)
L = f"{KIT}/1_LONG_VIDEO"; S = f"{KIT}/2_SHORTS"
write(f"{L}/title.txt", TITLE + "\n\n(optional SEO title for A/B: " + TITLE + " | Malayalam Islamic Song | മരണം ഓർമ്മപ്പെടുത്തൽ — Miraya Studio)")
write(f"{L}/description.txt", DESC)
write(f"{L}/tags.txt", tags_txt)
write(f"{L}/pinned_comment_1_lyrics.txt", PIN1)
def _safe_url(m):
    # percent-encode ( ) and non-ASCII so YouTube's auto-linker keeps the whole URL
    from urllib.parse import quote
    return quote(m.group(0), safe=":/%?=&#_-.,~+")
full_credits_links = re.sub(r"https://commons\.wikimedia\.org/wiki/\S+", _safe_url, full_credits)
write(f"{L}/comment_2_photo_credits_with_links.txt", "Photo credits with source links:\n\n" + full_credits_links)
write(f"{L}/lyrics_ml.srt", "\n".join(srt))
write(f"{L}/chapters.txt", chap_txt)
for sl, title, desc, tags in SHORTS:
    d = f"{S}/{sl}"
    write(f"{d}/title.txt", title)
    write(f"{d}/description.txt", desc + SHORT_FOOT + "\n\n" + tags)
print("description chars:", len(DESC), "| tags chars:", len(tags_txt), "| srt lines:", n)

# ------------------------------------------------------------------ media: upload video, thumbnails, shorts
def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst): os.remove(dst)
    try: os.link(src, dst)                      # same filesystem: no extra disk space
    except OSError: shutil.copy2(src, dst)

up = os.path.join(OUTROOT, "upload", TITLE + ".mp4")          # file name == YouTube title
assert os.path.exists(up), up
put(up, f"{L}/{TITLE}.mp4")
subprocess.run([sys.executable, os.path.join(HERE, "make_thumbs.py"), f"{L}/thumbnails"], check=True)
for sl, *_ in SHORTS:
    n_ = sl.split("_")[0].replace("Short", "")
    slug = sl.split("_", 1)[1]
    put(os.path.join(OUTROOT, "reels", f"Reel{n_}_{slug}.mp4"), f"{S}/{sl}/{sl}.mp4")
    put(os.path.join(OUTROOT, "reels", f"Reel{n_}_cover.jpg"), f"{S}/{sl}/cover.jpg")
put(os.path.join(OUTROOT, "reels", "REELS_Post_Text_and_Credits.txt"), f"{S}/Instagram_Facebook_post_text.txt")

README = f"""YOUTUBE UPLOAD KIT — {TITLE}   (Miraya Studio / മിറായ സ്റ്റുഡിയോ)
================================================================

ഈ ഫോൾഡറിൽ ഉള്ളത്
  1_LONG_VIDEO/
     {TITLE}.mp4         ← അപ്‌ലോഡ് ചെയ്യേണ്ട ഫുൾ വീഡിയോ (ഫയൽ പേര് = YouTube title)
     title.txt · description.txt · tags.txt · chapters.txt
     lyrics_ml.srt                    ← മലയാളം സബ്‌ടൈറ്റിൽ (timed)
     pinned_comment_1_lyrics.txt      ← വരികൾ (ഇത് PIN ചെയ്യുക)
     comment_2_photo_credits_with_links.txt ← ഫോട്ടോ ക്രെഡിറ്റ് + ലിങ്കുകൾ
     thumbnails/ Thumbnail_A_eye.jpg · Thumbnail_B_photograph.jpg · Thumbnail_C_soil.jpg  (1280×720)
  2_SHORTS/
     Short1_… Short2_… Short3_…  ← ഓരോന്നിലും: വീഡിയോ (.mp4, 1080×1920), cover.jpg, title.txt, description.txt
     Instagram_Facebook_post_text.txt ← ഇൻസ്റ്റഗ്രാം/ഫേസ്ബുക്ക് റീൽസിനുള്ള ക്യാപ്ഷൻ

ക്രമം (ശുപാർശ): ഫുൾ വീഡിയോ ആദ്യം → പിന്നെ Shorts

STEP 1 — ഫുൾ വീഡിയോ അപ്‌ലോഡ്  (YouTube Studio → Create → Upload videos)
  1. {TITLE}.mp4 തിരഞ്ഞെടുക്കുക.
  2. Title: title.txt-ലെ ആദ്യ വരി മാത്രം ( {TITLE} ).
  3. Description: description.txt മുഴുവൻ copy-paste. (ചാപ്റ്ററുകൾ 0:00-ൽ തുടങ്ങുന്നതിനാൽ YouTube
     സ്വയം ചാപ്റ്റർ ആക്കും; ക്രെഡിറ്റ് ഭാഗം ഒഴിവാക്കരുത് — CC BY / BY-SA ഫോട്ടോകൾക്ക് attribution നിർബന്ധമാണ്.)
  4. Thumbnail: Thumbnail_A_eye.jpg അപ്‌ലോഡ് ചെയ്യുക. (ചാനലിൽ "Test & compare" കാണുന്നുണ്ടെങ്കിൽ
     A, B, C മൂന്നും ഒരുമിച്ച് ചേർത്ത് A/B ടെസ്റ്റ് ചെയ്യാം; ഇല്ലെങ്കിൽ A ഇട്ട് 3–4 ദിവസം കഴിഞ്ഞ് CTR കുറവാണെങ്കിൽ B/C മാറ്റി നോക്കുക.)
  5. Playlist: "Malayalam Islamic Songs" പോലെ ഒരു playlist ഉണ്ടാക്കി ചേർക്കുക.
  6. Audience: "No, it's not made for kids".   Age restriction: No.
  7. Show more →
       • Tags: tags.txt-ലെ വരി copy-paste (ആകെ {len(tags_txt)} അക്ഷരം; limit 500)
       • Language: Malayalam      • Category: Music      • License: Standard YouTube License
       • Comments: On ("Hold potentially inappropriate comments" ഇടുന്നത് നല്ലത്)
       • "Altered content" / synthetic content ചോദ്യം: ശ്രദ്ധിച്ച് സത്യസന്ധമായി ഉത്തരം നൽകുക —
         ഗാനത്തിന്റെ ശബ്ദം/സംഗീതം AI (Suno) ഉപയോഗിച്ചുള്ളതാണെങ്കിൽ YouTube-ന്റെ നിയമപ്രകാരം disclose ചെയ്യേണ്ടി വരാം.
  8. Subtitles: Subtitles ടാബ് → Add language → Malayalam → Upload file → "With timing" → lyrics_ml.srt.
  9. Video elements → End screen: വീഡിയോയുടെ അവസാന ~17 സെക്കൻഡിൽ (6:00–6:17, ലോഗോ end card ഭാഗം)
     Subscribe button + "Best for viewer"/ഒരു video element ചേർക്കുക.
 10. Visibility: Schedule (വൈകുന്നേരം 7–9 pm IST നല്ലതാണ്; വെള്ളിയാഴ്ച ജുമുഅ ദിവസം നല്ലൊരു തിരഞ്ഞെടുപ്പ്) അല്ലെങ്കിൽ Public.

STEP 2 — പബ്ലിഷ് ചെയ്ത ഉടനെ
  • pinned_comment_1_lyrics.txt comment ആയി പോസ്റ്റ് ചെയ്ത് ⋮ → Pin. (ഒരു സമയം ഒരു കമന്റ് മാത്രമേ pin ചെയ്യാനാകൂ.)
  • comment_2_photo_credits_with_links.txt വേറൊരു കമന്റായി (pin വേണ്ട) പോസ്റ്റ് ചെയ്യുക. ലിങ്കുകൾ കൂടുതലായതിനാൽ YouTube
    ചിലപ്പോൾ "review"-ന് പിടിച്ചുവെക്കാം; അങ്ങനെയാണെങ്കിൽ രണ്ടായി പകുതി വീതം പോസ്റ്റ് ചെയ്യുക.
  • വീഡിയോയുടെ ലിങ്ക് (Share → Copy link) എടുത്തുവെക്കുക — അടുത്ത ഘട്ടത്തിന്.

STEP 3 — 3 Shorts  (ഓരോന്നും വെവ്വേറെ ദിവസം: Day 1, Day 2, Day 3)
  1. Create → Upload videos → Short*_….mp4 (1080×1920, ≤3 മിനിറ്റ് → Shorts ആയി തിരിച്ചറിയും).
  2. title.txt (അവസാനം #Shorts ഉണ്ട്) ; description.txt-ൽ [PASTE FULL VIDEO LINK HERE] മാറ്റി ഫുൾ വീഡിയോയുടെ ലിങ്ക് ഇടുക.
  3. Details → "Related video" → ഫുൾ വീഡിയോ തിരഞ്ഞെടുക്കുക (Shorts കണ്ടവരെ ഫുൾ സോങ്ങിലേക്ക് എത്തിക്കും).
  4. Audience: Not made for kids · Category: Music · Language: Malayalam.
  5. cover.jpg: ഇൻസ്റ്റഗ്രാം/ഫേസ്ബുക്ക് റീൽസിന്റെ cover ആയി ഉപയോഗിക്കാം (YouTube Shorts-ന്റെ thumbnail മാറ്റാനുള്ള
     ഓപ്ഷൻ ചില ചാനലുകളിൽ ഇല്ല).  Instagram_Facebook_post_text.txt-ൽ അതിനുള്ള ക്യാപ്ഷൻ ഉണ്ട്.

ശ്രദ്ധിക്കേണ്ടത് (honest notes)
  • ഇത് Suno-ൽ ഉണ്ടാക്കിയ ഗാനമാണ്: Monetisation / commercial ഉപയോഗം ചെയ്യുന്നതിനു മുമ്പ് നിങ്ങളുടെ Suno plan-ന്റെ terms
    പരിശോധിക്കുക (free plan-ൽ ഉണ്ടാക്കിയ പാട്ടുകൾ സാധാരണയായി non-commercial ആണ്).
  • ഫുൾ വീഡിയോയിലെ ഫോട്ടോകൾ Wikimedia Commons (CC BY / CC BY-SA / CC0) ആണ്; വീഡിയോകൾ Mixkit license. attribution
    description-ലും കമന്റിലും ഉണ്ട് — ഇത് നീക്കം ചെയ്യരുത്. Reels-ൽ ഫോട്ടോ/ഫൂട്ടേജ് ഇല്ല (animated lyrics മാത്രം), അതിനാൽ അവയ്ക്ക് photo credit വേണ്ട.
  • കാലിഗ്രഫി pen-simulated (എഴുതുന്ന രീതിയിൽ ആനിമേറ്റ് ചെയ്തത്) ആണ്, യഥാർത്ഥ കൈ-എഴുത്തിന്റെ റെക്കോർഡിങ് അല്ല.
  • വീഡിയോയിൽ ഗാനത്തിന്റെ സ്വന്തം ശബ്ദം മാത്രമേ ഉള്ളൂ (പശ്ചാത്തല സംഗീതം/SFX ചേർത്തിട്ടില്ല).
"""
write(f"{KIT}/00_README_UPLOAD_STEPS.txt", README)
print("kit ready:", KIT)
