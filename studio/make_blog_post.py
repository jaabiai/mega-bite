"""Blogger post for the song lyrics.  python3 make_blog_post.py OUTDIR [--local]
Writes OUTDIR/post.html (paste into Blogger -> HTML view), title / labels / search description / permalink text files,
youtube_embed.html (insert once the video is uploaded) and copies the images.  --local = images referenced from disk (preview only).
Lyrics come from the upload kit's lyrics comment, so the blog, the YouTube comment and the subtitles are one source of truth."""
import sys, os, re, html, shutil, json
HERE = os.path.dirname(os.path.abspath(__file__))
OUTROOT = os.path.abspath(os.path.join(HERE, "..", "output"))
OUT = sys.argv[1]; LOCAL = "--local" in sys.argv
IMG_BASE = "https://raw.githubusercontent.com/jaabiai/mega-bite/claude/clever-bohr-2c74o8/blog/images/"
IMG_DIR = os.path.abspath(os.path.join(HERE, "..", "blog", "images"))
TITLE = "മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ"
POST_TITLE = f"{TITLE} – വരികൾ (Lyrics) | മലയാളം ഇസ്ലാമിക ഗാനം"
e = html.escape
def img(name): return (os.path.join(IMG_DIR, name) if LOCAL else IMG_BASE + name)
def has_ar(s): return re.search(r"[؀-ۿ]", s) is not None

# ---------------------------------------------------------------- lyrics (single source: the upload kit's lyrics comment)
raw = open(os.path.join(OUTROOT, "YouTube_Upload_Kit/1_LONG_VIDEO/pinned_comment_1_lyrics.txt"), encoding="utf-8").read().strip()
blocks = [b.strip() for b in re.split(r"\n\s*\n", raw)]
blocks = blocks[1:]                                                   # drop the "വരികൾ / Lyrics —" header
note = next(b for b in blocks if b.startswith("(വരികൾ ആവർത്തിക്കുന്നു"))
stanzas = blocks[:blocks.index(note)]
assert len(stanzas) == 11 and not any("Lyrics" in s for s in stanzas), len(stanzas)

def stanza_html(b):
    lines = [e(l.strip()) for l in b.split("\n") if l.strip()]
    if has_ar(b):
        return ('<p dir="rtl" lang="ar" style="text-align:center;font-size:1.3em;line-height:2.1;margin:0 0 1.6em;color:#8a5a12;">'
                + "<br>".join(lines) + "</p>")
    return '<p style="margin:0 0 1.6em;">' + "<br>".join(lines) + "</p>"

LY = "\n".join(stanza_html(b) for b in stanzas)

def verse(ar, ml, ref):
    return (f'<blockquote style="margin:1.2em 0;padding:.9em 1.2em;border-left:4px solid #c8963e;background:#faf5ea;border-radius:6px;">'
            f'<p dir="rtl" lang="ar" style="text-align:right;font-size:1.35em;line-height:2.1;margin:0 0 .5em;">{ar}</p>'
            f'<p style="margin:0 0 .3em;">{ml}</p><p style="margin:0;font-size:.85em;color:#7a6a4a;">— {ref}</p></blockquote>')

def h2(t): return f'<h2 style="margin:1.8em 0 .6em;padding-bottom:.25em;border-bottom:2px solid #e6d3a8;color:#5a3d0c;">{t}</h2>'
def h3(t): return f'<h3 style="margin:1.5em 0 .4em;color:#7a5314;">{t}</h3>'
def P(t): return f'<p style="margin:0 0 1em;">{t}</p>'

info = [("ഗാനം", TITLE), ("വരികൾ", "ജാബിർ വരിക്കോടൻ (Jabir Varikkodan)"), ("ആലാപനം", "മിറായ (Miraya)"),
        ("എഡിറ്റിംഗ്", "ജാബിർ വരിക്കോടൻ"), ("അവതരണം", "മിറായ സ്റ്റുഡിയോ (Miraya Studio)"),
        ("ഭാഷ", "മലയാളം · അറബി (ദുആ ഭാഗം)"), ("വിഷയം", "മരണം · ഖബർ · ആഖിറത്ത് · ദുആ"), ("ദൈർഘ്യം", "ഏകദേശം 6 മിനിറ്റ്")]
INFO = ('<table style="border-collapse:collapse;width:100%;margin:1em 0 1.6em;font-size:.95em;">'
        + "".join(f'<tr><td style="padding:.45em .8em;border:1px solid #e6d3a8;background:#faf5ea;width:32%;font-weight:bold;">{e(k)}</td>'
                  f'<td style="padding:.45em .8em;border:1px solid #e6d3a8;">{e(v)}</td></tr>' for k, v in info) + "</table>")

cards = [("quote_1_innale_chirichamukham.jpg", "ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി…"),
         ("quote_2_o_manushya.jpg", "ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല…"),
         ("quote_3_ya_rabb.jpg", "يا رب… لا تتركنا في ظلمة القبور")]
GALLERY = ('<div style="display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin:1em 0 1.6em;">'
           + "".join(f'<figure style="margin:0;flex:1 1 200px;max-width:230px;text-align:center;"><img src="{img(f)}" alt="{e(c)} — {e(TITLE)}, മിറായ സ്റ്റുഡിയോ" '
                     f'width="720" height="1280" loading="lazy" style="width:100%;height:auto;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.25);">'
                     f'<figcaption style="font-size:.8em;color:#7a6a4a;margin-top:.4em;">{e(c)}</figcaption></figure>' for f, c in cards) + "</div>")

BODY = f"""<div style="font-size:18px;line-height:1.95;max-width:760px;margin:0 auto;">
<p style="margin:0 0 1.2em;"><img src="{img('hero_mannilekku_madangum_mumpe.jpg')}" alt="{e(TITLE)} – മലയാളം ഇസ്ലാമിക ഗാനം, മിറായ സ്റ്റുഡിയോ" width="1200" height="630" style="width:100%;height:auto;border-radius:10px;"></p>

{P("<b>ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി…</b>")}
{P("മരണത്തെയും ഖബറിനെയും ആഖിറത്തെയും ഹൃദയത്തോട് ചേർത്ത് ഓർമ്മപ്പെടുത്തുന്ന ഒരു മലയാളം ഇസ്ലാമിക ഗാനമാണ് “" + e(TITLE) + "”. മിറായ സ്റ്റുഡിയോ അവതരിപ്പിക്കുന്ന ഈ ഗാനത്തിന്റെ പൂർണ്ണ വരികളും, ഓരോ ഭാഗത്തിന്റെയും ആശയവും ഇവിടെ വായിക്കാം.")}

{h2("ഗാനത്തെക്കുറിച്ച്")}
{INFO}

{h2("വരികൾ")}
<div style="padding:.2em 0 .2em 1.2em;border-left:4px solid #e6d3a8;">
{LY}
<p style="margin:0 0 1em;font-size:.85em;color:#7a6a4a;">{e(note.strip("()"))}</p>
</div>

{h2("വരികൾ ചിത്രങ്ങളായി")}
{P("ഇഷ്ടപ്പെട്ട വരികൾ സുഹൃത്തുക്കൾക്ക് അയച്ചുകൊടുക്കാൻ ഈ ചിത്രങ്ങൾ സേവ് ചെയ്യാം.")}
{GALLERY}

{h2("വരികളിലൂടെ ഒരു ചിന്ത")}

{h3("1. ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രം")}
{P("ഒരാൾ പോയിക്കഴിഞ്ഞാൽ ബാക്കിയാകുന്നത് ചുമരിൽ തൂങ്ങുന്ന ഒരു ഫോട്ടോയും ഫോണിൽ സൂക്ഷിച്ച ഒരു ശബ്ദസന്ദേശവുമാണ്. ഇന്നലെ വരെ സംസാരിച്ചവർ ഇന്ന് ഓർമ്മകളാകുമ്പോൾ, “ഞാനും ഒരു ദിവസം ഇങ്ങനെ ഒരു ഓർമ്മയാകും” എന്ന് ഓരോരുത്തരും ഉള്ളിൽ പറഞ്ഞുപോകും. ഗാനത്തിന്റെ ആദ്യ ഭാഗം ആ ഞെട്ടലിൽ നിന്നാണ് തുടങ്ങുന്നത്. തിരിച്ചുവരില്ലെന്ന് അറിഞ്ഞിട്ടും വാതിലുകൾ കാത്തിരിക്കുന്നു എന്ന വരി ആ ശൂന്യതയാണ് പറയുന്നത്.")}

{h3("2. ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല")}
{P("ഓരോ ശ്വാസവും അല്ലാഹു നമ്മളെ ഏൽപ്പിച്ച ഒരു അമാനത്താണ്. അത് തിരിച്ചെടുക്കുന്ന സമയം ആർക്കും മുൻകൂട്ടി അറിയില്ല. ഖുർആൻ ഇക്കാര്യം വ്യക്തമായി ഓർമ്മപ്പെടുത്തുന്നു:")}
{verse("كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ ۗ وَإِنَّمَا تُوَفَّوْنَ أُجُورَكُمْ يَوْمَ الْقِيَامَةِ", "ഓരോ ദേഹവും മരണം രുചിക്കുന്നതാണ്; ഖിയാമത്ത് നാളിൽ നിങ്ങളുടെ പ്രതിഫലങ്ങൾ നിങ്ങൾക്ക് പൂർണ്ണമായി നൽകപ്പെടുകയും ചെയ്യും. (ആശയ വിവർത്തനം)", "സൂറത്ത് ആലു ഇംറാൻ 3:185")}

{h3("3. നീ സ്വന്തമെന്ന് പറഞ്ഞതെല്ലാം… കൂടെ വരുന്നത് അമലുകൾ മാത്രം")}
{P("പേരും പദവിയും സമ്പത്തും “എന്റേത്” എന്ന് ചേർത്തുവെച്ചതെല്ലാം മറ്റൊരാളുടെ കൈകളിലേക്ക് പോകും. ഈ ആശയം നബി ﷺ ഇങ്ങനെ പഠിപ്പിച്ചിട്ടുണ്ട്:")}
{verse("يَتْبَعُ الْمَيِّتَ ثَلاَثَةٌ، فَيَرْجِعُ اثْنَانِ وَيَبْقَى مَعَهُ وَاحِدٌ؛ يَتْبَعُهُ أَهْلُهُ وَمَالُهُ وَعَمَلُهُ، فَيَرْجِعُ أَهْلُهُ وَمَالُهُ، وَيَبْقَى عَمَلُهُ", "മരിച്ചവനെ മൂന്നു കാര്യങ്ങൾ പിന്തുടരും: അവന്റെ കുടുംബം, സമ്പത്ത്, കർമ്മം. കുടുംബവും സമ്പത്തും തിരിച്ചുപോകും; കർമ്മം മാത്രം അവനോടൊപ്പം ശേഷിക്കും. (ആശയ വിവർത്തനം)", "സ്വഹീഹുൽ ബുഖാരി 6514, സ്വഹീഹ് മുസ്‌ലിം 2960")}
{P("ഗാനത്തിലെ “കൂടെ വരുന്നത് അമലുകൾ മാത്രം” എന്ന വരിയിൽ പ്രതിഫലിക്കുന്നത് ഈ ഹദീസിന്റെ ആശയമാണ്.")}

{h3("4. ഓ ഹൃദയമേ… ഈ ഭൂമി നിന്റെ വീടല്ല")}
{P("ദുൻയാവ് ഒരു യാത്രയ്ക്കിടയിലെ വിശ്രമസ്ഥലം മാത്രമാണ്. യഥാർത്ഥ വീട് ആഖിറത്താണ്. അതുകൊണ്ടാണ് നബി ﷺ ഇബ്നു ഉമർ (റ)നോട് പറഞ്ഞത്:")}
{verse("كُنْ فِي الدُّنْيَا كَأَنَّكَ غَرِيبٌ أَوْ عَابِرُ سَبِيلٍ", "ഈ ദുൻയാവിൽ നീ ഒരു അപരിചിതനെപ്പോലെയോ വഴിയാത്രക്കാരനെപ്പോലെയോ ആയിരിക്കുക. (ആശയ വിവർത്തനം)", "സ്വഹീഹുൽ ബുഖാരി, കിതാബുർ രിഖാഖ്")}

{h3("5. സജ്ദയിൽ വീണ കണ്ണുനീർ")}
{P("അവസാന ശ്വാസം നെഞ്ചിൽ വിറയ്ക്കുമ്പോൾ ചുറ്റും നിൽക്കുന്നവരും കണ്ണീരിലാകും. കൈ പിടിച്ചു നടന്നവർ ഖബറിന്റെ വാതിൽ വരെ മാത്രമേ വരൂ. അപ്പോൾ ബാക്കിയാകുന്നത് സുജൂദിൽ ഒഴുക്കിയ കണ്ണുനീരാണ്. ഒരു അടിമ തന്റെ റബ്ബിനോട് ഏറ്റവും അടുത്തിരിക്കുന്നത് സുജൂദിലാണെന്ന് ഹദീസിൽ വന്നിട്ടുണ്ട്:")}
{verse("أَقْرَبُ مَا يَكُونُ الْعَبْدُ مِنْ رَبِّهِ وَهُوَ سَاجِدٌ فَأَكْثِرُوا الدُّعَاءَ", "അടിമ തന്റെ റബ്ബിനോട് ഏറ്റവും അടുത്തിരിക്കുന്നത് സുജൂദിലായിരിക്കുമ്പോഴാണ്; അതിനാൽ (അതിൽ) ധാരാളം ദുആ ചെയ്യുക. (ആശയ വിവർത്തനം)", "സ്വഹീഹ് മുസ്‌ലിം 482")}

{h3("6. ഹൃദയം തുറന്ന ദുആ")}
{P("ഗാനത്തിന്റെ ഹൃദയഭാഗം ഈ ചെറിയ ദുആയാണ്:")}
{verse("يَا رَبّ… إِنَّا ضُعَفَاءُ… فَارْحَمْ قُلُوبَنَا — يَا اللّٰه… لَا تَتْرُكْنَا فِي ظُلْمَةِ الْقُبُورِ", "“എന്റെ റബ്ബേ, ഞങ്ങൾ ദുർബലരാണ്; ഞങ്ങളുടെ ഹൃദയങ്ങളോട് കരുണ കാണിക്കണമേ. അല്ലാഹുവേ, ഖബറുകളുടെ ഇരുട്ടിൽ ഞങ്ങളെ ഒറ്റയ്ക്കാക്കല്ലേ.”", "ഗാനത്തിലെ ദുആ")}

{h2("ഇത് ഒരു ഓർമ്മപ്പെടുത്തലാണ്, ഭയപ്പെടുത്തലല്ല")}
{P("മരണത്തെ ഓർക്കുന്നത് നിരാശയിലേക്കുള്ള ക്ഷണമല്ല; ഇന്നത്തെ ദിവസത്തെ അർത്ഥപൂർണ്ണമാക്കാനുള്ള ക്ഷണമാണ്. ഈ ഗാനം കേട്ടുതീരുമ്പോൾ ചെറിയൊരു നന്മ ചെയ്തുതുടങ്ങാം:")}
<ul style="margin:0 0 1.2em 1.2em;padding:0;">
<li>ഒരു നമസ്കാരം കൃത്യസമയത്ത് നിർവഹിക്കുക</li>
<li>ഒരു ചെറിയ സ്വദഖ ചെയ്യുക</li>
<li>ആരോടെങ്കിലും ക്ഷമ ചോദിക്കുക, അല്ലെങ്കിൽ മാപ്പ് നൽകുക</li>
<li>മരിച്ചുപോയവർക്കും ജീവിച്ചിരിക്കുന്ന ഉപ്പയ്ക്കും ഉമ്മയ്ക്കും വേണ്ടി ദുആ ചെയ്യുക</li>
</ul>
{P("മനുഷ്യൻ മരിച്ചാൽ അവന്റെ കർമ്മങ്ങൾ മുറിഞ്ഞുപോകും; നിലനിൽക്കുന്ന ദാനധർമ്മം, ഉപകാരപ്രദമായ അറിവ്, തനിക്കുവേണ്ടി പ്രാർത്ഥിക്കുന്ന സൽസന്താനം എന്നീ മൂന്ന് കാര്യങ്ങളൊഴികെ എന്ന് നബി ﷺ പഠിപ്പിച്ചിട്ടുണ്ട് (സ്വഹീഹ് മുസ്‌ലിം, കിതാബുൽ വസിയ്യ).")}
{P("ഗാനം ഇഷ്ടപ്പെട്ടെങ്കിൽ ഈ പോസ്റ്റ് സുഹൃത്തുക്കൾക്ക് ഷെയർ ചെയ്യുക. വരികൾക്കൊപ്പം ഒരു “ആമീൻ” കമന്റ് ചെയ്യാനും മറക്കരുത്. 🤲")}

{h2("About this song (English)")}
{P("<i>“" + e(TITLE) + "”</i> (Mannilekku Madangum Mumpe — “Before We Return to the Soil”) is a Malayalam Islamic song about death, the grave and the Hereafter, presented by Miraya Studio. Lyrics by Jabir Varikkodan, sung by Miraya, edited by Jabir Varikkodan. It reminds us that the face that smiled yesterday becomes a picture today, and that only our good deeds accompany us to the grave. The full Malayalam lyrics are above; the song ends with a short Arabic du‘a — “Ya Rabb, we are weak, so have mercy on our hearts.”")}

<hr style="border:0;border-top:1px solid #e6d3a8;margin:1.8em 0 1em;">
<p style="font-size:.85em;color:#7a6a4a;">ലിറിക്സ്: ജാബിർ വരിക്കോടൻ · ആലാപനം: മിറായ · എഡിറ്റിംഗ്: ജാബിർ വരിക്കോടൻ · അവതരണം: മിറായ സ്റ്റുഡിയോ — A Reflection for the Heart<br>ഈ പോസ്റ്റിലെ ചിത്രങ്ങൾ മിറായ സ്റ്റുഡിയോ സ്വന്തമായി തയ്യാറാക്കിയതാണ്.</p>
</div>"""

LABELS = ["മലയാളം ഇസ്ലാമിക ഗാനം", "വരികൾ", "Lyrics", "Malayalam Islamic Song", "മരണം", "ആഖിറത്ത്", "ദുആ", "Miraya Studio"]
DESC = f"“{TITLE}” മലയാളം ഇസ്ലാമിക ഗാനത്തിന്റെ പൂർണ്ണ വരികളും ആശയവും — മരണം, ഖബർ, ആഖിറത്ത് ഓർമ്മപ്പെടുത്തൽ. മിറായ സ്റ്റുഡിയോ."
assert len(DESC) <= 150, len(DESC)
PERMALINK = "mannilekku-madangum-mumpe-lyrics"
EMBED = ('<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;margin:0 0 1.4em;border-radius:10px;">'
         '<iframe src="https://www.youtube.com/embed/VIDEO_ID" title="' + e(TITLE) + '" frameborder="0" '
         'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen '
         'style="position:absolute;top:0;left:0;width:100%;height:100%;"></iframe></div>')

os.makedirs(OUT, exist_ok=True)
def w(name, t): open(os.path.join(OUT, name), "w", encoding="utf-8").write(t.strip() + "\n")
w("post.html", BODY); w("post_title.txt", POST_TITLE); w("labels.txt", ", ".join(LABELS))
w("search_description.txt", DESC); w("permalink.txt", PERMALINK); w("youtube_embed_snippet.html", EMBED)
json.dump({"kind": "blogger#post", "title": POST_TITLE, "content": BODY, "labels": LABELS}, open(os.path.join(OUT, "post_api.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("post.html", len(BODY), "chars | stanzas", len(stanzas), "| desc", len(DESC), "chars")
