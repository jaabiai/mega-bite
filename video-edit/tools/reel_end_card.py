#!/usr/bin/env python3
"""Replace the ending of a finished 9:16 Short with a longer end card: "full video on YouTube" + "comment AI for the link"
(for an Instagram comment-to-DM automation).  Works on the delivered file, so the rest of the Short is untouched.

usage:
  reel_end_card.py IN.mp4 OUT.mp4 --cut 78.38 --music music.mp3 [--dur 6.0] [--keyword AI]
  reel_end_card.py --preview OUT_DIR [--bg frame.png]      # stills of the card at a few moments

The card starts at --cut (the last word of the Short): the last live frame softens and dims, the V Create logo and two
Malayalam lines ask viewers to watch the full video on YouTube, then a comment box types the keyword and a DM chip
answers.  The music bed carries on under the card at the level it had right after the last word, then fades out.
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import mist as MS
from gfx import ease_io, ease_out, clamp01, blend
from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 30
LOGO = os.path.join(HERE, "..", "assets", "logo", "vcreate.png")
TXT = dict(ml1="പൂർണ്ണ വീഡിയോ", ml2="YouTube-ൽ കാണാം", ask="ലിങ്ക് വേണോ?",
           c1="കമന്റിൽ {kw} എന്ന് ടൈപ്പ് ചെയ്യൂ", c2="ലിങ്ക് DM-ൽ അയച്ചുതരാം", en="V CREATE  ·  YOUTUBE")


def _plate(w, h, r, fill, alpha, outline=None, width=0):
    k = 3
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * k - 1, h * k - 1], radius=r * k, fill=tuple(fill) + (int(255 * alpha),),
                        outline=(tuple(outline) + (255,)) if outline else None, width=width * k)
    return img.resize((w, h), Image.LANCZOS)


def _plane(size, rgb):
    """A small paper-plane icon (DM)."""
    k = 4
    s = size * k
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(0.06 * s, 0.46 * s), (0.94 * s, 0.10 * s), (0.62 * s, 0.92 * s), (0.46 * s, 0.58 * s)], fill=tuple(rgb) + (255,))
    d.line([(0.46 * s, 0.58 * s), (0.94 * s, 0.10 * s)], fill=(20, 28, 24, 255), width=int(0.05 * s))
    return img.resize((size, size), Image.LANCZOS)


def card(fr_live, bg, t, dur, kw):
    """One frame of the end card at time t (seconds since the cut).  kw=None: no comment box (YouTube Shorts)."""
    k = ease_io(clamp01(t / 0.55))
    fr = fr_live * (1 - k) + bg * k
    cx = W / 2
    a = ease_out(clamp01((t - 0.2) / 0.45))
    lg = MS.logo_bug(170, LOGO)
    blend(fr, lg, cx - lg.width / 2, 470 - lg.height / 2 + (1 - a) * 18, a)
    MS.reveal(fr, MS.line(TXT["ml1"], "ml", 76, MS.BONE), cx, 590, clamp01((t - 0.35) / 0.45), 1.0, "ct")
    MS.reveal(fr, MS.line(TXT["ml2"], "ml", 76, MS.RED), cx, 690, clamp01((t - 0.50) / 0.45), 1.0, "ct")
    MS.reveal(fr, MS.label(TXT["en"], "mono", 24, MS.FOG, tracking=0.2), cx, 812, clamp01((t - 0.7) / 0.4), 1.0, "ct")
    # comment box: "Want the link?" -> a comment field types the keyword -> a DM chip answers
    b = ease_out(clamp01((t - 1.0) / 0.45)) if kw else 0.0
    if b > 0.01:
        x0, y0, pw, ph = 96, 900, 830, 456
        plate = _plate(pw, ph, 34, MS.INK, 0.72, outline=(70, 92, 78), width=2)
        blend(fr, plate, x0, y0 + (1 - b) * 30, b)
        MS.put(fr, MS.line(TXT["ask"], "ml", 52, MS.BONE), cx, y0 + 34 + (1 - b) * 30, b, "ct")
        # comment field
        fy = y0 + 132 + (1 - b) * 30
        field = _plate(700, 96, 48, (236, 231, 218), 0.10, outline=(150, 166, 154), width=2)
        blend(fr, field, cx - 350, fy, b)
        typed = kw[: int(clamp01((t - 1.55) / (0.28 * max(len(kw), 1))) * len(kw) + 1e-6)] if t > 1.55 else ""
        hint = MS.label(typed if typed else "Add a comment…", "text8" if typed else "text", 44 if typed else 34,
                        MS.BONE if typed else MS.FOG, shadow=False)
        MS.put(fr, hint, cx - 310, fy + 48, b, "lm")
        if typed and int(t * 2.4) % 2 == 0 and t < 2.4:              # caret
            xw = cx - 310 + MS.font("text8", 44).getlength(typed) + 6
            fr[int(fy + 26):int(fy + 70), int(xw):int(xw + 4)] = MS.BONEF
        sp = ease_out(clamp01((t - 2.2) / 0.25))                     # the send arrow lights up
        send = _plate(64, 64, 32, MS.RED, 0.35 + 0.65 * sp)
        blend(fr, send, cx + 350 - 82, fy + 16, b)
        ar = _plane(34, MS.BONE)
        blend(fr, ar, cx + 350 - 82 + 15, fy + 31, b)
        MS.put(fr, MS.line(TXT["c1"].format(kw=kw), "ml", 42, MS.BONE), cx, fy + 128, b, "ct")
        # DM chip
        c = ease_out(clamp01((t - 2.6) / 0.35))
        if c > 0.01:
            lab = MS.line(TXT["c2"], "ml", 34, MS.BONE, shadow=False)
            tw = lab.width - 2 * lab.pad
            chip_w = int(tw + 112)
            chip = _plate(chip_w, 76, 38, (44, 92, 62), 0.95)
            yy = fy + 214 + (1 - c) * 16
            x0c = cx - chip_w / 2
            blend(fr, chip, x0c, yy, c)
            blend(fr, _plane(36, MS.BONE), x0c + 28, yy + 20, c)
            MS.put(fr, lab, x0c + 80, yy + 38, c, "lm")
    fade = 1 - clamp01((t - (dur - 0.35)) / 0.33)
    return np.clip(fr * fade, 0, 1)


def soft_bg(live):
    small = cv2.resize(live, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (W, H), interpolation=cv2.INTER_CUBIC) * 0.40


UPSCALE = f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.35:5:5:0.0"     # a smaller copy (e.g. 720x1280) back to 1080x1920


def frame_at(path, t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", UPSCALE,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0


def rms(x):
    return float(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)


def decode_audio(path, t0=None, t1=None, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t0:.3f}"] if t0 is not None else []) + ["-i", path]
    if t1 is not None:
        cmd += ["-t", f"{t1 - (t0 or 0):.3f}"]
    cmd += (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", "48000", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--cut", type=float)
    ap.add_argument("--dur", type=float, default=6.0)
    ap.add_argument("--music")
    ap.add_argument("--keyword", default="AI", help='comment keyword; "none" for a card without the comment box')
    ap.add_argument("--preview")
    ap.add_argument("--bg")
    a = ap.parse_args()
    if a.keyword.lower() == "none":
        a.keyword = None
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        if a.bg:
            live = cv2.cvtColor(cv2.imread(a.bg), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
            live = cv2.resize(live, (W, H))
        else:
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            live = np.ones((H, W, 3), np.float32) * (0.10 + 0.25 * yy) * np.array([0.55, 0.70, 0.60], np.float32)
        bg = soft_bg(live)
        for t in (0.3, 1.2, 1.9, 3.2, a.dur - 0.5):
            fr = card(live, bg, t, a.dur, a.keyword)
            cv2.imwrite(os.path.join(a.preview, f"card_{t:04.1f}.png"), cv2.cvtColor((fr * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        print("preview written to", a.preview)
        return

    SR = 48000
    cut, dur = a.cut, a.dur
    work = os.path.splitext(a.out)[0] + "_work"
    os.makedirs(work, exist_ok=True)
    # 1. video: the Short up to the cut (frame exact), then the card
    live = frame_at(a.inp, cut - 1.0 / FPS)
    bg = soft_bg(live)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                            os.path.join(work, "card.mp4")], stdin=subprocess.PIPE)
    for n in range(int(round(dur * FPS))):
        enc.stdin.write((card(live, bg, n / FPS, dur, a.keyword) * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    n_cut = int(round(cut * FPS))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-vf", f"select=lt(n\\,{n_cut}),setpts=N/{FPS}/TB,{UPSCALE}",
                    "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    os.path.join(work, "head.mp4")], check=True)
    with open(os.path.join(work, "list.txt"), "w") as f:
        f.write("file 'head.mp4'\nfile 'card.mp4'\n")
    # 2. audio: the Short's own mix up to just after the last word, then the same music bed at the matched level
    mix = decode_audio(a.inp)
    eq = "highpass=f=110,lowpass=f=14000,equalizer=f=1800:t=q:w=0.8:g=-3.5,equalizer=f=3500:t=q:w=1.0:g=-1.5"
    mus = decode_audio(a.music, af=eq)
    ref0, ref1 = cut + 0.10, cut + 0.50                       # music only, before the old card's fade
    g = rms(mix[int(ref0 * SR):int(ref1 * SR)]) / rms(mus[int(ref0 * SR):int(ref1 * SR)])
    N = int(round((cut + dur) * SR))
    out = np.zeros((N, 2), np.float32)
    j = int(ref1 * SR)
    out[:j] = mix[:j]
    tail = mus[j:N] * g
    xf = int(0.35 * SR)                                       # cross-fade from the Short's mix into the bed
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    out[j - xf:j] = mix[j - xf:j] * (1 - ramp) + mus[j - xf:j] * g * ramp
    out[j:j + len(tail)] = tail
    t = np.arange(N) / SR
    out *= (np.clip((cut + dur - t) / 1.8, 0, 1) ** 1.5)[:, None]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_s24le", os.path.join(work, "audio.wav")], stdin=subprocess.PIPE)
    p.communicate(out.tobytes())
    # 3. final encode (capped CRF, as the other deliveries)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"),
                    "-i", os.path.join(work, "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "18", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-af", "alimiter=limit=0.89:level=disabled", "-c:a", "aac", "-b:a", "320k", "-shortest",
                    "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out, "music gain", round(20 * math.log10(g), 1), "dB")


if __name__ == "__main__":
    main()
