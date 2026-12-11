"""Per-reel attribution + suggested post text.  python3 make_reel_credits.py OUT.txt"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_reel as RR
W = "/tmp/claude-0/s/988578884311/scratchpad/work/"
meta = json.load(open(W + "photos/meta.json")); meta.update(json.load(open(W + "photos/meta_used.json")))
fix = {"taj": "CC BY-SA 3.0"}
LURL = {"CC BY 4.0": "by/4.0", "CC BY-SA 4.0": "by-sa/4.0", "CC BY 2.0": "by/2.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY-SA 3.0": "by-sa/3.0"}
def row(k):
    m = meta[k]; lic = fix.get(k, m["lic"])
    t = re.sub(r"\.(jpe?g|png)$", "", m["title"], flags=re.I)
    a = re.sub(r"^\[?https?://\S+\s*", "", m["artist"]).strip("[] ") or m["artist"]
    a = re.sub(r"\s*\(2003–\)", "", a)
    a = {"door_sand": "James Kerwin", "elder": "François Zeller"}.get(k, a)
    return t, a, lic, m["page"]
HOOK = {
 1: ("ഇന്നലെ ചിരിച്ച മുഖം… ഇന്ന് ചിത്രമായി മാറി…", "#മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #മിറായസ്റ്റുഡിയോ #മരണം #ആഖിറത്ത് #ഇസ്ലാമിക്ഗാനം #Nasheed #Akhirah #Reminder"),
 2: ("ഓ മനുഷ്യാ… നിന്റെ ശ്വാസം പോലും നിനക്കുള്ളതല്ല… ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും…", "#മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #മിറായസ്റ്റുഡിയോ #ഓർമ്മപ്പെടുത്തൽ #ആഖിറത്ത് #Nasheed #Akhirah #Reminder"),
 3: ("يا رب… إنا ضعفاء… فارحم قلوبنا — കൈ പിടിച്ചു നടന്നവർ ഖബറുവരെ വരില്ല… സജ്ദയിൽ വീണ കണ്ണുനീർ മാത്രം നിന്നെ ചേർത്ത് നിൽക്കും", "#യാറബ്ബ് #ദുആ #മിറായസ്റ്റുഡിയോ #മണ്ണിലേക്ക്മടങ്ങുംമുമ്പേ #Dua #Nasheed #Akhirah"),
}
THEME = {
 1: "Theme: old projector film - yesterday runs in warm colour, today freezes and drains to grey, the voice goes flat, rain on the glass.",
 2: "Theme: night sky - a breath that leaves, eyelids closing, the world falling away, a life as a shooting star, one golden star (the deeds).",
 3: "Theme: light through a carved lattice window - the du'a, the grave's darkness, a heartbeat, people as orbs that become tears, a golden tear of sujood.",
}
out = ["All three reels are lyric reels: no stock footage or photographs. Background animation is generated for this song; audio is the song's own track only.", ""]
for n in (1, 2, 3):
    spec = RR.REELS[n]; hook, tags = HOOK[n]
    out.append(f"=== {spec['slug']}  (song {spec['a']:.2f}-{spec['b']:.2f} s, {spec['b']-spec['a']+RR.TAIL:.1f} s) ===")
    out.append(THEME[n])
    out.append(f"Hook: {hook}\nSuggested post text:\n{hook}\n\nമണ്ണിലേക്ക് മടങ്ങും മുമ്പേ — മിറായ സ്റ്റുഡിയോ · പൂർണ്ണ ഗാനം Mirayastudio YouTube ചാനലിൽ\n{tags}\n")
open(sys.argv[1], "w").write("\n".join(out)); print("\n".join(out))
