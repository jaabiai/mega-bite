"""Generate CREDITS.md and the YouTube description from the shots actually used in storyboard.py.
usage: python3 make_credits.py OUT_DIR   (reads the work-dir metadata gathered while sourcing footage)"""
import json, re, sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import storyboard as SB
W = "/tmp/claude-0/s/988578884311/scratchpad/work/"
out = sys.argv[1]
SB.finalize()
ids = sorted({s["clip"] for s in SB.S if isinstance(s["clip"], int)} - {900001} | {17702})
keys = sorted({s["clip"] for s in SB.S if isinstance(s["clip"], str)} - {"framed_pic"})
# --- Mixkit titles/slugs
db = {}
for f in ("mixkit_db.json", "mixkit2_db.json"):
    if os.path.exists(W + f): db.update(json.load(open(W + f)))
for f in glob.glob(W + "mixkit*/*.html"):
    h = open(f).read()
    for m in re.finditer(r'"@type":"VideoObject","@id":"https://mixkit.co/free-stock-video/([a-z0-9\-]+)-(\d+)/#video","name":"([^"]+)"', h):
        db.setdefault(m.group(2), dict(id=m.group(2), slug=m.group(1), name=m.group(3)))
rows = []
for i in ids:
    d = db.get(str(i))
    rows.append(f"| {i} | {d['name'] if d else '?'} | https://mixkit.co/free-stock-video/{d['slug']}-{i}/ |" if d else f"| {i} | ? | ? |")
# --- Commons photographs
meta = json.load(open(W + "photos/meta.json")); meta.update(json.load(open(W + "photos/meta_used.json")))
fix = {"taj": "CC BY-SA 3.0"}
def lic_of(k):
    l = fix.get(k, meta[k]["lic"]); return l
need, free = [], []
for k in keys:
    m = meta[k]; lic = lic_of(k)
    t = re.sub(r"\.(jpe?g|png)$", "", m["title"], flags=re.I)
    a = re.sub(r"^\[?https?://\S+\s*", "", m["artist"]).strip("[] ") or m["artist"]
    a = re.sub(r"\s*\(2003–\)", "", a)
    a = {"door_sand": "James Kerwin", "elder": "François Zeller"}.get(k, a)
    row = dict(key=k, file=m["title"], title=t, artist=a, lic=lic, page=m["page"])
    (free if re.search(r"CC0|[Pp]ublic|PD", lic) else need).append(row)
LURL = {"CC BY 4.0": "by/4.0", "CC BY-SA 4.0": "by-sa/4.0", "CC BY 2.0": "by/2.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY-SA 3.0": "by-sa/3.0"}
def lurl(l): return f"https://creativecommons.org/licenses/{LURL.get(l, 'by-sa/4.0')}/"
blk = ["Photographs via Wikimedia Commons:"]
for r in need: blk.append(f'- "{r["title"]}" by {r["artist"]} — {r["lic"]} ({lurl(r["lic"])}) — {r["page"]}')
blk.append("- CC0 / public-domain images (no attribution required): " + "; ".join(f'{r["title"]} ({r["artist"]})' for r in free))
blk.append("Photographs were graded, cropped and slowly animated for this film. The framed portrait on the wall is a monochrome treatment of \"" + [r for r in need if r["key"] == "boy_smile"][0]["title"] + "\" (same attribution).")
block = "\n".join(blk)
md = f"""# Footage & photo credits — "മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ" lyric video (final)

Audio: the song's own Suno-generated track only (plus the channel intro's own sound) — no added music or sound effects.

## Stock video — Mixkit

From https://mixkit.co under the Mixkit Stock Video Free License (free for commercial use, attribution not required). Listed for the producer's records. (The "eye closing" shot is a slowed edit of Mixkit 17702.)

| Mixkit ID | Title | URL |
|---|---|---|
""" + "\n".join(rows) + """

## Photographs — Wikimedia Commons

Attribution is REQUIRED for the CC BY / CC BY-SA photographs. Paste the block below into the YouTube description.

| Key | File | Author | Licence | Page |
|---|---|---|---|---|
""" + "\n".join(f'| {r["key"]} | {r["file"]} | {r["artist"]} | {r["lic"]} | {r["page"]} |' for r in need + free) + f"""

### YouTube description — attribution block

```
{block}
```

## Channel assets and opening credits

- Logo: Mirayastudio circular logo supplied by the channel owner (`studio/assets/logo/logo.png`, cut from the supplied PNG). Used as the top-right watermark and on the end card.
- Intro: 8-second channel intro supplied by the channel owner (HLG 4K, converted to SDR 1080p/24). Its own sound is kept. Cleaned for this release: the large tagline's spelling was corrected to "A REFLECTION FOR THE HEART" and the generator's small corner mark was removed (frame-by-frame inpainting + re-typeset tagline; see `studio/intro_fix/fix_intro.py`).
- Opening credits (on screen, before the first lyric): Miraya Studio presents · Lyrics: Jabir Varikkodan · Sung by: Miraya · Editing: Jabir Varikkodan.
- End card: logo + "Visuals · Mixkit · Wikimedia Commons contributors".
"""
open(os.path.join(out, "CREDITS.md"), "w").write(md)
desc = f"""TITLE (also the file name):
മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ

DESCRIPTION (paste below):
------------------------------------------------------------
മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ
Miraya Studio — A Reflection for the Heart

Presented by: Miraya Studio
Lyrics: Jabir Varikkodan
Sung by: Miraya
Editing: Jabir Varikkodan

Stock footage: Mixkit (https://mixkit.co, Mixkit Stock Video Free License)
{block}
"""
open(os.path.join(out, "YouTube_Title_and_Description.txt"), "w").write(desc)
print(len(ids), "mixkit;", len(need), "attribution;", len(free), "free")
