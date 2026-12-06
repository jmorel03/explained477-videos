"""Render a 9:16 animated retro-terminal narrated video from a JSON scene list.
usage: python3 make_video.py episode.json out.mp4
scene keys: show (big text, \n allowed), say (narration), sub (optional), fx ("shake" optional)
"""
import json, subprocess, sys, os, math, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H, FPS, SR = 1080, 1920, 30, 24000
GAP = 0.25
GREEN = (80, 255, 140); DIM = (25, 80, 50); BG = (5, 10, 9); WHITE = (245, 255, 248); YEL = (255, 222, 70)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(SANS): SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f_big = ImageFont.truetype(MONO, 170); f_mid = ImageFont.truetype(MONO, 78)
f_cap = ImageFont.truetype(SANS, 92); f_small = ImageFont.truetype(MONO, 40); f_bin = ImageFont.truetype(MONO, 30)
rng = random.Random(7)

# ---------- narration ----------
k = Kokoro(f"{HERE}/tts/kokoro.onnx", f"{HERE}/tts/voices.bin")
# Pronunciation fixes, applied to the voice only (captions keep the normal spelling).
# Check new words with: python3 tools/check_say.py episodes/epNN_slug.json
SAY_FIX = [(r"\bVRAM\b", "vee ram"), (r"\bDRAM\b", "dee ram"), (r"\bRAM\b", "ram"), (r"\bBIOS\b", "bye-oss"),
           (r"\bPCs\b", "pee sees"), (r"\bCPUs\b", "see pee yous"), (r"\bGPUs\b", "jee pee yous"),
           (r"\bSSDs\b", "ess ess dees"), (r"\bTRIM\b", "trim"), (r"\bCDs\b", "see dees"), (r"\bDVDs\b", "dee vee dees"), (r"\bQR\b", "Q R"), (r"\blive (on|in)\b", r"liv \1")]
def tts_text(say):
    import re
    for a, b in SAY_FIX: say = re.sub(a, b, say)
    return say

parts, scenes, t = [], [], 0.0
for sc in spec["scenes"]:
    s, sr = k.create(tts_text(sc.get("tts", sc["say"])), voice=spec.get("voice", "am_michael"), speed=spec.get("speed", 1.12), lang="en-us")
    dur = len(s) / sr
    scenes.append({**sc, "start": t, "dur": dur})
    s = s.astype(np.float32); fl = int(0.015 * sr)  # tiny fades so lines start and stop softly
    s[:fl] *= np.linspace(0, 1, fl); s[-fl:] *= np.linspace(1, 0, fl)
    parts += [s, np.zeros(int(GAP * SR), np.float32)]
    t += dur + GAP
total = t + 0.5
voice = np.concatenate(parts + [np.zeros(int(0.5 * SR), np.float32)])
if spec.get("smooth", True):  # warmer, softer voice: cut rumble and harshness, tame "s" sounds, even out loudness
    sf.write(out + ".raw.wav", voice, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".raw.wav", "-af",
                    "highpass=f=70,equalizer=f=160:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.5:g=-2.5,"
                    "deesser=i=0.5,acompressor=threshold=0.1:ratio=2.5:attack=10:release=180:makeup=1.6,lowpass=f=11500",
                    "-ar", str(SR), out + ".smooth.wav"], check=True)
    v2, _ = sf.read(out + ".smooth.wav", dtype="float32")
    voice = np.pad(v2, (0, max(0, len(voice) - len(v2))))[:len(voice)]
    os.remove(out + ".raw.wav"); os.remove(out + ".smooth.wav")

# ---------- background beat (synth, royalty free) ----------
n = len(voice); tt = np.arange(n) / SR; bpm = 112; beat = 60 / bpm
music = np.zeros(n, np.float32)
ph = (tt % beat)
music += 0.5 * np.sin(2 * np.pi * (50 + 80 * np.exp(-ph * 30)) * ph) * np.exp(-ph * 9)          # kick
hph = (tt + beat / 2) % beat
music += 0.08 * np.random.default_rng(1).standard_normal(n) * np.exp(-hph * 60)                 # hat
roots = [55.0, 55.0, 43.65, 49.0]; bar = beat * 4
root = np.array(roots)[((tt // bar) % 4).astype(int)]
music += 0.12 * np.sign(np.sin(2 * np.pi * root * tt)) * (0.6 + 0.4 * np.exp(-(tt % (beat / 2)) * 8))  # bass
pad = sum(np.sin(2 * np.pi * root * m * tt) for m in (2, 3, 4)) * 0.03
music += pad
music = np.convolve(music, np.ones(6) / 6, mode="same")  # soften
fade = np.minimum(1, np.minimum(tt / 1.0, (tt[-1] - tt) / 1.5))
mix = voice * 1.0 + music * 0.16 * fade
mix /= max(1e-6, np.abs(mix).max()) / 0.95
sf.write(out + ".wav", mix, SR)

# ---------- word timings ----------
for sc in scenes:
    words = sc["say"].split(); wt = [len(w) + 1.5 for w in words]; tot = sum(wt)
    cur = sc["start"]; sc["words"] = []
    for w, x in zip(words, wt):
        d = sc["dur"] * x / tot; sc["words"].append((cur, cur + d, w)); cur += d

# ---------- static base ----------
base = Image.new("RGB", (W, H), BG)
vign = Image.new("L", (W, H), 0); ImageDraw.Draw(vign).ellipse([-350, -250, W + 350, H + 250], fill=255)
vign = vign.filter(ImageFilter.GaussianBlur(220))
scan = Image.new("RGB", (W, H), (0, 0, 0)); sd = ImageDraw.Draw(scan)
for y in range(0, H, 5): sd.line([(0, y), (W, y)], fill=(18, 18, 18))
frame_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(frame_layer)
fd.rectangle([36, 36, W - 36, H - 36], outline=DIM + (255,), width=4)
fd.text((70, 62), spec.get("brand", "> COMPUTER_SECRETS"), font=f_small, fill=(60, 160, 100, 255))

# binary rain columns
cols = [{"x": x, "y": rng.uniform(-H, H), "v": rng.uniform(60, 220),
         "s": "".join(rng.choice("01") for _ in range(40))} for x in range(20, W, 46)]

def binary_layer(t):
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    for c in cols:
        y = (c["y"] + c["v"] * t) % (H + 1200) - 1200
        for i, ch in enumerate(c["s"]):
            yy = y + i * 34
            if -40 < yy < H:
                a = int(70 * (i / len(c["s"])))
                d.text((c["x"], yy), ch, font=f_bin, fill=(0, a, int(a * 0.5)))
    return im

def grid_layer(t):
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    off = (t * 80) % 120
    for y in np.arange(-120, H, 120) + off: d.line([(0, y), (W, y)], fill=(0, 30, 18), width=2)
    for x in range(0, W, 120): d.line([(x, 0), (x, H)], fill=(0, 30, 18), width=2)
    return im

# ---------- device illustrations + camera ----------
sys.path.insert(0, HERE)
from devices import DEVICES, Pen
WX, WY, WS = 40, 150, 1000   # illustration window
for sc in scenes:
    sc.setdefault("draw", "big_text")
    probe = Image.new("RGBA", (10, 10)); sc["parts"] = DEVICES[sc["draw"]](Pen(probe, 500, 500, 1, 5, 5), 0, sc)
    sc.setdefault("cam", ["wide"])

def cam_target(sc, name):
    if name == "wide" or name not in sc["parts"]: return (500.0, 500.0, 0.95)
    x0, y0, x1, y1 = sc["parts"][name]
    return ((x0 + x1) / 2, (y0 + y1) / 2, min(3.4, 0.8 * 1000 / max(x1 - x0, y1 - y0)))

def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def camera(sc, lt):
    shots = sc["cam"]; n = len(shots); seg = sc["dur"] / n
    k = min(n - 1, int(lt / seg)); into = lt - k * seg
    cur = cam_target(sc, shots[k])
    if k > 0:
        prev = cam_target(sc, shots[k - 1]); e = smooth(into / min(0.7, seg * 0.45))
        cx = prev[0] + (cur[0] - prev[0]) * e; cy = prev[1] + (cur[1] - prev[1]) * e
        z = prev[2] * (cur[2] / prev[2]) ** e
    else:
        cx, cy, z = cur; e = 1
    z *= 1 + 0.06 * min(1, into / seg)          # slow push-in on every shot
    return cx, cy, z, shots[k], e

def centered(dr, y, text, font, fill):
    w = dr.textlength(text, font=font); dr.text(((W - w) / 2, y), text, font=font, fill=fill)

def ease_back(x):  # overshoot pop
    x = min(1, max(0, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def glitch(im, amt):
    a = np.array(im); h = a.shape[0]
    r = np.roll(a[:, :, 0], int(18 * amt), axis=1); b = np.roll(a[:, :, 2], -int(18 * amt), axis=1)
    a[:, :, 0] = r; a[:, :, 2] = b
    for _ in range(int(10 * amt)):
        y = rng.randrange(0, h - 80); hh = rng.randrange(10, 80)
        a[y:y + hh] = np.roll(a[y:y + hh], rng.randrange(-120, 120), axis=1)
    return Image.fromarray(a)

# ---------- hook: big text on screen from the very first frame ----------
HOOK = [l for l in spec.get("hook", "").upper().split("\n") if l.strip()]
HOOK_END = max(3.0, scenes[0]["dur"] + GAP) if HOOK else 0
HOOK_SHIFT = 330   # profile grid crops covers to 3:4 (y 240-1680), so the hook sits below y 240
f_hook = ImageFont.truetype(SANS, 118)

def draw_hook(d, t):
    size = 118
    while max(d.textlength(l, font=ImageFont.truetype(SANS, size)) for l in HOOK) > W - 150: size -= 4
    fnt = ImageFont.truetype(SANS, size); lh = size * 1.12
    y0 = 262; box_h = lh * len(HOOK) + 50
    d.rectangle([50, y0, W - 50, y0 + box_h], fill=(0, 0, 0), outline=YEL, width=6)
    pulse = 1 + 0.03 * math.exp(-((t % beat)) * 6)
    for i, line in enumerate(HOOK):
        f2 = ImageFont.truetype(SANS, int(size * pulse)) if i == len(HOOK) - 1 else fnt
        w = d.textlength(line, font=f2)
        d.text(((W - w) / 2, y0 + 25 + i * lh - (f2.size - size) / 2), line, font=f2,
               fill=YEL if i == len(HOOK) - 1 else WHITE, stroke_width=8, stroke_fill=(0, 0, 0))

def frame(t):
    sc_i = max(i for i, s in enumerate(scenes) if t >= s["start"] or i == 0)
    sc = scenes[sc_i]; lt = t - sc["start"]
    hooking = HOOK and t < HOOK_END
    beat_pulse = math.exp(-((t % beat)) * 6)
    bg = ImageChops.add(grid_layer(t), binary_layer(t))
    im = ImageChops.add(base, bg)
    # illustration with camera moves
    cx, cy, z, shot, arrived = camera(sc, lt)
    if sc_i == 0: z *= (0.86 if hooking else 1.12) + 0.05 * min(1, lt / 2.5)   # open big, no pop-in on the first frame
    else: z *= (0.55 + 0.45 * ease_back(lt / 0.4)) * (1 + 0.012 * beat_pulse)
    cx += 6 * math.sin(t * 1.3) / z; cy += 6 * math.cos(t * 1.1) / z
    layer = Image.new("RGBA", (WS, WS), (0, 0, 0, 0))
    P = Pen(layer, cx, cy, z, WS / 2, WS / 2 + 10 * math.sin(t * 2.0))
    DEVICES[sc["draw"]](P, lt + (3.0 if sc_i == 0 else 0), sc)   # first scene starts fully drawn
    if shot != "wide" and shot in sc["parts"] and arrived > 0.95:
        x0, y0, x1, y1 = sc["parts"][shot]; pad = 14 + 6 * beat_pulse
        P.dashed_rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad, w=5 / z * 1.6)
        lab = sc.get("labels", {}).get(shot)
        if lab:
            P.text((x0 + x1) / 2, y0 - pad - 34 / z, lab, 52 / z, fill=YEL)
    im.paste(layer, (WX, WY + (HOOK_SHIFT if hooking else 0)), layer)
    d = ImageDraw.Draw(im)
    if hooking:
        draw_hook(d, t)
    elif sc["draw"] != "big_text":
        hp = ease_back((lt - 0.15) / 0.3); fh = ImageFont.truetype(MONO, max(8, int(84 * (0.6 + 0.4 * hp))))
        if lt > 0.15 and sc.get("show"): centered(d, 1180, sc["show"], fh, GREEN)
        if sc.get("sub") and lt > 0.35:
            p = min(1, (lt - 0.35) / 0.3); w = d.textlength(sc["sub"], font=f_small); x = (W - w) / 2; y = 1290 + int(30 * (1 - p))
            col = tuple(int(c * p) for c in YEL)
            d.rectangle([x - 18, y - 8, x + w + 18, y + 52], outline=col, width=3); d.text((x, y), sc["sub"], font=f_small, fill=col)
    # captions: 3-word groups, active word highlighted + popped
    ws = sc["words"]; ai = next((i for i, (a, b, w) in enumerate(ws) if a <= t < b), None)
    if ai is not None:
        g0 = (ai // 3) * 3; group = ws[g0:g0 + 3]
        widths = [d.textlength(w.upper(), font=f_cap) for _, _, w in group]; space = 26
        totw = sum(widths) + space * (len(group) - 1)
        rows = [[]]; roww = 0  # pack words into rows that fit (a long word gets its own row)
        for g, wd in zip(group, widths):
            if rows[-1] and roww + space + wd > W - 160:
                rows.append([]); roww = 0
            roww += (space if rows[-1] else 0) + wd; rows[-1].append(g)
        y = 1420
        for row in rows:
            rw = [d.textlength(w.upper(), font=f_cap) for _, _, w in row]
            x = (W - (sum(rw) + space * (len(row) - 1))) / 2
            for (a, b, w), ww in zip(row, rw):
                active = a <= t < b
                pop = ease_back((t - a) / 0.15) if active else 1
                if active:
                    f2 = ImageFont.truetype(SANS, int(92 * (0.9 + 0.15 * pop)))
                    w2 = d.textlength(w.upper(), font=f2)
                    d.text((x + (ww - w2) / 2, y - (f2.size - 92) / 2), w.upper(), font=f2, fill=YEL,
                           stroke_width=9, stroke_fill=(0, 0, 0))
                else:
                    d.text((x, y), w.upper(), font=f_cap, fill=WHITE, stroke_width=9, stroke_fill=(0, 0, 0))
                x += ww + space
            y += 115
    im = ImageChops.multiply(im, Image.merge("RGB", [vign] * 3))
    im = ImageChops.subtract(im, scan)
    im.paste(frame_layer, (0, 0), frame_layer)
    d = ImageDraw.Draw(im)
    d.rectangle([36, H - 56, 36 + (W - 72) * t / total, H - 40], fill=GREEN)
    # glitch on scene change + shake fx
    if lt < 0.18 and sc_i > 0: im = glitch(im, 1 - lt / 0.18)
    if sc.get("fx") == "shake" and lt < 0.8 and sc_i > 0:
        amp = 22 * (1 - lt / 0.8)
        im = ImageChops.offset(im, int(amp * math.sin(lt * 70)), int(amp * math.cos(lt * 55)))
        im = glitch(im, 0.5 * (1 - lt / 0.8))
    return im

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                      stdin=subprocess.PIPE)
for i in range(int(total * FPS)):
    ff.stdin.write(frame(i / FPS).tobytes())
ff.stdin.close(); ff.wait(); os.remove(out + ".wav")
print(f"done {out} {total:.1f}s")
