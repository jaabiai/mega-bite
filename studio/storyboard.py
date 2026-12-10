"""Shot list. Every shot is tied to a lyric line (or an instrumental passage) so the picture says what the line says."""
import json
T = json.load(open("/home/user/mega-bite/studio/timing.json"))
def ls(k, off=0.25): return round(T[k]["s"] - off, 2)

# (start_time, clip_id, in_point_s, motion, extra)   extra: speed, fy, fx, trans=(kind, secs), exp (stops), cool (0..1)
S = []
def shot(t, clip, ino=0.0, motion="push", **kw): S.append(dict(t=t, clip=clip, ino=ino, motion=motion, **kw))

# Footage: Mixkit clips (int ids) and CC photographs from Wikimedia Commons (str keys, see CREDITS.md).
# Everything shown is appropriate for an Islamic nasheed: no women, no other faiths' symbols.
# ---- Title / intro: rain, harmonium (no vocals until 22.9s)
shot(0.0,   20311, 3.0, "push", trans=("k", 2.0))                 # rain on glass
shot(8.6,   9595,  3.0, "still", speed=0.8, trans=("x", 2.0))     # mosque above the mist - title is written here
# ---- Intro vocal: nobody walks with you
shot(ls(0,0.25), 35426, 2.0, "push", trans=("x", 1.8))            # ആരും കൂടെ വരില്ല - a lone figure at dusk
shot(ls(1,0.25), "pirmard", 0, "push", fx=0.50, fy=0.52, fy1=0.64, trans=("x", 1.4))   # ആരും കൂടെ നിൽക്കില്ല - one man prays alone in a vast empty courtyard
shot(ls(2,0.25), "baqi_walk", 0, "push", fx=0.5, fy=0.62, trans=("x", 1.6))            # മണ്ണിലേക്ക് മടങ്ങുന്ന വഴിയിൽ - the road to al-Baqi'
shot(ls(3,0.25), "navy", 0, "push", fx=0.5, fy=0.55, trans=("x", 1.4))                 # നീയും ഒറ്റക്കല്ലേ - alone on a stone slab, in prayer
shot(47.9,  46762, 3.0, "still", trans=("x", 1.8))                # ആ... raised hand against the sky
shot(52.1,  28342, 0.0, "left", trans=("x", 1.8))
shot(56.0,  50867, 0.0, "rise", trans=("x", 1.8))
shot(62.0,  2846,  3.0, "push", trans=("x", 2.0))
# ---- Verse 1
shot(ls(7,0.3), "boy_smile", 0, "push", fx=0.5, fy=0.60, fy1=0.64, zoom=0.04, trans=("x", 1.6))   # ഇന്നലെ ചിരിച്ച മുഖം - a young Muslim's laughing face
shot(ls(8,0.3), "framed_pic", 0, "push", fx=0.5, fy=0.5, zoom=0.07, trans=("x", 2.2))   # ഇന്ന് ചിത്രമായി മാറി - the same smile, now a photograph on the wall
shot(ls(9,0.3), "eid_friends", 0, "push", fx=0.5, fy=0.22, fy1=0.27, zoom=0.06, trans=("x", 1.6)) # ഇന്നലെ സംസാരിച്ച ശബ്ദം - friends together, talking
shot(ls(10,0.3), "jz_b", 0, "push", fx=0.5, fy=0.62, zoom=0.10, trans=("x", 1.8))     # ഇന്ന് നിശബ്ദമായി - silent: the covered bier, the mourners
shot(ls(11,0.3), "door_sand", 0, "push", fx=0.5, fy=0.5, trans=("x", 1.6))             # സ്വപ്നങ്ങൾ സൂക്ഷിച്ച മുറികൾ - the rooms that kept dreams, silent and emptied
shot(ls(12,0.3), 28085, 0.0, "push", trans=("x", 1.4))            # മൗനമായി കരയുന്നു - weeping silently (rain)
shot(ls(13,0.25), "elder", 0, "push", fx=0.62, fy=0.46, zoom=0.10, trans=("x", 1.4))   # തിരിച്ചു വരില്ലെന്ന് അറിഞ്ഞിട്ടും - an old man who still waits
shot(ls(14,0.25), "door_sand", 0, "push", fx=0.585, fy=0.47, fx1=0.585, fy1=0.47, zoom=0.30, dim=0.95, trans=("x", 1.4))  # വാതിലുകൾ കാത്തിരിക്കുന്നു - the doors wait, open
# ---- Pre-chorus: your breath belongs to Allah
shot(ls(15,0.25), 34209, 0.0, "still", trans=("x", 1.4))          # ഓ മനുഷ്യാ - a man before the Quran
shot(ls(16,0.25), "dua_man", 0, "push", fx=0.5, fy=0.50, fy1=0.46, trans=("x", 1.2))   # നിന്റെ ശ്വാസം പോലും - hands raised: everything is asked of Him
shot(ls(17,0.45), "dua_sil", 0, "push", fx=0.55, fy=0.40, zoom=0.14, trans=("x", 1.4)) # നിനക്കുള്ളതല്ല - it is His, not yours
# ---- Pallavi 1
shot(ls(18,0.35), 900001, 0.0, "push", speed=0.62, zoom=0.08, trans=("x", 1.6))    # ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും - the eye closes
shot(ls(19,0.5),  40640, 2.0, "pull", trans=("x", 1.4))           # ഈ ലോകം പിന്നിലാകും - the world's lights left behind
shot(ls(20,0.3),  "baqi_mound", 0, "push", fx=0.40, fy=0.72, fx1=0.5, trans=("x", 1.4)) # മണ്ണ് മാത്രം ബാക്കിയാകും - only soil remains
shot(ls(21,0.3),  47899, 0.0, "push", trans=("x", 1.0))           # കരഞ്ഞു വന്ന ജീവിതം - a life that came crying
shot(ls(22,0.3),  "jz_e", 0, "push", fx=0.52, fy=0.58, zoom=0.14, trans=("x", 1.0))    # കരയിച്ചു മടങ്ങുമ്പോൾ - leaves others weeping at the janazah
shot(ls(23,0.3),  "qiyam", 0, "push", fx=0.62, fy=0.50, trans=("x", 1.0)) # കൂടെ വരുന്നത്
shot(ls(24,0.3),  "sajda", 0, "push", fx=0.55, fy=0.56, fy1=0.62, trans=("x", 1.2)) # അമലുകൾ മാത്രം - deeds: sujood
shot(158.4, 46741, 0.0, "push", cool=0.4, trans=("x", 2.0))       # ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും - the eye fades into darkness
# ---- Verse 2
shot(ls(26,0.25), 18296, 0.0, "push", trans=("x", 1.6))           # നീ സ്വന്തമെന്ന് പറഞ്ഞതെല്ലാം - everything you called yours (wealth)
shot(ls(27,0.25), 18263, 0.0, "push", trans=("x", 1.4))           # മറ്റൊരാളുടെ കൈകളിലാകും - poured into another's hands
shot(ls(28,0.3),  38406, 0.0, "push", trans=("x", 1.4))           # നീ "എന്റെത്" എന്ന് ചേർത്തുവെച്ചത് - what you hoarded as 'mine'
shot(ls(29,0.3),  9727,  0.0, "right", trans=("x", 1.4))          # ഓർമ്മയായി പൊടിഞ്ഞുപോകും - crumbles to dust
shot(ls(30,0.3),  46119, 0.0, "still", trans=("x", 1.4))          # രാത്രിയുടെ ഇരുട്ടിൽ - in the night's darkness
shot(ls(31,0.2),  "jan07", 0, "push", fx=0.5, fy=0.50, fy1=0.60, trans=("x", 1.0))   # ഖബർ നിന്നെ വിളിക്കുമ്പോൾ - the grave calls
shot(ls(32,0.3),  "taj", 0, "push", fx=0.52, fy=0.36, zoom=0.16, trans=("x", 0.8))   # പദവിയും പ്രശസ്തിയും - rank and fame: a great mausoleum
shot(ls(33,0.25), "baqi_9", 0, "push", fx=0.5, fy=0.70, trans=("x", 0.8))   # അവിടെ മൗനമാകും - fall silent there
# ---- Build up
shot(ls(34,0.2),  34188, 0.5, "push", trans=("x", 1.4))           # ഓ ഹൃദയമേ - a finger on the lines of the Quran
shot(ls(35,0.2),  52452, 0.0, "push", trans=("x", 1.2))           # തിരിച്ചു പോകേണ്ട വഴി - the road you must go back on
shot(ls(36,0.25), "quran_tn", 0, "push", fx=0.5, fy=0.5, trans=("x", 1.0))   # മറക്കരുത് - do not forget - the Quran
shot(ls(37,0.25), 29351, 0.0, "push", trans=("x", 1.6))           # ഈ ഭൂമി - this earth...
shot(ls(39,0.2),  4149,  0.0, "push", trans=("x", 1.6))           # ...is never your home - dunes, a place one passes through
# ---- Pallavi 2
shot(ls(40,0.3), 900001, 0.0, "push", speed=0.61, fx=0.5, fy=0.5, zoom=0.12, trans=("x", 1.6))   # ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും
shot(ls(41,0.4), 48202, 1.0, "still", trans=("x", 1.4))           # ഈ ശ്വാസം നിശബ്ദമാകും - the oxygen mask: this breath will fall silent
shot(ls(42,0.2), 34296, 0.0, "push", trans=("x", 1.2))            # ദുനിയാവിൻ ശബ്ദങ്ങൾ - the noises of the world
shot(ls(43,0.2), 11922, 4.0, "pull", trans=("x", 1.4))            # ദൂരെയായി മറയും - fade far away
shot(ls(44,0.3), 47899, 1.5, "push", cool=0.2, trans=("x", 1.4))  # കരഞ്ഞു വന്ന ജീവിതം
shot(ls(45,0.3), "jz_a", 0, "push", fx=0.5, fy=0.62, trans=("x", 1.4)) # കരയിച്ചു മടങ്ങുമ്പോൾ - the janazah prayer
shot(ls(46,0.3), "ikt2", 0, "push", fy=0.5, trans=("x", 1.2))     # കൂടെ വരുന്നത്
shot(ls(47,0.3), 34186, 4.0, "still", trans=("x", 1.2))           # അമലുകൾ മാത്രം
# ---- Bridge: dua
shot(ls(48,0.3), "dua_boy", 0, "push", fx=0.62, fy=0.5, zoom=0.14, trans=("x", 1.4))   # يا رب
shot(ls(49,0.3), "dua_tasbih", 0, "push", fx=0.5, fy=0.20, fy1=0.28, trans=("x", 1.4)) # إنا ضعفاء - we are weak: open hands
shot(ls(50,0.3), 4312, 0.0, "push", trans=("x", 1.4))             # فارحم قلوبنا
shot(ls(51,0.3), 11422, 0.0, "push", trans=("x", 1.2))            # يا الله
shot(ls(52,0.3), "pwindow", 0, "push", fx=0.45, fy=0.55, trans=("x", 1.4))  # لا تتركنا
shot(ls(53,0.3), "baqi_13", 0, "push", fx=0.5, fy=0.66, dim=0.8, trans=("x", 1.6))  # في ظلمة القبور
# ---- Verse 3
shot(ls(54,0.35), 46365, 0.0, "push", trans=("k", 1.6))           # അവസാന ശ്വാസം - the monitor: the last breath
shot(ls(55,0.3),  46365, 6.0, "push", trans=("x", 1.2))           # നെഞ്ചിൽ വിറക്കുമ്പോൾ - trembling in the chest
shot(ls(56,0.25), "jz_c", 0, "push", fx=0.5, fy=0.45, trans=("x", 1.4))  # ചുറ്റും നിൽക്കുന്നവർ പോലും - those standing around
shot(ls(57,0.25), "jz_d", 0, "push", fx=0.52, fy=0.45, zoom=0.14, trans=("x", 1.2))  # കണ്ണീരായി മാറും - turn to tears
shot(ls(58,0.25), "baqi_walk", 0, "push", fx=0.5, fy=0.40, zoom=0.18, trans=("x", 1.2))  # കൈ പിടിച്ചു നടന്നവർ - those who walked beside you
shot(ls(59,0.2),  9632,  0.0, "still", trans=("x", 1.0))          # ഖബറുവരെ വരില്ല - will not come as far as the grave
shot(ls(60,0.2),  "sajda", 0, "push", fx=0.55, fy=0.60, fx1=0.50, trans=("x", 1.2))  # സജ്ദയിൽ വീണ കണ്ണുനീർ
shot(ls(61,0.2),  34208, 0.0, "push", trans=("x", 1.6))           # നിന്നെ ചേർത്ത് നിൽക്കും
# ---- Emotional drop: the opening lines return, in the cold light
shot(ls(62,0.25), 35426, 8.0, "push", cool=0.5, trans=("x", 1.6))
shot(ls(63,0.2),  "pirmard", 0, "push", fx=0.50, fy=0.55, fy1=0.64, cool=0.5, trans=("x", 1.0))
shot(ls(64,0.2),  "baqi_walk", 0, "pull", fx=0.5, fy=0.62, cool=0.5, trans=("x", 1.0))
shot(ls(65,0.2),  "navy", 0, "push", fx=0.5, fy=0.55, cool=0.5, trans=("x", 1.0))
# ---- Final pallavi
shot(ls(66,0.25), 33934, 0.0, "still", trans=("x", 1.8))          # ഒരു ദിവസം - the hourglass at sunset
shot(ls(67,0.25), "azan_ear", 0, "push", fx=0.5, fy=0.22, zoom=0.10, trans=("x", 1.2))  # ഈ ശബ്ദം നിലക്കും - the voice that called the adhan
shot(ls(68,0.3),  "jan08", 0, "push", fx=0.5, fy=0.42, fy1=0.52, trans=("x", 1.2))  # ഈ ശരീരം മണ്ണാകും - to the soil
shot(ls(69,0.3),  "lions1", 0, "push", fx=0.35, fy=0.50, trans=("x", 1.2)) # പേരുകൾ മാഞ്ഞുപോകും - names fade away
shot(321.5, 46741, 0.0, "push", cool=0.4, trans=("x", 1.4))       # ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും - the eye fades into darkness
shot(ls(72,0.3),  40640, 8.0, "pull", trans=("x", 1.0))           # ഈ ലോകം പിന്നിലാകും
shot(ls(73,0.3),  "baqi_8", 0, "push", fx=0.55, fy=0.66, trans=("x", 1.0))  # മണ്ണ് മാത്രം ബാക്കിയാകും
shot(ls(74,0.3),  47899, 1.0, "push", trans=("x", 0.8))           # കരഞ്ഞു വന്ന ജീവിതം
shot(ls(75,0.3),  "jan06", 0, "push", fx=0.5, fy=0.5, trans=("x", 0.8)) # കരയിച്ചു മടങ്ങുമ്പോൾ
shot(ls(76,0.2),  11924, 40.0, "still", trans=("x", 0.8))         # കൂടെ വരുന്നത്
shot(ls(77,0.3),  34223, 1.5, "still", trans=("x", 1.0))          # അമലുകൾ മാത്രം - men in prayer
# ---- Outro
shot(ls(78,0.35), "baqi_10", 0, "push", fx=0.5, fy=0.68, trans=("x", 1.8))   # മണ്ണിന് താഴെ - beneath the soil
shot(ls(79,0.1),  "cem_a", 0, "push", fx=0.5, fy=0.55, trans=("x", 1.6))     # എല്ലാവരും ഒരുപോലെ - all alike
shot(ls(80,0.2),  "baqi_mosque", 0, "push", fx=0.5, fy=0.55, trans=("x", 1.6))   # ശേഷിക്കുന്നത്
shot(ls(81,0.4),  "sajda", 0, "push", fx=0.55, fy=0.56, fy1=0.60, zoom=0.14, trans=("x", 1.8))  # ചെയ്ത അമലുകൾ മാത്രം

END_AUDIO = 363.62
END_VIDEO = 369.5   # tail for end card, silence after the song fades

def clip_durs():
    import subprocess
    d = {}
    for s in S:
        c = s["clip"]
        if c in d: continue
        if isinstance(c, str): d[c] = 1e9; continue
        r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"/tmp/claude-0/s/988578884311/scratchpad/work/clips/{c}.mp4"],capture_output=True,text=True)
        d[c] = float(r.stdout.strip())
    return d

def finalize():
    """Fill in end times, speed so the clip never runs out."""
    d = clip_durs()
    for i, s in enumerate(S):
        nxt = S[i+1] if i+1 < len(S) else None
        s["t_end"] = nxt["t"] if nxt else END_VIDEO
        ov = (nxt["trans"][1] / 2) if nxt else 0
        s.setdefault("trans", ("x", 1.2))
        s.setdefault("speed", 1.0)
        need = s["t_end"] + ov - s["t"] + s["trans"][1]/2
        avail = d[s["clip"]] - s["ino"] - 0.1
        sp = s["speed"]
        if need * sp > avail:
            s["speed"] = max(0.5, avail / need)
            s["warn"] = f"slowed {sp:.2f}->{s['speed']:.2f}"
        s["need"] = need
    return S

if __name__ == "__main__":
    finalize()
    for i, s in enumerate(S):
        print(f"{i:2d} t={s['t']:7.2f}-{s['t_end']:7.2f} clip={s['clip']:<6} in={s['ino']:5.1f} sp={s['speed']:.2f} {s['motion']:<5} {s.get('warn','')}")
