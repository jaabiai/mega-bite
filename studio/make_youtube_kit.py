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

A Malayalam Islamic song on death, the grave and the Hereafter — a reminder before we return to the soil. Lyric film with animated pen-written Malayalam & Arabic calligraphy.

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
SHORT_FOOT = "\n\nമണ്ണിലേക്ക് മടങ്ങും മുമ്പേ — Miraya Studio\nLyrics: Jabir Varikkodan · Sung by: Miraya · Editing: Jabir Varikkodan\nAnimated lyric reel — no stock footage or photographs."

# ------------------------------------------------------------------ write everything
if os.path.exists(KIT): shutil.rmtree(KIT)
L = f"{KIT}/1_LONG_VIDEO"; S = f"{KIT}/2_SHORTS"
write(f"{L}/title.txt", TITLE)
write(f"{L}/description.txt", DESC)
write(f"{L}/tags.txt", tags_txt)
write(f"{L}/pinned_comment_1_lyrics.txt", PIN1)
def _safe_url(m):
    # percent-encode ( ) and non-ASCII so YouTube's auto-linker keeps the whole URL
    from urllib.parse import quote
    return quote(m.group(0), safe=":/%?=&#_-.,~+")
full_credits = re.sub(r" \(https://creativecommons[^)]*\)", "", full_credits)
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
for sl, *_ in SHORTS:
    n_ = sl.split("_")[0].replace("Short", "")
    slug = sl.split("_", 1)[1]
    put(os.path.join(OUTROOT, "reels", f"Reel{n_}_{slug}.mp4"), f"{S}/{sl}/{sl}.mp4")
    put(os.path.join(OUTROOT, "reels", f"Reel{n_}_cover.jpg"), f"{S}/{sl}/cover.jpg")
put(os.path.join(OUTROOT, "reels", "REELS_Post_Text_and_Credits.txt"), f"{S}/Instagram_Facebook_post_text.txt")


SEP = "\n\n" + "=" * 70 + "\n"
def rd(path): return open(path, encoding="utf-8").read().strip()
parts = [("1) TITLE", rd(f"{L}/title.txt")), ("2) DESCRIPTION", rd(f"{L}/description.txt")), ("3) TAGS (comma separated)", rd(f"{L}/tags.txt")),
         ("4) COMMENT 1 — lyrics (post, then Pin)", rd(f"{L}/pinned_comment_1_lyrics.txt")),
         ("5) COMMENT 2 — photo credits (post, do not pin)", rd(f"{L}/comment_2_photo_credits_with_links.txt"))]
for sl, title, desc, tags in SHORTS:
    parts.append((f"{sl.split('_')[0].upper()} TITLE", rd(f"{S}/{sl}/title.txt")))
    parts.append((f"{sl.split('_')[0].upper()} DESCRIPTION", rd(f"{S}/{sl}/description.txt")))
write(f"{KIT}/UPLOAD_COPY_PASTE.txt", SEP.join(f"##### {h}\n\n{b}" for h, b in parts))
print("kit ready:", KIT)
