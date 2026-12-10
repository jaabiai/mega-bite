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
# ---- Intro vocal
shot(ls(0,0.25), 35426, 2.0, "push", trans=("x", 1.8))            # ആരും കൂടെ വരില്ല - a lone figure at dusk
shot(ls(1,0.25), "pirmard", 0, "push", fx=0.50, fy=0.52, fy1=0.64, trans=("x", 1.4))   # ആരും കൂടെ നിൽക്കില്ല - an old man prays alone
shot(ls(2,0.25), "baqi_walk", 0, "push", fx=0.5, fy=0.62, trans=("x", 1.6))            # മണ്ണിലേക്ക് മടങ്ങുന്ന വഴിയിൽ - the road to al-Baqi'
shot(ls(3,0.25), 33968, 0.0, "push", trans=("x", 1.4))            # നീയും ഒറ്റക്കല്ലേ - alone on the bench
shot(47.9,  46762, 3.0, "still", trans=("x", 1.8))                # ആ... raised hand against the sky (dua)
shot(52.1,  28342, 0.0, "left", trans=("x", 1.8))
shot(56.0,  50867, 0.0, "rise", trans=("x", 1.8))
shot(62.0,  2846,  3.0, "push", trans=("x", 2.0))
# ---- Verse 1
shot(ls(7,0.3), 21449, 0.4, "push", fy=0.38, trans=("x", 1.8))    # yesterday's face -> a photograph
shot(ls(9,0.3), 52199, 0.0, "right", speed=0.95, trans=("x", 1.6))# the voice that spoke yesterday - a recording
shot(ls(10,0.3), 39179, 2.0, "pull", trans=("x", 1.6))            # silent: an empty mosque
shot(ls(11,0.3), 3977, 0.0, "push", trans=("x", 1.6))             # rooms that kept dreams
shot(ls(12,0.3), 28085, 0.0, "push", trans=("x", 1.4))            # rooms weep silently (rain)
shot(ls(13,0.25), 49020, 0.0, "still", trans=("x", 1.4))          # knowing you will not return
shot(ls(14,0.25), 35896, 0.0, "push", trans=("x", 1.2))           # the doors wait
# ---- Pre-chorus
shot(ls(15,0.25), 34209, 0.0, "still", trans=("x", 1.4))          # ഓ മനുഷ്യാ - a man at dua
shot(ls(16,0.25), 46365, 2.0, "push", trans=("x", 1.0))           # your very breath
shot(ls(17,0.45), 28890, 0.0, "still", trans=("x", 1.2))          # is not yours
# ---- Pallavi 1
shot(ls(18,0.35), 33418, 2.0, "push", fy=0.40, trans=("x", 1.6))  # these eyes will close
shot(ls(19,0.5),  52452, 2.0, "push", trans=("x", 1.4))           # the world falls behind
shot(ls(20,0.3),  "baqi_mound", 0, "push", fx=0.40, fy=0.72, fx1=0.5, trans=("x", 1.4)) # only soil remains
shot(ls(21,0.3),  47899, 0.0, "push", trans=("x", 1.0))           # life that came crying
shot(ls(22,0.3),  "jan07", 0, "fall", zoom=0.0, trans=("x", 1.0)) # leaves others crying - the funeral prayer
shot(ls(23,0.3),  "qiyam", 0, "push", fx=0.62, fy=0.50, trans=("x", 1.0)) # what goes with you
shot(ls(24,0.3),  "sajda", 0, "push", fx=0.55, fy=0.56, fy1=0.62, trans=("x", 1.2)) # deeds - sajda
shot(157.9, 45584, 2.0, "still", trans=("x", 2.0))                # the echo "one day..." - moon
# ---- Verse 2
shot(ls(26,0.25), 8864,  0.0, "push", trans=("x", 1.6))           # all you called yours
shot(ls(27,0.25), 46092, 0.5, "still", trans=("x", 1.4))          # in another's hands
shot(ls(28,0.3),  5028,  2.0, "still", trans=("x", 1.4))          # what you held as 'mine'
shot(ls(29,0.3),  9727,  0.0, "right", trans=("x", 1.4))          # crumbles to dust
shot(ls(30,0.3),  46119, 0.0, "still", trans=("x", 1.4))          # in the night's darkness
shot(ls(31,0.2),  32827, 0.8, "still", trans=("x", 1.0))          # the grave calls
shot(ls(32,0.3),  40640, 2.0, "push", trans=("x", 0.8))           # rank and fame
shot(ls(33,0.25), "baqi_9", 0, "push", fx=0.5, fy=0.70, trans=("x", 0.8))   # fall silent there
# ---- Build up
shot(ls(34,0.2),  11924, 0.5, "push", trans=("x", 1.4))           # ഓ ഹൃദയമേ
shot(ls(35,0.2),  4285,  0.0, "push", trans=("x", 1.2))           # do not forget the way back
shot(ls(36,0.25), "quran_tn", 0, "push", fx=0.5, fy=0.5, trans=("x", 1.0))   # do not forget - the Quran
shot(ls(37,0.25), 29351, 0.0, "push", trans=("x", 1.6))           # this earth...
shot(ls(39,0.2),  4149,  0.0, "push", trans=("x", 1.6))           # ...is never your home
# ---- Pallavi 2
shot(ls(40,0.3), 35364, 0.0, "push", trans=("x", 1.6))
shot(ls(41,0.4), 48202, 1.0, "still", trans=("x", 1.4))           # this breath will fall silent
shot(ls(42,0.2), 34296, 0.0, "push", trans=("x", 1.2))            # the noises of the world
shot(ls(43,0.2), 11922, 4.0, "pull", trans=("x", 1.4))            # fade far away
shot(ls(44,0.3), 45360, 0.0, "still", trans=("x", 1.4))           # a life that came crying
shot(ls(45,0.3), "baqi_men", 0, "push", fx=0.5, fy=0.55, trans=("x", 1.4)) # ... and goes, leaving others crying
shot(ls(46,0.3), "ikt2", 0, "push", fy=0.5, trans=("x", 1.2))     # what goes with you
shot(ls(47,0.3), 34186, 4.0, "still", trans=("x", 1.2))           # only deeds
# ---- Bridge: dua
shot(ls(48,0.3), 34209, 8.0, "still", trans=("x", 1.4))           # يا رب
shot(ls(49,0.3), 46762, 0.0, "push", trans=("x", 1.4))            # إنا ضعفاء
shot(ls(50,0.3), 4312, 0.0, "push", trans=("x", 1.4))             # فارحم قلوبنا
shot(ls(51,0.3), 11422, 0.0, "push", trans=("x", 1.2))            # يا الله
shot(ls(52,0.3), "pwindow", 0, "push", fx=0.45, fy=0.55, trans=("x", 1.4))  # لا تتركنا
shot(ls(53,0.3), "baqi_13", 0, "push", fx=0.5, fy=0.66, dim=0.8, trans=("x", 1.6))  # في ظلمة القبور
# ---- Verse 3
shot(ls(54,0.35), 5959, 0.0, "push", trans=("k", 1.6))            # the last breath
shot(ls(55,0.3),  46365, 6.0, "push", trans=("x", 1.2))           # trembling in the chest
shot(ls(56,0.25), "jan07", 0, "rise", zoom=0.0, trans=("x", 1.4)) # even those around turn to tears
shot(ls(57,0.25), 45372, 2.0, "still", trans=("x", 1.2))          # tears
shot(ls(58,0.25), 23818, 0.0, "push", trans=("x", 1.2))           # who walked hand in hand
shot(ls(59,0.2),  9632,  0.0, "still", trans=("x", 1.0))          # will not come as far as the grave
shot(ls(60,0.2),  "sajda", 0, "push", fx=0.55, fy=0.60, fx1=0.50, trans=("x", 1.2))  # only the tears of sajda
shot(ls(61,0.2),  34208, 0.0, "push", trans=("x", 1.6))           # will hold you
# ---- Emotional drop: the opening lines return
shot(ls(62,0.25), 35426, 8.0, "push", cool=0.5, trans=("x", 1.6))
shot(ls(63,0.2),  25896, 10.0, "push", cool=0.5, trans=("x", 1.0))
shot(ls(64,0.2),  23818, 0.0, "pull", cool=0.5, trans=("x", 1.0))
shot(ls(65,0.2),  46776, 10.0, "push", cool=0.5, trans=("x", 1.0))
# ---- Final pallavi
shot(ls(66,0.25), 33934, 0.0, "still", trans=("x", 1.8))          # one day... time runs out
shot(ls(67,0.25), 39179, 12.0, "pull", trans=("x", 1.2))          # this voice will stop - an empty mosque
shot(ls(68,0.3),  "enzan2", 0, "push", fx=0.5, fy=0.62, trans=("x", 1.2))  # this body will turn to soil
shot(ls(69,0.3),  "lions1", 0, "push", fx=0.35, fy=0.50, trans=("x", 1.2)) # names fade away
shot(ls(70,0.3),  9603,  0.0, "still", trans=("x", 1.2))          # these eyes close
shot(ls(72,0.3),  44651, 1.0, "still", trans=("x", 1.0))          # the world behind
shot(ls(73,0.3),  "baqi_8", 0, "push", fx=0.55, fy=0.66, trans=("x", 1.0))  # only soil
shot(ls(74,0.3),  47899, 1.0, "push", trans=("x", 0.8))
shot(ls(75,0.3),  "jan06", 0, "push", fx=0.5, fy=0.5, trans=("x", 0.8))
shot(ls(76,0.2),  11924, 40.0, "still", trans=("x", 0.8))
shot(ls(77,0.3),  34223, 1.5, "still", trans=("x", 1.0))          # deeds - men in prayer
# ---- Outro
shot(ls(78,0.35), "baqi_10", 0, "push", fx=0.5, fy=0.68, trans=("x", 1.8))   # beneath the soil
shot(ls(79,0.1),  9632, 5.0, "pull", trans=("x", 1.6))            # all alike
shot(ls(80,0.2),  "baqi_mosque", 0, "push", fx=0.5, fy=0.55, trans=("x", 1.6))   # what remains
shot(ls(81,0.4),  "sajda", 0, "push", fx=0.55, fy=0.56, fy1=0.60, zoom=0.14, trans=("x", 1.8))  # only what you did remains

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
