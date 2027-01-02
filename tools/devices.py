"""Animated vector drawings of computer hardware in a neon-blueprint style.
Each device draws into a 1000x1000 model space via Pen and returns {part: (x0,y0,x1,y1)} for camera focus.
Signature: fn(P, t, sc) where t is scene-local seconds and sc is the scene dict (for screen text etc.)."""
import math
from PIL import ImageDraw, ImageFont

GREEN = (80, 255, 140); FILL = (10, 28, 20); FILL2 = (18, 46, 34); YEL = (255, 222, 70)
CY = (90, 220, 255); RED = (255, 80, 80); METAL = (150, 175, 165); DARK = (4, 14, 10); WHITE = (235, 245, 238)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fonts = {}
def font(sz):
    sz = max(6, int(sz))
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(MONO, sz)
    return _fonts[sz]

class Pen:
    def __init__(self, img, cx, cy, z, ox, oy):
        self.d = ImageDraw.Draw(img); self.cx, self.cy, self.z, self.ox, self.oy = cx, cy, z, ox, oy
    def p(self, x, y): return (self.ox + (x - self.cx) * self.z, self.oy + (y - self.cy) * self.z)
    def w(self, w): return max(1, int(round(w * self.z)))
    def rect(self, x0, y0, x1, y1, fill=None, outline=GREEN, w=4, r=0):
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.d.rounded_rectangle([a, b], radius=r * self.z, fill=fill, outline=outline, width=self.w(w) if outline else 0)
    def circle(self, x, y, r, fill=None, outline=GREEN, w=4):
        a, b = self.p(x - r, y - r), self.p(x + r, y + r)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=self.w(w) if outline else 0)
    def line(self, pts, fill=GREEN, w=4):
        self.d.line([self.p(*q) for q in pts], fill=fill, width=self.w(w), joint="curve")
    def poly(self, pts, fill=None, outline=GREEN, w=3):
        self.d.polygon([self.p(*q) for q in pts], fill=fill, outline=outline, width=self.w(w))
    def text(self, x, y, s, size, fill=GREEN, anchor="mm"):
        self.d.text(self.p(x, y), s, font=font(size * self.z), fill=fill, anchor=anchor)
    def dashed_rect(self, x0, y0, x1, y1, fill=YEL, w=5, dash=24):
        for (a, b) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
            L = math.dist(a, b); n = max(1, int(L / dash))
            for i in range(0, n, 2):
                f0, f1 = i / n, min(1, (i + 1) / n)
                self.line([(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0),
                           (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)], fill=fill, w=w)

def fan(P, x, y, r, ang, n=7, col=GREEN):
    P.circle(x, y, r, fill=DARK, outline=col, w=4)
    for i in range(n):
        a = ang + i * 2 * math.pi / n
        pts = [(x + r * 0.22 * math.cos(a), y + r * 0.22 * math.sin(a)),
               (x + r * 0.9 * math.cos(a + 0.25), y + r * 0.9 * math.sin(a + 0.25)),
               (x + r * 0.9 * math.cos(a + 0.6), y + r * 0.9 * math.sin(a + 0.6)),
               (x + r * 0.22 * math.cos(a + 0.55), y + r * 0.22 * math.sin(a + 0.55))]
        P.poly(pts, fill=FILL2, outline=col, w=2)
    P.circle(x, y, r * 0.22, fill=FILL2, outline=col, w=3)

def blink(t, rate=3.0, phase=0): return (math.sin((t + phase) * rate * 2 * math.pi) > 0)

def typed(sc, t, key="screen", cps=16):
    s = sc.get(key, ""); return s[:int(t * cps) + 1] + ("_" if blink(t, 2) else " ")

def draw_screen_text(P, x0, y0, x1, s, size):
    y = y0
    for ln in s.split("\n"):
        P.text(x0, y, ln, size, fill=GREEN, anchor="la"); y += size * 1.3

# ---------------- devices ----------------
def retro_pc(P, t, sc):
    P.rect(220, 80, 780, 530, fill=FILL, outline=METAL, w=6, r=36)
    P.rect(268, 128, 732, 440, fill=DARK, outline=GREEN, w=5, r=22)
    draw_screen_text(P, 295, 155, 720, typed(sc, t), 40)
    P.circle(700, 480, 10, fill=GREEN if blink(t, 1) else FILL2, outline=None)
    P.rect(430, 530, 570, 570, fill=FILL2, outline=METAL, w=4)
    P.rect(110, 570, 890, 810, fill=FILL, outline=METAL, w=6, r=16)
    for i, (x, lab) in enumerate([(170, "A:"), (530, "B:")]):
        P.rect(x, 615, x + 300, 705, fill=FILL2, outline=GREEN, w=4, r=8)
        P.rect(x + 30, 650, x + 230, 664, fill=DARK, outline=GREEN, w=3)
        P.circle(x + 265, 657, 9, fill=(RED if blink(t, 2.5, i * 0.3) else (60, 20, 20)), outline=None)
        P.text(x + 150, 688, lab, 22, fill=METAL)
    P.circle(190, 760, 18, fill=FILL2, outline=GREEN, w=3)
    for k in range(8): P.line([(560 + k * 38, 740), (560 + k * 38, 790)], fill=(40, 110, 70), w=5)
    P.rect(150, 840, 850, 940, fill=FILL, outline=METAL, w=5, r=12)
    for r in range(3):
        for c in range(14):
            P.rect(172 + c * 47, 855 + r * 28, 208 + c * 47, 877 + r * 28, fill=FILL2, outline=(50, 130, 85), w=2, r=3)
    return {"screen": (268, 128, 732, 440), "driveA": (165, 605, 475, 715), "driveB": (525, 605, 835, 715),
            "keyboard": (150, 840, 850, 940)}

def monitor(P, t, sc):
    P.rect(90, 140, 910, 650, fill=FILL, outline=METAL, w=6, r=20)
    P.rect(125, 175, 875, 605, fill=DARK, outline=GREEN, w=4, r=8)
    draw_screen_text(P, 160, 210, 860, typed(sc, t), 44)
    P.circle(500, 628, 7, fill=GREEN, outline=None)
    P.poly([(450, 650), (550, 650), (590, 800), (410, 800)], fill=FILL2, outline=METAL, w=4)
    P.rect(300, 800, 700, 840, fill=FILL, outline=METAL, w=5, r=10)
    return {"screen": (125, 175, 875, 605)}

def pc_tower(P, t, sc):
    P.rect(190, 50, 810, 950, fill=FILL, outline=METAL, w=8, r=22)
    P.rect(250, 100, 750, 650, fill=(8, 38, 24), outline=GREEN, w=4, r=6)
    for k in range(9): P.line([(270, 380 + k * 12), (360, 380 + k * 12), (380, 400 + k * 12)], fill=(30, 100, 60), w=2)
    P.rect(375, 165, 565, 355, fill=FILL2, outline=GREEN, w=4, r=10)
    fan(P, 470, 260, 82, t * 9)
    for i in range(4):
        x = 600 + i * 30
        P.rect(x, 160, x + 18, 410, fill=FILL2, outline=CY, w=3, r=3)
        for j in range(5): P.rect(x + 3, 175 + j * 45, x + 15, 205 + j * 45, fill=(30, 70, 90), outline=None)
    P.rect(270, 440, 730, 530, fill=FILL2, outline=GREEN, w=4, r=10)
    fan(P, 395, 485, 38, -t * 11); fan(P, 600, 485, 38, -t * 11 + 1)
    for k in range(6): P.line([(260, 560 + k * 14), (740, 560 + k * 14)], fill=(20, 70, 45), w=2)
    P.rect(255, 760, 565, 915, fill=FILL2, outline=YEL, w=4, r=8)
    fan(P, 410, 838, 55, t * 7, col=YEL)
    P.text(410, 900, "PSU", 18, fill=YEL)
    for k in range(4): P.line([(565, 790 + k * 25), (620, 790 + k * 25), (650, 600 - k * 30)], fill=(200, 60, 60) if k % 2 else (230, 200, 60), w=4)
    for k in range(3): P.rect(610, 690 + k * 70, 770, 745 + k * 70, fill=FILL2, outline=METAL, w=3, r=6)
    a = 0.5 + 0.5 * math.sin(t * 4)
    P.line([(200, 960 - 5), (800, 960 - 5)], fill=(int(80 * a), int(255 * a), int(140 * a)), w=6)
    return {"cpu": (370, 160, 570, 360), "ram": (590, 150, 730, 420), "gpu": (265, 435, 735, 535),
            "psu": (250, 755, 570, 920), "drives": (605, 685, 775, 885), "motherboard": (250, 100, 750, 650)}

def cpu_chip(P, t, sc):
    P.rect(180, 180, 820, 820, fill=(8, 48, 28), outline=GREEN, w=5, r=14)
    for i in range(16):
        for (x, y, dx, dy) in [(205 + i * 37, 160, 0, 1), (205 + i * 37, 822, 0, 1), (160, 205 + i * 37, 1, 0), (822, 205 + i * 37, 1, 0)]:
            P.rect(x, y, x + (8 if dx == 0 else 18), y + (18 if dx == 0 else 8), fill=YEL, outline=None)
    paths = []
    for i in range(8):
        y = 230 + i * 70; paths.append([(200, y), (300, y), (360, max(360, min(640, y)))])
        paths.append([(800, y), (700, y), (640, max(360, min(640, y)))])
    for pth in paths: P.line(pth, fill=(30, 120, 70), w=3)
    for k, pth in enumerate(paths):
        f = (t * 0.8 + k * 0.13) % 1
        (x0, y0), (x1, y1), (x2, y2) = pth
        if f < 0.6: q = (x0 + (x1 - x0) * f / 0.6, y0 + (y1 - y0) * f / 0.6)
        else: g = (f - 0.6) / 0.4; q = (x1 + (x2 - x1) * g, y1 + (y2 - y1) * g)
        P.circle(*q, 7, fill=CY, outline=None)
    P.rect(350, 350, 650, 650, fill=(30, 34, 50), outline=CY, w=5, r=6)
    for r in range(2):
        for c in range(2):
            on = blink(t, 1.5, (r * 2 + c) * 0.2)
            P.rect(370 + c * 140, 370 + r * 140, 490 + c * 140, 490 + r * 140, fill=(40, 80, 110) if on else (25, 40, 60), outline=CY, w=3, r=4)
    P.text(500, 760, sc.get("chip_label", "CPU"), 40, fill=GREEN)
    return {"die": (345, 345, 655, 655), "core": (365, 365, 495, 495), "pins": (150, 150, 420, 420)}

def ram_stick(P, t, sc):
    P.rect(80, 360, 920, 640, fill=(8, 48, 28), outline=GREEN, w=5, r=8)
    for i in range(8):
        x = 120 + i * 100; on = blink(t, 2, i * 0.12)
        P.rect(x, 400, x + 80, 540, fill=(30, 34, 50) if not on else (40, 60, 90), outline=CY, w=3, r=4)
    for i in range(60):
        x = 100 + i * 13.5
        if 470 < x < 490: continue
        P.rect(x, 590, x + 8, 640, fill=YEL, outline=None)
    P.rect(470, 600, 492, 642, fill=DARK, outline=None)
    P.text(500, 570, sc.get("ram_label", "DDR5  16GB"), 26, fill=METAL)
    return {"chips": (110, 390, 450, 550), "contacts": (90, 585, 500, 645)}

def psu(P, t, sc):
    P.rect(180, 250, 760, 750, fill=FILL, outline=METAL, w=7, r=14)
    fan(P, 470, 500, 190, t * 8, n=9)
    for k in range(9): P.circle(470, 500, 40 + k * 18, outline=(40, 90, 70), w=1)
    P.rect(220, 280, 320, 330, fill=FILL2, outline=YEL, w=3)
    P.text(270, 305, sc.get("watts", "650W"), 22, fill=YEL)
    P.rect(680, 290, 730, 350, fill=(RED if t % 2 < 1.6 else FILL2), outline=METAL, w=3, r=4)
    cols = [(230, 200, 60), (200, 60, 60), (30, 30, 30), (230, 200, 60), (200, 60, 60)]
    for k, c in enumerate(cols):
        y = 560 + k * 30
        P.line([(760, y), (840, y), (880, y + 120 + 20 * math.sin(t * 2 + k))], fill=c, w=7)
    return {"fan": (270, 300, 670, 700), "switch": (660, 270, 750, 370), "cables": (750, 540, 900, 820)}

def hdd(P, t, sc):
    P.rect(200, 90, 800, 910, fill=(28, 36, 34), outline=METAL, w=6, r=28)
    for (x, y) in [(235, 125), (765, 125), (235, 875), (765, 875)]: P.circle(x, y, 12, fill=METAL, outline=None)
    cx, cy, r = 470, 420, 255
    P.circle(cx, cy, r, fill=(110, 125, 130), outline=METAL, w=4)
    for k in range(1, 6): P.circle(cx, cy, r * k / 6, outline=(90, 105, 110), w=2)
    a = t * 6
    for da in (0, 0.08, -0.08):
        P.line([(cx, cy), (cx + r * math.cos(a + da), cy + r * math.sin(a + da))], fill=(200, 215, 220), w=3)
    P.circle(cx, cy, 40, fill=METAL, outline=(60, 70, 70), w=4)
    sw = 0.35 * math.sin(t * 3)
    px, py = 690, 760; ang = -2.05 + sw; L = 400
    hx, hy = px + L * math.cos(ang), py + L * math.sin(ang)
    P.line([(px, py), (hx, hy)], fill=YEL, w=16)
    P.circle(hx, hy, 14, fill=YEL, outline=None)
    P.circle(px, py, 45, fill=FILL2, outline=YEL, w=5)
    P.rect(260, 760, 560, 860, fill=FILL2, outline=GREEN, w=3, r=8)
    P.text(410, 810, sc.get("hdd_label", "10 MB"), 32, fill=GREEN)
    return {"platter": (cx - r, cy - r, cx + r, cy + r), "head": (hx - 120, hy - 120, hx + 120, hy + 120), "label": (250, 750, 570, 870)}

def floppy_525(P, t, sc):
    P.rect(200, 200, 800, 800, fill=(26, 26, 32), outline=METAL, w=5, r=6)
    P.rect(250, 225, 750, 330, fill=(225, 225, 210), outline=None, r=4)
    P.text(500, 278, sc.get("disk_label", "DISK 1"), 40, fill=(30, 30, 40))
    P.circle(500, 500, 90, fill=DARK, outline=METAL, w=4)
    P.circle(500, 500, 60, fill=(60, 50, 40), outline=None)
    a = t * 4
    for k in range(3):
        aa = a + k * 2.09; P.line([(500 + 25 * math.cos(aa), 500 + 25 * math.sin(aa)), (500 + 58 * math.cos(aa), 500 + 58 * math.sin(aa))], fill=(120, 100, 80), w=4)
    P.circle(500, 500, 22, fill=DARK, outline=None)
    P.rect(470, 610, 530, 780, fill=(60, 50, 40), outline=METAL, w=3, r=28)
    P.circle(600, 470, 12, fill=DARK, outline=METAL, w=2)
    P.rect(790, 280, 802, 330, fill=DARK, outline=None)
    return {"label": (240, 215, 760, 340), "hub": (390, 390, 610, 610), "window": (430, 590, 570, 800)}

def floppy_35(P, t, sc):
    P.rect(220, 200, 780, 760, fill=(28, 30, 40), outline=METAL, w=5, r=12)
    off = 90 * (0.5 + 0.5 * math.sin(t * 1.5))
    P.rect(390, 200, 610, 390, fill=(20, 20, 26), outline=None)
    P.rect(380 + off, 200, 560 + off, 390, fill=METAL, outline=(100, 120, 115), w=3)
    P.rect(450 + off, 230, 490 + off, 360, fill=(28, 30, 40), outline=None)
    P.rect(300, 460, 700, 740, fill=(230, 230, 215), outline=None, r=6)
    for k in range(4): P.line([(330, 560 + k * 40), (670, 560 + k * 40)], fill=(160, 160, 170), w=2)
    P.text(500, 505, sc.get("disk_label", "1.44 MB"), 40, fill=(30, 30, 40))
    P.rect(720, 690, 755, 725, fill=DARK, outline=None)
    return {"shutter": (370, 190, 660, 400), "label": (290, 450, 710, 750)}

def usb_floppy(P, t, sc):
    P.rect(150, 360, 820, 640, fill=FILL, outline=METAL, w=6, r=24)
    P.rect(230, 440, 700, 468, fill=DARK, outline=GREEN, w=3, r=6)
    P.rect(620, 520, 690, 560, fill=FILL2, outline=METAL, w=3, r=8)
    P.circle(250, 540, 10, fill=(GREEN if blink(t, 2.5) else FILL2), outline=None)
    P.text(380, 590, sc.get("label", "A:"), 34, fill=YEL)
    P.line([(820, 500), (880, 500), (900, 640), (850, 780), (700, 820)], fill=METAL, w=10)
    P.rect(560, 795, 700, 845, fill=FILL2, outline=METAL, w=4, r=6)
    P.rect(500, 805, 560, 835, fill=METAL, outline=None)
    return {"slot": (210, 400, 720, 600), "plug": (480, 780, 720, 860)}

def usb_stick(P, t, sc):
    P.rect(390, 120, 610, 290, fill=METAL, outline=(100, 120, 115), w=4)
    P.rect(430, 170, 470, 210, fill=DARK, outline=None); P.rect(530, 170, 570, 210, fill=DARK, outline=None)
    P.rect(360, 290, 640, 820, fill=FILL2, outline=GREEN, w=5, r=40)
    P.circle(500, 760, 14, fill=(CY if blink(t, 3) else FILL), outline=None)
    P.text(500, 520, sc.get("label", "64GB"), 40, fill=GREEN)
    return {"connector": (370, 100, 630, 300), "led": (440, 700, 560, 820)}

def error_window(P, t, sc):
    n = min(6, int(t / 0.35) + 1)
    for i in range(n):
        ox, oy = -150 + i * 55, -120 + i * 55
        P.rect(150 + ox, 300 + oy, 850 + ox, 700 + oy, fill=(225, 225, 225), outline=(40, 40, 40), w=4)
        P.rect(150 + ox, 300 + oy, 850 + ox, 360 + oy, fill=(170, 30, 40), outline=None)
        P.text(180 + ox, 330 + oy, sc.get("title", "SYSTEM ERROR"), 28, fill=WHITE, anchor="lm")
        P.circle(270 + ox, 480 + oy, 50, fill=RED, outline=None)
        P.text(270 + ox, 480 + oy, "X", 56, fill=WHITE)
        P.text(350 + ox, 460 + oy, sc.get("msg", "Drive C: not found"), 30, fill=(20, 20, 20), anchor="lm")
        P.rect(620 + ox, 600 + oy, 800 + ox, 670 + oy, fill=(205, 205, 205), outline=(40, 40, 40), w=3)
        P.text(710 + ox, 635 + oy, "OK", 30, fill=(20, 20, 20))
    return {"button": (450, 650, 700, 790)}

def drive_letters(P, t, sc):
    items = [("A:", 140, "floppy"), ("B:", 410, "floppy"), ("C:", 680, "hdd")]
    for i, (lab, x, kind) in enumerate(items):
        hot = kind == "hdd"; col = YEL if hot else GREEN
        appear = min(1, max(0, (t - i * 0.4) / 0.3))
        if appear <= 0: continue
        P.rect(x, 330, x + 200, 670, fill=FILL2, outline=col, w=6 if hot else 4, r=16)
        if kind == "floppy":
            P.rect(x + 45, 380, x + 155, 490, fill=(30, 30, 40), outline=METAL, w=3, r=4)
            P.rect(x + 75, 380, x + 125, 420, fill=METAL, outline=None)
        else:
            P.circle(x + 100, 435, 60, fill=(110, 125, 130), outline=METAL, w=3)
            P.circle(x + 100, 435, 14, fill=METAL, outline=None)
        P.text(x + 100, 580, lab, 72, fill=col)
        if not hot and t > 1.4:
            P.rect(x + 20, 690, x + 180, 740, fill=(120, 30, 30), outline=RED, w=3, r=8)
            P.text(x + 100, 715, sc.get("tag", "TAKEN"), 26, fill=WHITE)
    return {"A": (130, 320, 350, 760), "B": (400, 320, 620, 760), "C": (670, 320, 890, 680)}

def big_text(P, t, sc):
    lines = sc.get("big", sc.get("show", "")).split("\n"); m = max(len(l) for l in lines)
    size = min(220, 1500 / max(1, m))
    for i, l in enumerate(lines):
        P.text(500, 500 + (i - (len(lines) - 1) / 2) * size * 1.15, l, size, fill=GREEN)
    if sc.get("sub"):
        P.text(500, 500 + len(lines) * size * 0.6 + 60, sc["sub"], 44, fill=YEL)
    return {}


def earth(P, t, sc):
    P.circle(500, 500, 300, fill=(14, 50, 95), outline=CY, w=5)
    blobs = [[(380, 300), (470, 270), (520, 330), (480, 420), (400, 430), (350, 370)],
             [(540, 470), (640, 450), (700, 520), (650, 640), (560, 660), (520, 560)],
             [(300, 520), (370, 500), (400, 600), (340, 680), (280, 610)]]
    for b in blobs: P.poly(b, fill=(40, 130, 70), outline=GREEN, w=3)
    for k in range(40):
        a = k * 2 * math.pi / 40
        if k % 2: P.line([(500 + 390 * math.cos(a), 500 + 390 * math.sin(a)), (500 + 390 * math.cos(a + 0.08), 500 + 390 * math.sin(a + 0.08))], fill=(90, 120, 110), w=3)
    a = t * 7.5 * 2 * math.pi / 2.0
    for k in range(12):
        aa = a - k * 0.06; P.circle(500 + 390 * math.cos(aa), 500 + 390 * math.sin(aa), 18 - k * 1.2, fill=(255, 240 - k * 10, 120), outline=None)
    P.text(500, 940, sc.get("label", "x7.5 / SECOND"), 44, fill=YEL)
    return {"earth": (200, 200, 800, 800), "orbit": (90, 90, 910, 910)}

def ruler(P, t, sc):
    x0, x1 = 130, 870; cm = (x1 - x0) / 6
    P.rect(90, 470, 910, 600, fill=(210, 190, 110), outline=(120, 100, 50), w=4, r=8)
    for i in range(61):
        x = x0 + i * cm / 10; h = 50 if i % 10 == 0 else (32 if i % 5 == 0 else 20)
        P.line([(x, 470), (x, 470 + h)], fill=(60, 45, 20), w=3 if i % 10 == 0 else 2)
        if i % 10 == 0: P.text(x, 560, str(i // 10), 30, fill=(60, 45, 20))
    f = min(1, (t % 2.2) / 1.4); hx = x0 + (x1 - x0) * f
    P.line([(x0, 400), (hx, 400)], fill=(255, 245, 150), w=14)
    P.line([(x0, 400), (hx, 400)], fill=WHITE, w=5)
    P.circle(hx, 400, 22, fill=(255, 250, 200), outline=YEL, w=4)
    P.text(500, 330, "LIGHT IN 1 TICK", 40, fill=YEL)
    P.text(500, 690, sc.get("ruler_label", "≈ 6 cm"), 64, fill=GREEN)
    return {"ruler": (80, 300, 920, 620), "beam": (100, 340, 500, 460)}

def moth(P, x, y, s, t, flap=True):
    f = 0.75 + 0.25 * math.sin(t * 14) if flap else 1
    BR = (120, 95, 70); BR2 = (90, 70, 50)
    for sgn in (-1, 1):
        P.poly([(x, y - 10 * s), (x + sgn * 120 * s * f, y - 90 * s), (x + sgn * 150 * s * f, y - 20 * s), (x + sgn * 20 * s, y + 5 * s)], fill=BR, outline=(60, 45, 30), w=3)
        P.poly([(x, y + 5 * s), (x + sgn * 100 * s * f, y + 30 * s), (x + sgn * 80 * s * f, y + 90 * s), (x + sgn * 10 * s, y + 40 * s)], fill=BR2, outline=(60, 45, 30), w=3)
        P.circle(x + sgn * 80 * s * f, y - 50 * s, 12 * s, fill=(70, 55, 40), outline=None)
        P.line([(x, y - 40 * s), (x + sgn * 30 * s, y - 100 * s), (x + sgn * 50 * s, y - 110 * s)], fill=(60, 45, 30), w=3)
    P.rect(x - 14 * s, y - 45 * s, x + 14 * s, y + 70 * s, fill=(80, 62, 45), outline=(50, 38, 25), w=2, r=14 * s)

def moth_logbook(P, t, sc):
    P.rect(150, 70, 850, 930, fill=(238, 232, 210), outline=(150, 140, 110), w=4, r=6)
    for k in range(18): P.line([(170, 130 + k * 44), (830, 130 + k * 44)], fill=(170, 190, 215), w=2)
    P.line([(240, 70), (240, 930)], fill=(220, 130, 130), w=2)
    INK = (40, 50, 110)
    rows = [(160, "1525  Started Cosine Tape"), (204, "      (Sine check)"), (248, "1545  Relay #70 Panel F"), (292, "      (moth) in relay.")]
    for y, s in rows: P.text(255, y, s, 30, fill=INK, anchor="lm")
    P.rect(330, 340, 670, 380, fill=(250, 250, 240), outline=None); P.rect(330, 600, 670, 640, fill=(250, 250, 240), outline=None)
    moth(P, 500, 490, 0.95, t, flap=False)
    P.text(500, 700, "First actual case of", 34, fill=INK)
    P.text(500, 745, "bug being found.", 34, fill=INK)
    P.text(255, 860, "1630  closed down.", 30, fill=INK, anchor="lm")
    return {"moth": (340, 360, 660, 620), "note": (230, 670, 770, 775), "time": (250, 225, 680, 315)}

def room_computer(P, t, sc):
    P.rect(30, 870, 970, 900, fill=(30, 40, 36), outline=None)
    alarm = sc.get("alarm")
    for c in range(5):
        x = 60 + c * 180
        P.rect(x, 180, x + 160, 870, fill=FILL, outline=METAL, w=4, r=6)
        P.text(x + 80, 210, "PANEL " + "ABCDEF"[c + 1], 18, fill=METAL)
        for r in range(9):
            for k in range(4):
                on = math.sin(t * (2 + (c * 7 + r * 3 + k) % 5) + c * r + k) > 0.2
                col = (RED if on else (60, 15, 15)) if alarm else ((255, 200, 80) if on else (60, 50, 20))
                P.circle(x + 30 + k * 33, 260 + r * 34, 9, fill=col, outline=None)
        for k in range(3):
            P.circle(x + 40 + k * 40, 620, 15, fill=FILL2, outline=GREEN, w=3)
            a = t * (1 + k) + c
            P.line([(x + 40 + k * 40, 620), (x + 40 + k * 40 + 12 * math.cos(a), 620 + 12 * math.sin(a))], fill=GREEN, w=3)
        for k in range(6): P.line([(x + 20 + k * 24, 700), (x + 20 + k * 24, 860)], fill=(40, 100, 70), w=4)
    P.rect(395, 940, 605, 960, fill=None, outline=None)
    return {"panel": (230, 170, 420, 880), "lights": (240, 240, 410, 570), "dials": (230, 590, 420, 650)}

def relay(P, t, sc):
    stuck = sc.get("moth")
    P.rect(120, 760, 880, 820, fill=FILL2, outline=METAL, w=4, r=6)
    P.rect(200, 380, 380, 760, fill=(150, 90, 40), outline=(90, 55, 25), w=4, r=12)
    for k in range(18): P.line([(200, 400 + k * 20), (380, 410 + k * 20)], fill=(110, 65, 30), w=3)
    P.rect(180, 350, 400, 385, fill=METAL, outline=None)
    click = 0 if stuck else (1 if (t % 0.8) < 0.4 else 0)
    ang = -0.18 + 0.18 * click
    px, py = 400, 330; L = 420
    ex, ey = px + L * math.cos(ang), py + L * math.sin(ang)
    P.line([(px, py), (ex, ey)], fill=METAL, w=18)
    P.circle(px, py, 18, fill=FILL2, outline=METAL, w=4)
    P.line([(380, 330), (380, 760)], fill=METAL, w=8)
    P.circle(ex, ey + 10, 14, fill=YEL, outline=None)
    P.rect(780, 360, 840, 760, fill=METAL, outline=None)
    P.rect(800, 340, 860, 370, fill=YEL, outline=None)
    if click and not stuck: P.text(830, 300, "CLICK", 34, fill=YEL)
    for k in range(6):
        P.line([(600 + k * 14, 330 + (k % 2) * 30), (614 + k * 14, 330 + ((k + 1) % 2) * 30)], fill=METAL, w=4)
    if stuck: moth(P, 800, 300, 0.55, t, flap=True)
    return {"coil": (180, 340, 410, 780), "contacts": (690, 180, 900, 440), "armature": (380, 220, 860, 420)}

def ssd(P, t, sc):
    P.rect(80, 420, 920, 580, fill=(8, 48, 28), outline=GREEN, w=4, r=8)
    for i in range(14):
        x = 92 + i * 8.5
        if 135 < x < 150: continue
        P.rect(x, 430, x + 5, 570, fill=YEL, outline=None)
    P.circle(920, 500, 26, fill=DARK, outline=METAL, w=4)
    P.rect(230, 440, 360, 560, fill=(30, 34, 50), outline=CY, w=3, r=4)
    for k, x in enumerate((420, 650)):
        on = blink(t, 2.2, k * 0.3)
        P.rect(x, 440, x + 190, 560, fill=(40, 60, 90) if on else (30, 34, 50), outline=CY, w=3, r=4)
    P.rect(420, 450, 840, 550, fill=(230, 230, 215), outline=None, r=6)
    P.text(630, 500, sc.get("label", "1 TB SSD"), 46, fill=(30, 30, 40))
    return {"label": (410, 440, 850, 560), "contacts": (80, 410, 230, 590), "chips": (220, 430, 370, 570)}

def storage_bar(P, t, sc):
    P.rect(90, 260, 910, 740, fill=FILL, outline=METAL, w=5, r=18)
    P.rect(140, 320, 260, 420, fill=FILL2, outline=GREEN, w=4, r=10)
    P.rect(160, 385, 240, 400, fill=GREEN, outline=None)
    P.text(290, 345, sc.get("drive", "Local Disk (C:)"), 40, fill=WHITE, anchor="lm")
    P.text(290, 400, sc.get("caption", "Total size"), 30, fill=METAL, anchor="lm")
    a, b = sc.get("from", 1000), sc.get("to", 931)
    v = a + (b - a) * min(1, max(0, (t - 0.4) / 1.6))
    P.text(500, 540, f"{v:.0f} GB", 120, fill=YEL if v < a - 1 else GREEN)
    P.rect(150, 650, 850, 690, fill=DARK, outline=METAL, w=3, r=6)
    P.rect(150, 650, 150 + 700 * (v / a), 690, fill=CY, outline=None, r=6)
    return {"number": (230, 460, 770, 620), "bar": (140, 630, 860, 710)}

def dram_cell(P, t, sc):
    mode = sc.get("mode", "refresh")
    bits = [1, 0, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
    period = 1.6
    sweep_row = None
    if mode == "refresh":
        ph = t % period; sweep_row = int(ph / period * 3 * 1.0) if ph > period * 0.75 else None
    for i, b in enumerate(bits):
        r, c = divmod(i, 4); x = 120 + c * 200; y = 160 + r * 250
        if b:
            if mode == "refresh": lvl = 1 - 0.5 * ((t + r * 0.15) % period) / period
            elif mode == "leak": lvl = max(0.12, 1 - 0.28 * t)
            else: lvl = max(0.0, 1 - 0.7 * t)
        else: lvl = 0
        P.rect(x, y, x + 160, y + 190, fill=DARK, outline=METAL, w=4, r=10)
        if lvl > 0:
            col = CY if lvl > 0.5 else (60, 140, 170)
            P.rect(x + 8, y + 182 - 174 * lvl, x + 152, y + 182, fill=col, outline=None, r=6)
        bit = "1" if (b and lvl > 0.3) else "0"
        P.text(x + 80, y + 95, bit, 70, fill=WHITE if bit == "1" else (90, 110, 100))
        if b and mode != "refresh" and lvl > 0.05:
            dy = (t * 160 + i * 37) % 60
            P.circle(x + 80, y + 200 + dy, 7, fill=CY, outline=None)
    if mode == "refresh":
        ph = (t % period) / period
        if ph > 0.8:
            yy = 140 + (ph - 0.8) / 0.2 * 760
            P.line([(90, yy), (910, yy)], fill=YEL, w=8)
            P.text(500, yy - 30, "REFRESH", 34, fill=YEL)
    if mode == "off":
        P.text(500, 935, "NO POWER", 48, fill=RED)
    return {"cell": (110, 150, 290, 360), "grid": (100, 140, 900, 870)}

def power_button(P, t, sc):
    press = 0.5 < t < 0.85
    s = 0.92 if press else 1.0
    on = t > 0.7
    if on:
        for k in range(3):
            rr = 300 + ((t - 0.7) * 160 + k * 60) % 180
            a = max(0, 1 - (rr - 300) / 180)
            P.circle(500, 500, rr, outline=tuple(int(v * a) for v in CY), w=4)
    P.circle(500, 500, 290 * s, fill=FILL, outline=METAL, w=10)
    P.circle(500, 500, 230 * s, fill=FILL2, outline=CY if on else (60, 90, 80), w=6)
    col = CY if on else METAL
    pts = []
    for k in range(29):
        a = math.radians(-60 + k * 10)
        pts.append((500 + 120 * s * math.sin(a + math.pi), 500 - 120 * s * math.cos(a + math.pi) * -1))
    arc = [(500 + 120 * s * math.cos(math.radians(a)), 500 + 120 * s * math.sin(math.radians(a))) for a in range(-55, 236, 10)]
    P.line(arc, fill=col, w=26)
    P.line([(500, 500 - 150 * s), (500, 500 - 20 * s)], fill=col, w=26)
    if press: P.text(500, 880, "CLICK", 48, fill=YEL)
    return {"button": (200, 200, 800, 800), "icon": (360, 330, 640, 640)}

def keyboard(P, t, sc):
    rows = [
        [("Esc", 70)] + [("F%d" % i, 58) for i in range(1, 11)] + [("Del", 80)],
        [("`", 58)] + [(str(i % 10), 58) for i in range(1, 11)] + [("Bksp", 110)],
        [("Tab", 90)] + [(c, 58) for c in "QWERTYUIOP"] + [("\\", 90)],
        [("Caps", 105)] + [(c, 58) for c in "ASDFGHJKL"] + [("Enter", 130)],
        [("Shift", 135)] + [(c, 58) for c in "ZXCVBNM"] + [("Shift", 165)],
        [("Ctrl", 100), ("Win", 70), ("Alt", 90), ("", 330), ("Alt", 90), ("Ctrl", 100)],
    ]
    press = [k.lower() for k in sc.get("press", [])]
    P.rect(40, 250, 960, 750, fill=FILL, outline=METAL, w=6, r=24)
    parts = {}
    for ri, row in enumerate(rows):
        total = sum(w for _, w in row) + 8 * (len(row) - 1)
        x = 500 - total / 2; y = 285 + ri * 74
        for lab, w in row:
            key = lab.lower(); idx = press.index(key) if key in press and key not in parts else -1
            down = idx >= 0 and t > 0.4 + idx * 0.35
            off = 6 if down else 0
            P.rect(x, y + off, x + w, y + 62 + off, fill=YEL if down else FILL2, outline=YEL if idx >= 0 else (50, 130, 85), w=3, r=8)
            if lab: P.text(x + w / 2, y + 31 + off, lab, 22 if len(lab) > 2 else 26, fill=DARK if down else GREEN)
            if key in ("f", "j"): P.line([(x + w / 2 - 10, y + 52 + off), (x + w / 2 + 10, y + 52 + off)], fill=DARK if down else WHITE, w=5)
            if key and key not in parts: parts[key] = (x - 10, y - 10, x + w + 10, y + 72)
            x += w + 8
    out = dict(parts); out["keyboard"] = (40, 250, 960, 750)
    out["homerow"] = (parts["a"][0], parts["a"][1], parts["l"][2], parts["l"][3])
    c, d = parts["ctrl"], parts["del"]
    out["combo"] = (c[0], d[1], d[2], c[3])
    return out

def _dot_along(P, pts, f, col=CY, r=7):
    segs = list(zip(pts, pts[1:])); L = [math.dist(a, b) for a, b in segs]; d = f * sum(L)
    for (a, b), l in zip(segs, L):
        if d <= l:
            g = d / l if l else 0; P.circle(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, r, fill=col, outline=None); return
        d -= l

def motherboard(P, t, sc):
    P.rect(120, 80, 880, 920, fill=(8, 38, 24), outline=GREEN, w=6, r=10)
    traces = [[(600, 300), (650, 300), (660, 310)], [(480, 420), (480, 520), (470, 560)], [(660, 700), (560, 700), (540, 685)],
              [(360, 300), (240, 300), (230, 260)], [(720, 640), (720, 600), (700, 590)], [(850, 610), (800, 610), (780, 620)]]
    for tr in traces: P.line(tr, fill=(30, 120, 70), w=4)
    for k, tr in enumerate(traces): _dot_along(P, tr, (t * 0.9 + k * 0.21) % 1)
    P.rect(135, 110, 235, 440, fill=FILL2, outline=METAL, w=4, r=4)
    for k in range(6): P.rect(155, 130 + k * 50, 215, 165 + k * 50, fill=(30, 40, 50), outline=METAL, w=2, r=3)
    P.rect(360, 180, 600, 420, fill=FILL2, outline=GREEN, w=5, r=8)
    P.rect(400, 220, 560, 380, fill=(30, 34, 50), outline=CY, w=4, r=6)
    P.text(480, 300, "CPU", 34, fill=CY)
    for i in range(4):
        x = 660 + i * 38
        P.rect(x, 140, x + 22, 480, fill=FILL2, outline=CY, w=3, r=3)
    P.rect(820, 520, 868, 710, fill=FILL2, outline=YEL, w=4, r=4)
    for k in range(10): P.rect(830, 530 + k * 17, 858, 542 + k * 17, fill=(70, 60, 20), outline=None)
    for y in (560, 790):
        P.rect(200, y, 760, y + 32, fill=FILL2, outline=GREEN, w=4, r=3)
        P.line([(215, y + 16), (745, y + 16)], fill=(40, 110, 70), w=3)
    P.rect(220, 650, 540, 715, fill=FILL2, outline=CY, w=4, r=6)
    for k in range(3): P.rect(250 + k * 90, 665, 320 + k * 90, 700, fill=(30, 50, 70), outline=None)
    P.text(380, 735, "M.2", 22, fill=CY)
    P.rect(610, 640, 740, 760, fill=FILL2, outline=METAL, w=4, r=8)
    for k in range(5): P.line([(625, 660 + k * 22), (725, 660 + k * 22)], fill=METAL, w=2)
    P.rect(280, 860, 350, 905, fill=(30, 34, 50), outline=YEL, w=3, r=3)
    P.text(315, 882, "BIOS", 14, fill=YEL)
    P.circle(430, 880, 20, fill=(40, 40, 40), outline=METAL, w=3)
    return {"socket": (350, 170, 610, 430), "ram_slots": (645, 130, 825, 490), "pcie": (190, 545, 770, 605),
            "m2": (205, 635, 555, 750), "chipset": (600, 630, 750, 770), "io": (125, 100, 245, 450),
            "power": (805, 505, 880, 720), "bios": (265, 845, 365, 915), "board": (120, 80, 880, 920)}

def gpu(P, t, sc):
    P.rect(80, 300, 880, 700, fill=(8, 38, 24) if sc.get("open") else FILL, outline=METAL, w=6, r=16)
    P.rect(880, 270, 925, 760, fill=FILL2, outline=METAL, w=4, r=4)
    for k in range(3): P.rect(890, 320 + k * 70, 915, 365 + k * 70, fill=DARK, outline=CY, w=3, r=3)
    P.rect(890, 560, 915, 620, fill=DARK, outline=YEL, w=3, r=3)
    P.rect(260, 700, 720, 740, fill=FILL2, outline=None)
    for i in range(36): P.rect(268 + i * 12.6, 705, 276 + i * 12.6, 740, fill=YEL, outline=None)
    if sc.get("open"):
        for pos in [(170, 330), (290, 330), (590, 330), (710, 330), (170, 600), (290, 600), (590, 600), (710, 600)]:
            P.rect(pos[0], pos[1], pos[0] + 90, pos[1] + 60, fill=(30, 34, 50), outline=CY, w=3, r=4)
        P.rect(390, 380, 610, 620, fill=(30, 34, 50), outline=GREEN, w=5, r=6)
        n = 12
        for r in range(n):
            for c in range(n):
                on = blink(t, 2.2, (r * 7 + c * 3) * 0.037)
                x = 402 + c * 17.5; y = 392 + r * 18.5
                P.rect(x, y, x + 13, y + 14, fill=GREEN if on else (25, 70, 45), outline=None)
    else:
        P.rect(100, 320, 860, 680, fill=FILL2, outline=(60, 110, 90), w=3, r=12)
        for cx in (290, 670):
            P.circle(cx, 500, 150, fill=DARK, outline=METAL, w=4)
            fan(P, cx, 500, 135, t * 10 + cx)
        P.text(480, 655, sc.get("gpu_label", "GPU"), 26, fill=GREEN)
    return {"fans": (120, 330, 840, 670), "core": (380, 370, 620, 630), "vram": (160, 320, 400, 400),
            "ports": (870, 300, 935, 640), "fingers": (250, 690, 730, 750), "card": (70, 260, 940, 760)}

def cooler(P, t, sc):
    P.rect(400, 850, 600, 900, fill=(8, 48, 28), outline=GREEN, w=4, r=4)
    P.text(500, 875, "CPU", 20, fill=GREEN)
    P.rect(392, 838, 608, 850, fill=(190, 190, 190), outline=None)
    P.rect(370, 770, 630, 838, fill=(120, 80, 50), outline=METAL, w=4, r=4)
    for x in (420, 470, 530, 580):
        P.line([(x, 790), (x, 730), (x + (x - 500) * 1.4, 680), (x + (x - 500) * 1.4, 180)], fill=(200, 120, 60), w=10)
    for k in range(27): P.line([(240, 190 + k * 19), (760, 190 + k * 19)], fill=METAL, w=3)
    P.circle(500, 445, 170, fill=DARK, outline=CY, w=5)
    fan(P, 500, 445, 155, t * 12, col=CY)
    for k in range(5):
        f = (t * 0.7 + k * 0.2) % 1
        y = 160 - f * 120; a = 1 - f
        col = (int(255 * a), int(110 * a), int(60 * a))
        P.line([(300 + k * 100 + 15 * math.sin(y / 15 + j), y - j * 12) for j in range(5)], fill=col, w=5)
    return {"fins": (230, 170, 770, 710), "fan": (320, 265, 680, 625), "base": (360, 760, 640, 910),
            "paste": (380, 820, 620, 870), "heat": (250, 20, 760, 200), "cooler": (220, 20, 780, 910)}

FLOW_BOXES = {"storage": (90, 110, 450, 300, "STORAGE", "SSD / HDD"), "ram": (550, 110, 910, 300, "RAM", "SHORT-TERM"),
              "cpu": (550, 420, 910, 610, "CPU", "THE BRAIN"), "gpu": (90, 420, 450, 610, "GPU", "GRAPHICS"),
              "screen": (290, 730, 710, 920, "SCREEN", "YOUR EYES")}
FLOW_ORDER = ["storage", "ram", "cpu", "gpu", "screen"]

def flow(P, t, sc):
    hl = sc.get("hl", [])
    ctr = {k: ((v[0] + v[2]) / 2, (v[1] + v[3]) / 2) for k, v in FLOW_BOXES.items()}
    for a, b in zip(FLOW_ORDER, FLOW_ORDER[1:]):
        on = a in hl and b in hl
        P.line([ctr[a], ctr[b]], fill=YEL if on else (40, 90, 60), w=8 if on else 3)
    for k, (x0, y0, x1, y1, name, sub) in FLOW_BOXES.items():
        on = k in hl
        P.rect(x0, y0, x1, y1, fill=FILL2 if on else FILL, outline=YEL if on else (50, 110, 75), w=6 if on else 3, r=14)
        P.text((x0 + x1) / 2, (y0 + y1) / 2 - 22, name, 44, fill=YEL if on else (70, 140, 100))
        P.text((x0 + x1) / 2, (y0 + y1) / 2 + 32, sub, 22, fill=WHITE if on else (60, 110, 85))
    ports = {("storage", "ram"): [(450, 205), (550, 205)], ("ram", "cpu"): [(730, 300), (730, 420)],
             ("cpu", "gpu"): [(550, 515), (450, 515)], ("gpu", "screen"): [(340, 610), (430, 730)]}
    legs = [ports[(a, b)] for a, b in zip(FLOW_ORDER, FLOW_ORDER[1:]) if a in hl and b in hl]
    for j in range(len(legs) * 2):
        f = (t * 0.9 + j / 2) % 1; leg = legs[j // 2]
        _dot_along(P, leg, f, col=CY, r=13)
    out = {k: (v[0] - 20, v[1] - 20, v[2] + 20, v[3] + 20) for k, v in FLOW_BOXES.items()}
    out["all"] = (60, 80, 940, 940)
    return out

def _spy(P, x, y, s, col=WHITE):
    P.poly([(x - 90 * s, y - 10 * s), (x - 50 * s, y - 70 * s), (x + 50 * s, y - 70 * s), (x + 90 * s, y - 10 * s)], fill=col, outline=None)
    P.rect(x - 120 * s, y - 14 * s, x + 120 * s, y + 4 * s, fill=col, outline=None, r=4)
    for dx in (-50, 50):
        P.circle(x + dx * s, y + 55 * s, 36 * s, fill=None, outline=col, w=10 * s)
    P.line([(x - 14 * s, y + 52 * s), (x + 14 * s, y + 52 * s)], fill=col, w=8 * s)

def browser(P, t, sc):
    inc = sc.get("incognito", True)
    bg = (40, 34, 60) if inc else FILL
    P.rect(60, 140, 940, 860, fill=bg, outline=METAL, w=6, r=18)
    P.rect(60, 140, 940, 230, fill=(28, 24, 44) if inc else FILL2, outline=METAL, w=6, r=18)
    for k, c in enumerate([RED, YEL, GREEN]): P.circle(110 + k * 45, 185, 13, fill=c, outline=None)
    P.rect(260, 160, 900, 210, fill=DARK, outline=(90, 80, 130), w=3, r=24)
    url = typed({"screen": sc.get("url", "incognito tab")}, t, cps=22)
    P.text(290, 185, url, 26, fill=WHITE, anchor="lm")
    if inc:
        _spy(P, 500, 420, 1.3 + 0.03 * math.sin(t * 3), col=(220, 215, 240))
        P.text(500, 640, sc.get("title", "You've gone Incognito"), 40, fill=WHITE)
        for k in range(3): P.rect(260, 700 + k * 40, 740 - k * 90, 718 + k * 40, fill=(80, 72, 110), outline=None, r=6)
    else:
        for k in range(6): P.rect(120, 280 + k * 80, 880 - (k % 3) * 120, 320 + k * 80, fill=(30, 70, 50), outline=None, r=6)
    P.rect(770, 760, 910, 840, fill=FILL2, outline=CY, w=4, r=10)
    P.line([(840, 775), (840, 815)], fill=CY, w=6); P.line([(820, 798), (840, 818), (860, 798)], fill=CY, w=6)
    P.line([(805, 826), (875, 826)], fill=CY, w=6)
    return {"icon": (330, 300, 670, 560), "url": (250, 150, 910, 220), "downloads": (750, 740, 930, 860),
            "page": (100, 260, 900, 840), "window": (50, 130, 950, 870)}

NET = [("you", "YOU", "YOUR DEVICE"), ("wifi", "WI-FI", "WORK / SCHOOL"), ("isp", "ISP", "INTERNET PROVIDER"), ("site", "WEBSITE", "EVERY SITE")]

def netpath(P, t, sc):
    hl = sc.get("hl", [])
    ys = [130 + i * 215 for i in range(4)]
    P.line([(500, ys[0] + 80), (500, ys[-1] + 80)], fill=(40, 90, 60), w=6)
    for j in range(3):
        f = (t * 0.45 + j / 3) % 1; P.circle(500, ys[0] + 80 + f * (ys[-1] - ys[0]), 12, fill=CY, outline=None)
    for (key, name, sub), y in zip(NET, ys):
        on = key in hl
        P.rect(180, y, 820, y + 160, fill=FILL2 if on else FILL, outline=YEL if on else (50, 110, 75), w=6 if on else 3, r=16)
        P.text(430, y + 62, name, 50, fill=YEL if on else (70, 140, 100))
        P.text(430, y + 118, sub, 24, fill=WHITE if on else (60, 110, 85))
        if on and key == "you":
            _spy(P, 720, y + 62, 0.5, col=YEL)
        elif on:
            open_ = 0.35 + 0.65 * abs(math.sin(t * 1.6))
            ex, ey = 720, y + 80
            P.poly([(ex - 60, ey), (ex, ey - 42 * open_), (ex + 60, ey), (ex, ey + 42 * open_)], fill=WHITE, outline=YEL, w=4)
            P.circle(ex + 10 * math.sin(t * 2), ey, 20 * open_ + 4, fill=DARK, outline=None)
        elif key == "you":
            _spy(P, 720, y + 62, 0.42, col=(200, 195, 225))
    out = {k: (170, y - 15, 830, y + 175) for (k, _, _), y in zip(NET, ys)}
    out["all"] = (150, 100, 850, 950)
    return out

def _lvl_col(v): return RED if v < 20 else (YEL if v < 80 else GREEN)

def battery(P, t, sc):
    a, b = sc.get("from", 100), sc.get("to", 100)
    v = a + (b - a) * min(1, max(0, (t - 0.3) / 1.8))
    P.rect(130, 330, 820, 670, fill=FILL, outline=METAL, w=10, r=40)
    P.rect(820, 430, 880, 570, fill=METAL, outline=None, r=10)
    P.rect(160, 360, 160 + 630 * v / 100, 640, fill=_lvl_col(v), outline=None, r=26)
    P.text(475, 500, f"{v:.0f}%", 130, fill=WHITE if v > 35 else _lvl_col(v))
    if sc.get("charging"):
        P.poly([(520, 180), (440, 300), (500, 300), (470, 400), (560, 260), (500, 260)], fill=YEL, outline=None)
    if sc.get("heat"):
        for k in range(5):
            f = (t * 0.7 + k * 0.2) % 1; y = 820 + 60 - f * 140; a2 = 1 - f
            P.line([(220 + k * 130 + 14 * math.sin(y / 14 + j), y - j * 14) for j in range(5)], fill=(int(255 * a2), int(110 * a2), int(60 * a2)), w=6)
    lab = sc.get("label")
    if lab: P.text(475, 250, lab, 50, fill=YEL)
    return {"level": (150, 350, 800, 650), "cell": (120, 320, 890, 680), "heat": (180, 680, 820, 900)}

def phone(P, t, sc):
    P.rect(290, 60, 710, 940, fill=FILL, outline=METAL, w=8, r=50)
    P.rect(315, 130, 685, 860, fill=DARK, outline=(60, 110, 90), w=3, r=20)
    P.rect(450, 85, 550, 105, fill=(30, 40, 40), outline=None, r=10)
    v = sc.get("level", 80)
    P.rect(560, 150, 640, 185, fill=None, outline=WHITE, w=3, r=6); P.rect(640, 160, 648, 175, fill=WHITE, outline=None)
    P.rect(565, 155, 565 + 70 * v / 100, 180, fill=_lvl_col(v), outline=None, r=4)
    lines = sc.get("screen", f"{v}%").split("\n")
    for i, l in enumerate(lines):
        P.text(500, 400 + i * 80 - (len(lines) - 1) * 40, l, 64 if i == 0 else 38, fill=WHITE if i == 0 else GREEN)
    if sc.get("charging"):
        P.poly([(510, 560), (460, 640), (500, 640), (480, 710), (545, 615), (505, 615)], fill=YEL, outline=None)
        P.line([(500, 940), (500, 1000)], fill=METAL, w=16)
    P.rect(450, 900, 550, 925, fill=(30, 40, 40), outline=METAL, w=2, r=8)
    return {"screen": (315, 130, 685, 860), "battery": (540, 135, 670, 200), "port": (420, 880, 580, 960), "phone": (280, 50, 720, 950)}

def phone_back(P, t, sc):
    P.rect(290, 60, 710, 940, fill=FILL, outline=METAL, w=8, r=50)
    P.rect(320, 95, 500, 275, fill=DARK, outline=METAL, w=5, r=36)
    for cx, cy in ((370, 145), (450, 145), (370, 225)):
        P.circle(cx, cy, 30, fill=(15, 25, 30), outline=CY, w=4)
    P.circle(450, 225, 12, fill=YEL, outline=None)
    taps = sc.get("taps", 2)
    for k in range(taps):
        f = (t * 1.6 - k * 0.35) % 1.6
        if f < 1:
            r = 40 + 150 * f
            P.circle(500, 560, r, fill=None, outline=YEL if f < 0.5 else CY, w=max(2, int(10 * (1 - f))))
    P.circle(500, 560, 26, fill=YEL, outline=None)
    P.text(500, 800, sc.get("label", "TAP TAP"), 54, fill=YEL)
    return {"camera": (310, 85, 510, 285), "tap": (330, 390, 670, 730), "back": (280, 50, 720, 950)}

def disk_blocks(P, t, sc):
    state = sc.get("state", "file"); rng_ = [(r * 7 + c * 3) % 11 for r in range(8) for c in range(10)]
    fileb = {12, 13, 14, 22, 23, 24, 25, 33, 34, 35}
    P.rect(90, 90, 910, 300, fill=FILL, outline=METAL, w=4, r=12)
    P.text(130, 135, "FILE TABLE", 32, fill=METAL, anchor="lm")
    P.text(130, 210, sc.get("filename", "vacation.jpg"), 46, fill=WHITE, anchor="lm")
    P.text(870, 210, "-> 10 blocks", 32, fill=CY, anchor="rm")
    if state != "file":
        P.line([(120, 210), (880, 210)], fill=RED, w=8)
        P.text(500, 270, "DELETED (SPACE MARKED FREE)", 26, fill=RED)
    for i in range(80):
        r, c = divmod(i, 10); x = 110 + c * 80; y = 360 + r * 70
        col, out = (20, 50, 35), (40, 90, 60)
        if rng_[i] < 3: col = (40, 70, 60)
        if i in fileb:
            if state in ("file", "deleted"): col, out = ((40, 120, 150) if state == "file" else (30, 85, 105)), CY
            if state == "overwritten" and i in (12, 13, 22, 23, 24): col, out = (150, 120, 30), YEL
            elif state == "overwritten": col, out = (30, 85, 105), CY
            if state == "trim":
                f = min(1, max(0, t - 0.6 - (i % 10) * 0.08))
                col = tuple(int(a * (1 - f) + b * f) for a, b in zip((30, 85, 105), (20, 50, 35))); out = (40, 90, 60) if f >= 1 else CY
        P.rect(x, y, x + 66, y + 56, fill=col, outline=out, w=3, r=6)
    return {"table": (80, 80, 920, 310), "grid": (100, 350, 910, 920), "file": (260, 420, 600, 640)}

def captcha(P, t, sc):
    P.rect(130, 380, 870, 620, fill=(240, 242, 245), outline=(200, 205, 210), w=4, r=10)
    P.rect(190, 445, 300, 555, fill=WHITE, outline=(140, 145, 150), w=5, r=8)
    P.text(330, 500, "I'm not a robot", 44, fill=(40, 40, 50), anchor="lm")
    P.circle(770, 480, 42, fill=None, outline=(70, 110, 200), w=10)
    P.poly([(800, 440), (830, 470), (790, 475)], fill=(70, 110, 200), outline=None)
    P.text(770, 565, "privacy - terms", 18, fill=(120, 120, 130))
    f = min(1, t / 2.2)
    pts = [(860 - 610 * g + 60 * math.sin(g * 9) * (1 - g), 860 - 360 * g + 40 * math.sin(g * 13) * (1 - g)) for g in [k / 40 * f for k in range(41)]]
    if sc.get("trail", True) and len(pts) > 1: P.line(pts, fill=CY, w=4)
    cx, cy = pts[-1]
    P.poly([(cx, cy), (cx, cy + 70), (cx + 18, cy + 52), (cx + 32, cy + 82), (cx + 44, cy + 76), (cx + 30, cy + 46), (cx + 54, cy + 46)], fill=WHITE, outline=DARK, w=3)
    if sc.get("checked") and t > 2.4:
        P.line([(210, 500), (240, 535), (285, 455)], fill=(40, 170, 80), w=14)
    return {"box": (170, 425, 320, 575), "widget": (120, 370, 880, 630), "cursor": (230, 480, 880, 900), "logo": (710, 420, 830, 590)}

def coffee_pot(P, t, sc):
    lvl = sc.get("level", 0.6)
    P.rect(520, 820, 900, 860, fill=FILL2, outline=METAL, w=4, r=6)
    P.poly([(590, 380), (830, 380), (870, 810), (550, 810)], fill=(20, 35, 32), outline=WHITE, w=5)
    top = 810 - 410 * lvl
    if lvl > 0.02: P.poly([(550 + 40 * (810 - top) / 430 * 0, top), (870 - 0, top), (870, 806), (552, 806)], fill=(90, 55, 30), outline=None)
    P.poly([(560, 300), (860, 300), (830, 380), (590, 380)], fill=(40, 40, 40), outline=METAL, w=4)
    P.line([(870, 450), (950, 470), (950, 700), (860, 720)], fill=METAL, w=14)
    for k in range(3):
        f = (t * 0.6 + k / 3) % 1; y = 280 - f * 120
        P.line([(660 + k * 50 + 10 * math.sin(y / 12 + j), y - j * 12) for j in range(4)], fill=tuple(int(c * (1 - f)) for c in WHITE), w=4)
    P.rect(90, 470, 290, 600, fill=FILL2, outline=GREEN, w=5, r=10)
    P.circle(290, 535, 40, fill=DARK, outline=CY, w=5)
    P.line([(190, 600), (140, 880)], fill=METAL, w=8); P.line([(190, 600), (240, 880)], fill=METAL, w=8); P.line([(190, 600), (190, 880)], fill=METAL, w=8)
    a = 0.5 + 0.5 * math.sin(t * 4)
    for y2 in (380, 810): P.line([(325, 535), (545, y2)], fill=(int(90 * a), int(220 * a), int(255 * a)), w=3)
    P.circle(150, 490, 10, fill=RED if (t % 1) < 0.5 else (90, 20, 20), outline=None)
    return {"pot": (530, 280, 900, 870), "camera": (80, 450, 340, 620), "level": (550, top - 20, 870, 810), "scene": (60, 260, 960, 900)}

def inbox(P, t, sc):
    P.rect(70, 100, 930, 900, fill=FILL, outline=METAL, w=6, r=16)
    P.rect(70, 100, 930, 190, fill=FILL2, outline=METAL, w=6, r=16)
    P.text(120, 145, "INBOX", 40, fill=WHITE, anchor="lm")
    n = sc.get("count", 999); P.text(880, 145, f"{n} unread", 30, fill=RED, anchor="rm")
    subs = sc.get("rows", ["YOU WON A PRIZE!!!", "Cheap watches 90% off", "Your account is locked", "Hot singles near you", "Claim your reward now", "Re: Re: FREE CRUISE", "Miracle weight loss"])
    off = (t * 40) % 100
    for i in range(8):
        y = 210 + i * 100 - off
        if y < 195 or y > 820: continue
        P.rect(100, y, 900, y + 80, fill=FILL2, outline=(60, 50, 50), w=2, r=8)
        P.rect(115, y + 20, 205, y + 60, fill=RED, outline=None, r=6); P.text(160, y + 40, sc.get("tag", "SPAM"), 20, fill=WHITE)
        P.text(230, y + 40, subs[i % len(subs)], 30, fill=WHITE, anchor="lm")
    return {"list": (90, 190, 910, 890), "row": (95, 200, 905, 300), "count": (600, 110, 920, 180)}

def spam_can(P, t, sc):
    for k in range(6):
        y = ((k * 170 + t * 90) % 1000)
        P.text(500 + 300 * math.sin(k * 1.7), y, "SPAM", 44, fill=(60, 130, 90))
    P.rect(260, 300, 740, 700, fill=(40, 70, 140), outline=METAL, w=8, r=70)
    P.rect(260, 300, 740, 370, fill=(150, 160, 170), outline=METAL, w=6, r=40)
    P.rect(300, 440, 700, 590, fill=YEL, outline=None, r=12)
    P.text(500, 515, sc.get("label", "SPAM"), 110, fill=(30, 50, 120))
    return {"can": (250, 290, 750, 710), "label": (290, 430, 710, 600)}

def qr_code(P, t, sc):
    N = 25; cell = 28; x0 = 500 - N * cell / 2; y0 = 500 - N * cell / 2
    P.rect(x0 - 40, y0 - 40, x0 + N * cell + 40, y0 + N * cell + 40, fill=WHITE, outline=None, r=10)
    def finder(r, c): return (r < 7 and c < 7) or (r < 7 and c >= N - 7) or (r >= N - 7 and c < 7)
    for r in range(N):
        for c in range(N):
            if finder(r, c): continue
            if (r * 31 + c * 17 + (r * c) % 7) % 5 < 2:
                P.rect(x0 + c * cell, y0 + r * cell, x0 + (c + 1) * cell, y0 + (r + 1) * cell, fill=DARK, outline=None)
    for (r, c) in ((0, 0), (0, N - 7), (N - 7, 0)):
        X, Y = x0 + c * cell, y0 + r * cell
        P.rect(X, Y, X + 7 * cell, Y + 7 * cell, fill=DARK, outline=None)
        P.rect(X + cell, Y + cell, X + 6 * cell, Y + 6 * cell, fill=WHITE, outline=None)
        P.rect(X + 2 * cell, Y + 2 * cell, X + 5 * cell, Y + 5 * cell, fill=DARK, outline=None)
    dmg = sc.get("damage", 0)
    if dmg:
        w = N * cell * math.sqrt(dmg)
        P.poly([(x0 + N * cell - w * 1.1, y0 + N * cell), (x0 + N * cell - w * 0.9, y0 + N * cell - w * 0.95), (x0 + N * cell - w * 0.3, y0 + N * cell - w * 1.1),
                (x0 + N * cell + 10, y0 + N * cell - w * 0.8), (x0 + N * cell + 10, y0 + N * cell + 10)], fill=(110, 70, 40), outline=None)
    if sc.get("scan"):
        y = y0 + ((t * 0.5) % 1) * N * cell
        P.line([(x0 - 60, y), (x0 + N * cell + 60, y)], fill=RED, w=6)
    if sc.get("ok") and t > 1.2:
        P.circle(780, 220, 70, fill=GREEN, outline=None); P.line([(745, 222), (772, 250), (820, 192)], fill=DARK, w=16)
    S = N * cell
    return {"code": (x0 - 50, y0 - 50, x0 + S + 50, y0 + S + 50), "finder": (x0 - 20, y0 - 20, x0 + 7 * cell + 20, y0 + 7 * cell + 20),
            "damage": (x0 + S * 0.5, y0 + S * 0.5, x0 + S + 20, y0 + S + 20)}

def _arrow(P, x0, y0, x1, y1, col, w=10):
    P.line([(x0, y0), (x1, y1)], fill=col, w=w)
    a = math.atan2(y1 - y0, x1 - x0); L = 34
    P.poly([(x1 + 10 * math.cos(a), y1 + 10 * math.sin(a)), (x1 - L * math.cos(a - 0.5), y1 - L * math.sin(a - 0.5)),
            (x1 - L * math.cos(a + 0.5), y1 - L * math.sin(a + 0.5))], fill=col, outline=None)

def bars(P, t, sc):
    """Labelled bars that grow in. items: [[label, value, text], ...]; log: use a log scale."""
    items = sc.get("items", [["A", 1, "1"], ["B", 10, "10"]]); n = len(items)
    vals = [math.log10(max(1, v)) + 1 if sc.get("log") else v for _, v, _ in items]; vm = max(vals)
    gap = min(260, 760 / max(1, n)); y0 = 560 - gap * (n - 1) / 2; parts = {}
    if sc.get("title"): P.text(500, y0 - 150, sc["title"], 50, fill=CY)
    for i, ((lab, v, txt), vv) in enumerate(zip(items, vals)):
        y = y0 + i * gap; g = min(1, max(0, (t - 0.3 - i * 0.35) / 0.8)); g = 1 - (1 - g) ** 3
        col = [RED, YEL, CY, GREEN, GREEN][min(4, int(4 * vv / vm))] if sc.get("ramp", True) else GREEN
        P.text(60, y - 50, lab, 50, fill=WHITE, anchor="lm")
        P.rect(60, y - 10, 940, y + 70, fill=DARK, outline=(40, 90, 60), w=3, r=12)
        if g > 0: P.rect(60, y - 10, 60 + 880 * vv / vm * g, y + 70, fill=col, outline=None, r=12)
        P.text(940, y - 50, txt, 48, fill=col, anchor="rm"); parts[f"bar{i}"] = (40, y - 100, 960, y + 90)
    parts["all"] = (30, y0 - 200, 970, y0 + gap * (n - 1) + 100)
    return parts

def airflow(P, t, sc):
    P.rect(200, 120, 800, 900, fill=FILL, outline=METAL, w=8, r=16)
    P.rect(450, 230, 740, 560, fill=FILL2, outline=(60, 110, 90), w=3, r=6)  # motherboard
    P.rect(540, 330, 640, 430, fill=DARK, outline=GREEN, w=3)
    P.rect(460, 600, 760, 660, fill=FILL2, outline=GREEN, w=3, r=6); P.text(610, 630, "GPU", 26, fill=GREEN)
    P.rect(220, 760, 520, 880, fill=FILL2, outline=METAL, w=3, r=6); P.text(370, 820, "PSU", 26, fill=METAL)
    for y in (290, 470, 650): fan(P, 235, y, 70, t * 9, col=CY)
    fan(P, 770, 330, 60, -t * 9, col=RED)
    for x in (420, 600): fan(P, x, 150, 55, t * 9, col=RED)
    m = (t * 0.9) % 1; bad = sc.get("bad")
    for y in (290, 470, 650):
        x = 120 + 140 * m
        _arrow(P, x - 70, y, x + (60 if not bad else 20), y, CY)
    for k in range(3):
        f = (t * 0.7 + k / 3) % 1
        P.circle(300 + 330 * f, 600 - 250 * f, 9, fill=YEL, outline=None)
    _arrow(P, 830 + 60 * m, 330, 900 + 60 * m, 330, RED); _arrow(P, 420, 80 - 40 * m, 420, 40 - 40 * m, RED)
    _arrow(P, 600, 80 - 40 * m, 600, 40 - 40 * m, RED)
    P.text(250, 960, "COOL IN", 34, fill=CY); P.text(760, 960, "HOT OUT", 34, fill=RED)
    return {"front": (100, 200, 400, 740), "rear": (680, 230, 960, 430), "top": (330, 0, 690, 260), "inside": (400, 200, 800, 700), "case": (100, 0, 960, 1000)}

def sizes(P, t, sc):
    """Motherboard form factors drawn to scale (ATX 305x244mm, micro-ATX 244x244, mini-ITX 170x170)."""
    k = 2.6; x0, y0 = 183, 175
    for name, w_, h_, col in (("ATX", 244, 305, GREEN), ("MICRO-ATX", 244, 244, CY), ("MINI-ITX", 170, 170, YEL)):
        P.rect(x0, y0, x0 + w_ * k, y0 + h_ * k, fill=None, outline=col, w=6, r=6)
        P.text(x0 + w_ * k - 16, y0 + h_ * k - 36, name, 46, fill=col, anchor="rm")
    P.text(500, 115, "TO SCALE", 46, fill=WHITE)
    return {"atx": (160, 150, 840, 990), "itx": (160, 150, 650, 640), "all": (60, 80, 940, 1000)}

def usb_plug(P, t, sc):
    """USB-A plug moving toward a port. state: wrong (bounces off), right (slides in), usbc (oval, either way)."""
    st = sc.get("state", "wrong")
    P.rect(250, 120, 750, 360, fill=FILL, outline=METAL, w=6, r=10)  # port housing
    if st == "usbc":
        P.rect(330, 190, 670, 290, fill=DARK, outline=CY, w=6, r=50); P.rect(390, 228, 610, 252, fill=CY, outline=None, r=8)
        P.text(500, 80, "USB-C", 46, fill=CY)
    else:
        P.rect(300, 170, 700, 310, fill=DARK, outline=GREEN, w=5, r=4); P.rect(320, 180, 680, 225, fill=FILL2, outline=GREEN, w=3)
        P.text(500, 80, "PORT", 40, fill=METAL)
    k = (t * 0.8) % 1.0
    if st == "wrong": y = 650 - 260 * math.sin(math.pi * min(1, k * 1.3))
    else: y = 650 - 280 * min(1, k * 1.6)
    flip = st == "wrong" and int(t * 0.8) % 2 == 1
    if st == "usbc":
        P.rect(360, y - 130, 640, y + 20, fill=FILL2, outline=CY, w=5, r=40)
    else:
        P.rect(320, y - 140, 680, y, fill=FILL2, outline=GREEN, w=5, r=4)
        yb = y - 100 if not flip else y - 40
        P.rect(340, yb - 25, 660, yb + 25, fill=WHITE if not flip else YEL, outline=None)
    P.rect(380, y, 620, y + 260, fill=FILL, outline=METAL, w=5, r=14); P.line([(500, y + 260), (500, 1000)], fill=METAL, w=22)
    if st == "wrong" and k > 0.25 and k < 0.6: P.text(820, 420, "X", 120, fill=RED)
    if st != "wrong" and k > 0.6: P.text(820, 420, "OK", 90, fill=GREEN)
    return {"port": (220, 40, 780, 400), "plug": (280, 300, 720, 950), "all": (150, 30, 900, 980)}

def runes(P, t, sc):
    """Bluetooth's runes: mode H (Hagall), B (Bjarkan), both side by side, or merge (the logo)."""
    mode = sc.get("mode", "merge")
    def hag(cx, col, w=16):
        P.line([(cx, 220), (cx, 780)], fill=col, w=w); P.line([(cx - 150, 380), (cx + 150, 620)], fill=col, w=w); P.line([(cx + 150, 380), (cx - 150, 620)], fill=col, w=w)
    def bjk(cx, col, w=16):
        P.line([(cx, 220), (cx, 780)], fill=col, w=w)
        P.line([(cx, 220), (cx + 170, 360), (cx, 500), (cx + 170, 640), (cx, 780)], fill=col, w=w)
    if mode == "H": hag(500, YEL); P.text(500, 880, "H  (HAGALL)", 48, fill=YEL)
    elif mode == "B": bjk(440, CY); P.text(500, 880, "B  (BJARKAN)", 48, fill=CY)
    elif mode == "both": hag(290, YEL); bjk(640, CY); P.text(290, 880, "H", 60, fill=YEL); P.text(700, 880, "B", 60, fill=CY)
    else:
        f = min(1, max(0, t - 0.4) / 1.2)
        P.rect(310, 140, 690, 860, fill=(20, 70, 160) if f > 0.6 else None, outline=CY if f > 0.6 else None, w=6, r=190)
        hag(500 - 180 * (1 - f), YEL if f < 1 else WHITE, 14); bjk(470 + 200 * (1 - f), CY if f < 1 else WHITE, 14)
        if f >= 1: P.text(500, 940, "H + B", 48, fill=WHITE)
    return {"rune": (150, 180, 850, 920), "logo": (260, 120, 740, 980)}

def router(P, t, sc):
    P.rect(260, 640, 740, 800, fill=FILL, outline=METAL, w=6, r=20)
    for x in (330, 670): P.line([(x, 640), (x, 420)], fill=METAL, w=14)
    for i in range(5): P.circle(360 + i * 70, 720, 12, fill=GREEN if blink(t, 2, i * 0.2) else FILL2, outline=None)
    for k in range(4):
        f = (t * 0.6 + k / 4) % 1; r = 80 + 420 * f
        a = [(500 + r * math.cos(math.radians(d)), 600 - r * math.sin(math.radians(d))) for d in range(40, 141, 5)]
        if f < 0.95: P.line(a, fill=CY if f < 0.6 else (40, 110, 140), w=10)
    P.text(500, 880, sc.get("label", "Wi-Fi"), 60, fill=CY)
    return {"router": (220, 380, 780, 830), "waves": (100, 60, 900, 640)}

def brick_phone(P, t, sc):
    P.line([(600, 230), (600, 60)], fill=METAL, w=18); P.circle(600, 55, 16, fill=METAL, outline=None)
    P.rect(360, 220, 640, 960, fill=FILL, outline=METAL, w=8, r=30)
    P.rect(390, 270, 610, 420, fill=(150, 190, 120), outline=(60, 90, 50), w=4, r=6)
    lines = sc.get("screen", "").split("\n"); n = int(t * 14)
    shown = []
    for l in lines: shown.append(l[:max(0, n)]); n -= len(l)
    for i, l in enumerate(shown): P.text(400, 300 + i * 40, l, 30, fill=(20, 40, 20), anchor="lm")
    for r in range(4):
        for c in range(3): P.rect(400 + c * 75, 470 + r * 95, 460 + c * 75, 530 + r * 95, fill=FILL2, outline=(60, 110, 90), w=3, r=8)
    P.text(500, 900, sc.get("label", "1992"), 36, fill=YEL)
    return {"screen": (370, 250, 630, 440), "phone": (330, 30, 670, 980)}

def mic_phone(P, t, sc):
    P.rect(290, 60, 710, 940, fill=FILL, outline=METAL, w=8, r=50); P.rect(315, 130, 685, 860, fill=DARK, outline=(60, 110, 90), w=3, r=20)
    on = sc.get("listening", True); col = RED if on else GREEN
    P.rect(450, 330, 550, 520, fill=None, outline=col, w=12, r=50)
    P.line([(410, 470), (410, 520), (450, 570), (550, 570), (590, 520), (590, 470)], fill=col, w=10); P.line([(500, 570), (500, 640)], fill=col, w=10)
    P.line([(450, 640), (550, 640)], fill=col, w=10)
    if on:
        for k in range(3):
            f = (t * 0.9 + k / 3) % 1; r = 130 + 160 * f
            for sgn in (-1, 1):
                a = [(500 + sgn * r * math.cos(math.radians(d)), 450 - r * math.sin(math.radians(d))) for d in range(-35, 36, 5)]
                P.line(a, fill=col, w=6)
    else: P.line([(400, 300), (600, 680)], fill=RED, w=12)
    P.text(500, 760, sc.get("label", "LISTENING?"), 40, fill=col)
    return {"mic": (360, 280, 640, 700), "phone": (280, 50, 720, 950)}

WOOD = (190, 130, 70); WOOD2 = (120, 78, 40)

def wood_mouse(P, t, sc):
    """Engelbart's first mouse: a wooden block, two perpendicular wheels, one button, a cord tail."""
    dx = 40 * math.sin(t * 1.3)
    # cord "tail" out the back (top)
    tail = [(500 + dx, 300)] + [(500 + dx + 60 * math.sin(k * 0.6 + t * 2), 300 - k * 28) for k in range(1, 9)]
    P.line(tail, fill=METAL, w=10)
    P.rect(330 + dx, 300, 670 + dx, 760, fill=WOOD2, outline=WOOD, w=8, r=30)
    for k in range(6):
        P.line([(350 + dx, 340 + k * 70), (650 + dx, 350 + k * 70)], fill=(140, 92, 50), w=3)
    P.rect(560 + dx, 330, 640 + dx, 400, fill=RED, outline=WHITE, w=4, r=10)
    # wheels (seen through the block): one vertical, one horizontal, spinning ticks
    P.rect(390 + dx, 560, 430 + dx, 720, fill=DARK, outline=CY, w=5, r=12)
    P.rect(450 + dx, 640, 620 + dx, 680, fill=DARK, outline=CY, w=5, r=12)
    for k in range(4):
        yy = 570 + ((k * 40 + t * 120) % 140); P.line([(394 + dx, yy), (426 + dx, yy)], fill=CY, w=3)
        xx = 460 + ((k * 40 + t * 120) % 150); P.line([(xx, 644), (xx, 676)], fill=CY, w=3)
    if sc.get("label"): P.text(500, 860, sc["label"], 48, fill=YEL)
    return {"mouse": (300 + dx, 280, 700 + dx, 780), "wheels": (370 + dx, 540, 640 + dx, 740),
            "button": (530 + dx, 300, 670 + dx, 430), "tail": (380, 40, 620, 320)}

def cookie(P, t, sc):
    """A browser cookie: a chocolate-chip cookie holding a little name=value note."""
    for k in range(8):
        a = k * math.pi / 4 + t * 0.4
        P.text(500 + 400 * math.cos(a), 470 + 400 * math.sin(a), "01"[k % 2], 40, fill=(50, 110, 80))
    P.circle(500, 470, 300, fill=(150, 100, 50), outline=(220, 170, 100), w=8)
    for (x, y) in [(380, 330), (620, 360), (330, 520), (560, 610), (450, 660), (680, 540), (520, 300)]:
        P.circle(x, y, 26, fill=(60, 35, 20), outline=None)
    bob = 8 * math.sin(t * 3)
    P.rect(300, 420 + bob, 700, 520 + bob, fill=DARK, outline=YEL, w=5, r=14)
    P.text(500, 470 + bob, sc.get("data", "cart=123"), 46, fill=YEL)
    if sc.get("label"): P.text(500, 880, sc["label"], 48, fill=YEL)
    return {"cookie": (180, 150, 820, 790), "data": (280, 390, 720, 550)}

def power_symbols(P, t, sc):
    """IEC power symbols: line = on, circle = off, line in broken circle = standby/power."""
    mode = sc.get("mode", "all")
    def sym(cx, cy, kind, col):
        if kind in ("on", "standby", "toggle"): P.line([(cx, cy - 110), (cx, cy - 10 if kind == "standby" else cy + 20 if kind == "toggle" else cy + 110)], fill=col, w=22)
        if kind == "off": P.circle(cx, cy, 100, outline=col, w=22)
        if kind == "toggle": P.circle(cx, cy, 110, outline=col, w=18)
        if kind == "standby":
            arc = [(cx + 100 * math.cos(math.radians(a)), cy + 100 * math.sin(math.radians(a))) for a in range(-55, 236, 8)]
            P.line(arc, fill=col, w=22)
    if mode == "all":
        items = [(250, 240, "on", "ON"), (750, 240, "off", "OFF"), (500, 700, "standby", "POWER")]
    elif mode == "merge":
        f = min(1, t / 1.5)
        items = [(250 + 250 * f, 450, "on", ""), (750 - 250 * f, 450, "off", "")] if f < 1 else [(500, 450, "standby", "1 + 0")]
    else:
        items = [(500, 450, mode, {"on": "1 = ON", "off": "0 = OFF", "standby": "STANDBY", "toggle": "ON / OFF"}[mode])]
    for cx, cy, kind, lab in items:
        P.circle(cx, cy, 170, fill=FILL, outline=METAL, w=6)
        sym(cx, cy, kind if kind != "off" or mode != "merge" else "off", CY if kind != "standby" else YEL)
        if lab: P.text(cx, cy + 215, lab, 52, fill=YEL)
    return {"all": (40, 40, 960, 960), "left": (60, 50, 440, 490), "right": (560, 50, 940, 490), "bottom": (300, 510, 700, 960), "center": (300, 250, 700, 720)}

def _apple_pts(cx, cy, sx, sy, n=90):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        d_up = (a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
        d_dn = (a - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
        r = 1 - 0.16 * math.exp(-(d_up / 0.28) ** 2) - 0.07 * math.exp(-(d_dn / 0.3) ** 2)
        wide = 1 + 0.06 * math.sin(a) * -1
        pts.append((cx + sx * r * math.cos(a) * wide, cy + sy * r * math.sin(a)))
    return pts

def _clip_band(pts, y0, y1):
    def clip(poly, keep, inter):
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            if keep(b):
                if not keep(a): out.append(inter(a, b))
                out.append(b)
            elif keep(a): out.append(inter(a, b))
        return out
    def iy(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1e-9), y)
    q = clip(pts, lambda p: p[1] >= y0, iy(y0))
    return clip(q, lambda p: p[1] <= y1, iy(y1)) if q else []

RAINBOW = [(97, 187, 70), (253, 184, 39), (245, 130, 31), (224, 58, 62), (150, 61, 151), (0, 157, 220)]

def apple_logo(P, t, sc, cx=500, cy=520, s=1.0, mode=None):
    """An apple logo. mode: bite (outline with bite), rainbow (1977 stripes), plain (no bite),
    cherry (small round fruit, for scale), newton (1976 tree sketch)."""
    mode = mode or sc.get("mode", "bite")
    if mode == "newton":
        P.rect(140, 120, 860, 880, fill=(40, 34, 22), outline=(200, 170, 110), w=8, r=10)
        P.rect(470, 450, 530, 760, fill=(90, 70, 40), outline=(200, 170, 110), w=4)
        P.circle(500, 360, 220, fill=(30, 60, 30), outline=(200, 170, 110), w=6)
        fy = 380 + ((t * 160) % 300); P.circle(620, fy, 22, fill=RED, outline=WHITE, w=3)
        P.circle(640, 660, 30, fill=None, outline=(220, 200, 160), w=6)
        P.line([(640, 690), (640, 760), (600, 760)], fill=(220, 200, 160), w=6)
        P.line([(640, 710), (700, 690)], fill=(220, 200, 160), w=6)
        P.rect(220, 790, 780, 850, fill=(120, 90, 50), outline=(220, 200, 160), w=4, r=6)
        P.text(500, 820, "APPLE COMPUTER CO.", 30, fill=(240, 225, 190))
        if sc.get("label"): P.text(500, 950, sc["label"], 44, fill=YEL)
        return {"logo": (130, 110, 870, 890), "apple": (540, 300, 760, 520), "tree": (260, 120, 740, 600)}
    if mode == "cherry":
        bob = 10 * math.sin(t * 2.5)
        for dx in (-90, 90):
            P.line([(cx + dx, cy - 40 + bob), (cx, cy - 260 + bob)], fill=GREEN, w=8)
            P.circle(cx + dx, cy + 40 + bob, 110, fill=(170, 30, 50), outline=RED, w=6)
            P.circle(cx + dx - 40, cy + bob, 20, fill=(255, 150, 160), outline=None)
        if sc.get("label"): P.text(500, 880, sc["label"], 52, fill=YEL)
        return {"logo": (cx - 260, cy - 300, cx + 260, cy + 200)}
    sx, sy = 250 * s, 270 * s
    pts = _apple_pts(cx, cy, sx, sy)
    if mode == "rainbow":
        top, bot = cy - sy * 0.85, cy + sy
        h = (bot - top) / 6
        for k, col in enumerate(RAINBOW):
            band = _clip_band(pts, top + k * h - (60 * s if k == 0 else 0), top + (k + 1) * h)
            if len(band) > 2: P.poly(band, fill=col, outline=None, w=1)
    else:
        P.poly(pts, fill=FILL2, outline=GREEN, w=8)
    # leaf
    lx, ly = cx + 30 * s, cy - sy * 0.95
    leaf = [(lx, ly), (lx + 40 * s, ly - 110 * s), (lx + 130 * s, ly - 150 * s), (lx + 90 * s, ly - 50 * s)]
    P.poly(leaf, fill=RAINBOW[0] if mode == "rainbow" else FILL2, outline=None if mode == "rainbow" else GREEN, w=6)
    if mode in ("bite", "rainbow"):
        bite = min(1, max(0, t / 0.8)) if sc.get("animate") else 1
        if bite > 0:
            P.circle(cx + sx * 1.02, cy - sy * 0.1, 100 * s * bite, fill=DARK, outline=None)
    if sc.get("label"): P.text(500, 900, sc["label"], 52, fill=YEL)
    return {"logo": (cx - sx - 40, cy - sy - 170 * s, cx + sx + 40, cy + sy + 40),
            "bite": (cx + sx * 0.55, cy - sy * 0.5, cx + sx * 1.3, cy + sy * 0.4)}

def _cmd_glyph(P, cx, cy, s, col, w):
    r = s * 0.55
    for sx in (-1, 1):
        P.line([(cx + sx * s, cy - s - r), (cx + sx * s, cy + s + r)], fill=col, w=w)
        P.line([(cx - s - r, cy + sx * s), (cx + s + r, cy + sx * s)], fill=col, w=w)
        for sy in (-1, 1):
            P.circle(cx + sx * (s + r), cy + sy * (s + r), r, fill=None, outline=col, w=w)

def cmd_symbol(P, t, sc):
    """The Mac command symbol. mode: glyph (big symbol), key (keycap), sign (sightseeing road sign), both (key with apple + symbol)."""
    mode = sc.get("mode", "glyph")
    pulse = 1 + 0.03 * math.sin(t * 3)
    if mode == "sign":
        P.rect(485, 600, 515, 960, fill=METAL, outline=None)
        P.rect(250, 150, 750, 650, fill=(30, 70, 150), outline=WHITE, w=14, r=20)
        _cmd_glyph(P, 500, 400, 80 * pulse, WHITE, 18)
        if sc.get("label"): P.text(500, 720, sc["label"], 48, fill=YEL)
        return {"sign": (230, 130, 770, 670), "glyph": (300, 200, 700, 600), "post": (230, 130, 770, 960)}
    if mode in ("key", "both"):
        P.rect(230, 230, 770, 770, fill=FILL, outline=METAL, w=10, r=50)
        P.rect(270, 260, 730, 700, fill=FILL2, outline=(60, 120, 90), w=4, r=36)
        if mode == "both":
            apple_logo(P, t, {}, cx=380, cy=410, s=0.28, mode="bite")
            _cmd_glyph(P, 600, 400, 45, GREEN, 10)
        else:
            _cmd_glyph(P, 500, 430, 70 * pulse, GREEN, 14)
        P.text(500, 640, sc.get("keytext", "command"), 44, fill=WHITE)
        if sc.get("label"): P.text(500, 880, sc["label"], 48, fill=YEL)
        return {"key": (210, 210, 790, 790), "glyph": (300, 260, 700, 620)}
    _cmd_glyph(P, 500, 470, 130 * pulse, GREEN, 22)
    if sc.get("label"): P.text(500, 880, sc["label"], 52, fill=YEL)
    return {"glyph": (170, 140, 830, 800)}

def imac(P, t, sc):
    """1998 translucent iMac G3: rounded body, CRT screen, handle. Keys: screen, label, logo_text."""
    body = sc.get("color") and tuple(sc["color"]) or CY
    P.rect(170, 110, 830, 760, fill=(14, 52, 70), outline=body, w=7, r=120)
    for k in range(7): P.line([(230 + k * 18, 170), (210 + k * 18, 700)], fill=(30, 90, 110), w=2)
    P.rect(250, 170, 750, 540, fill=DARK, outline=GREEN, w=5, r=30)
    draw_screen_text(P, 285, 205, 720, typed(sc, t), 40)
    P.circle(500, 600, 22, fill=FILL2, outline=WHITE, w=3)
    P.text(500, 660, sc.get("logo_text", "iMac"), 54, fill=WHITE)
    P.rect(300, 715, 700, 745, fill=(20, 70, 90), outline=body, w=3, r=12)
    P.poly([(380, 760), (620, 760), (660, 840), (340, 840)], fill=(14, 52, 70), outline=body, w=4)
    P.rect(260, 840, 740, 870, fill=FILL2, outline=METAL, w=4, r=10)
    if sc.get("label"): P.text(500, 945, sc["label"], 50, fill=YEL)
    return {"screen": (250, 170, 750, 540), "logo": (380, 570, 620, 700), "imac": (170, 110, 830, 870)}

def start_menu(P, t, sc):
    """A 90s desktop. mode: 'old' (three buttons: flag, eye, ?), 'start' (Start button), 'open' (menu open).
    Keys: button (label), hl (menu item to highlight), label."""
    mode = sc.get("mode", "open")
    P.rect(60, 120, 940, 860, fill=(10, 40, 44), outline=METAL, w=6, r=14)
    for i, (y, nm) in enumerate([(190, "My Computer"), (300, "Recycle Bin")]):
        P.rect(100, y - 30, 160, y + 20, fill=FILL2, outline=GREEN, w=3, r=4)
        P.text(130, y + 45, nm, 18, fill=WHITE)
    P.rect(60, 790, 940, 860, fill=(190, 190, 190), outline=(90, 90, 90), w=3)
    parts = {"desktop": (60, 120, 940, 790), "taskbar": (60, 780, 940, 870)}
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    if mode == "old":
        for i, (x, g) in enumerate([(75, "flag"), (175, "eye"), (275, "?")]):
            P.rect(x, 800, x + 85, 850, fill=(215, 215, 215), outline=(40, 40, 40), w=3)
            cx = x + 42
            if g == "flag":
                for j, c in enumerate([(220, 60, 40), (60, 170, 60), (50, 90, 220), (240, 200, 40)]):
                    P.rect(cx - 18 + (j % 2) * 19, 808 + (j // 2) * 17, cx - 1 + (j % 2) * 19, 823 + (j // 2) * 17, fill=c, outline=None)
            elif g == "eye":
                P.circle(cx, 825, 15, fill=WHITE, outline=(40, 40, 40), w=3); P.circle(cx, 825, 6, fill=(20, 20, 20), outline=None)
            else:
                P.text(cx, 825, "?", 36, fill=(20, 20, 20))
        if t % 1.2 < 0.8: P.text(500, 460, sc.get("big", "???"), 130, fill=YEL)
        parts["button"] = (60, 760, 380, 870)
    else:
        lab = sc.get("button", "Start")
        P.rect(70, 800, 230, 850, fill=(215, 215, 215), outline=YEL if mode == "start" and pulse > 0.5 else (40, 40, 40), w=4)
        for j, c in enumerate([(220, 60, 40), (60, 170, 60), (50, 90, 220), (240, 200, 40)]):
            P.rect(82 + (j % 2) * 15, 810 + (j // 2) * 15, 95 + (j % 2) * 15, 822 + (j // 2) * 15, fill=c, outline=None)
        P.text(165, 825, lab, 30, fill=(20, 20, 20))
        P.text(880, 825, "8:24 AM", 22, fill=(20, 20, 20), anchor="rm")
        parts["button"] = (60, 700, 400, 870)
        if mode == "open":
            items = sc.get("items", ["Programs", "Documents", "Settings", "Find", "Help", "Run...", "Shut Down..."])
            n = len(items); h = 70; y0 = 790 - n * h - 10
            P.rect(70, y0, 520, 795, fill=(215, 215, 215), outline=(40, 40, 40), w=4)
            P.rect(70, y0, 120, 795, fill=(40, 40, 120), outline=None)
            hl = sc.get("hl")
            for i, it in enumerate(items):
                y = y0 + 10 + i * h
                if hl and it.startswith(hl) and pulse > 0.3:
                    P.rect(125, y, 515, y + h - 6, fill=(20, 30, 140), outline=None)
                    col = WHITE
                else: col = (20, 20, 20)
                P.text(150, y + h / 2 - 3, it, 34, fill=col, anchor="lm")
                if hl and it.startswith(hl): parts["item"] = (60, y - 90, 560, y + h + 90)
            parts["menu"] = (40, y0 - 20, 560, 870)
    if sc.get("label"): P.text(500, 945, sc["label"], 50, fill=YEL)
    return parts



def trojan_horse(P, t, sc):
    """Wooden Trojan horse on a wheeled platform. mode: closed, open (hatch open, hidden code spills out), file (on a download card). label under it."""
    mode = sc.get("mode", "closed")
    WOOD = (215, 150, 75); WOOD2 = (75, 48, 22)
    bob = 4 * math.sin(t * 2)
    # platform + wheels
    P.rect(170, 720, 830, 770, fill=WOOD2, outline=WOOD, w=5, r=8)
    for i, x in enumerate((240, 420, 580, 760)):
        a = t * 2 + i
        P.circle(x, 805, 42, fill=DARK, outline=WOOD, w=6)
        P.line([(x - 42 * math.cos(a), 805 - 42 * math.sin(a)), (x + 42 * math.cos(a), 805 + 42 * math.sin(a))], fill=WOOD, w=4)
    # legs
    for x in (270, 340, 610, 680):
        P.rect(x, 520 + bob, x + 42, 720, fill=WOOD2, outline=WOOD, w=5, r=6)
    # body
    P.rect(230, 360 + bob, 730, 540 + bob, fill=WOOD2, outline=WOOD, w=7, r=70)
    for k in range(1, 5):
        P.line([(260, 360 + bob + k * 36), (700, 360 + bob + k * 36)], fill=(90, 60, 30), w=3)
    # neck + head
    P.poly([(620, 390 + bob), (700, 180 + bob), (780, 200 + bob), (730, 420 + bob)], fill=WOOD2, outline=WOOD, w=6)
    P.poly([(690, 150 + bob), (860, 210 + bob), (850, 270 + bob), (720, 250 + bob)], fill=WOOD2, outline=WOOD, w=6)
    P.poly([(700, 150 + bob), (715, 95 + bob), (740, 160 + bob)], fill=WOOD2, outline=WOOD, w=5)
    P.circle(760, 200 + bob, 10, fill=YEL, outline=None)
    # mane + tail
    for k in range(5):
        P.line([(690 + k * 12, 190 + bob + k * 40), (660 + k * 12, 200 + bob + k * 40)], fill=WOOD, w=6)
    P.line([(235, 400 + bob), (180, 470 + bob), (170, 560 + bob)], fill=WOOD, w=12)
    # hatch
    hx0, hy0, hx1, hy1 = 400, 420 + bob, 560, 520 + bob
    if mode == "open":
        P.rect(hx0, hy0, hx1, hy1, fill=DARK, outline=RED, w=5, r=6)
        P.poly([(hx0, hy1), (hx1, hy1), (hx1 + 20, hy1 + 90), (hx0 + 20, hy1 + 90)], fill=WOOD2, outline=WOOD, w=4)
        for i in range(4):
            yy = hy1 + 40 + ((t * 120 + i * 60) % 180)
            P.text(440 + i * 30, yy, "01"[i % 2], 34, fill=RED)
        if blink(t, 2): P.text(480, 330 + bob, "!", 70, fill=RED)
    else:
        P.rect(hx0, hy0, hx1, hy1, fill=None, outline=(120, 80, 40), w=4, r=6)
        P.circle(hx1 - 20, (hy0 + hy1) / 2, 7, fill=METAL, outline=None)
    if mode == "file":
        P.rect(300, 40, 700, 120, fill=FILL, outline=GREEN, w=5, r=14)
        P.text(500, 80, sc.get("file", "FREE_GAME.EXE"), 34, fill=GREEN)
    if sc.get("label"): P.text(500, 920, sc["label"], 52, fill=YEL)
    return {"horse": (130, 60, 900, 870), "head": (640, 70, 900, 330), "hatch": (220, 300, 780, 760), "wheels": (170, 700, 830, 870), "file": (280, 20, 720, 150)}


def _usb_logo(P, cx, cy, s, col, w):
    def q(x, y): return (cx + x * s, cy + y * s)
    P.line([q(0, 260), q(0, -200)], fill=col, w=w)
    P.poly([q(0, -290), q(-55, -190), q(55, -190)], fill=col, outline=col, w=2)
    P.circle(*q(0, 290), 50 * s, fill=col, outline=None)
    P.line([q(0, 150), q(-150, 20), q(-150, -90)], fill=col, w=w)
    P.circle(*q(-150, -125), 40 * s, fill=col, outline=None)
    P.line([q(0, 90), q(150, -30), q(150, -110)], fill=col, w=w)
    P.rect(*q(110, -190), *q(190, -110), fill=col, outline=None)


def usb_trident(P, t, sc):
    """The USB trident logo. mode: logo, neptune (classic sea-god trident next to it), ss (SuperSpeed), battery (charging port). label under it."""
    mode = sc.get("mode", "logo")
    pulse = 1 + 0.02 * math.sin(t * 3)
    if mode == "neptune":
        # classical trident on the left, USB logo on the right
        P.line([(280, 860), (280, 260)], fill=YEL, w=16)
        P.line([(170, 300), (170, 200), (170, 300), (390, 300), (390, 200)], fill=YEL, w=14)
        P.line([(170, 300), (390, 300)], fill=YEL, w=14)
        for x in (170, 280, 390):
            P.poly([(x, 120), (x - 28, 200), (x + 28, 200)], fill=YEL, outline=YEL, w=2)
        P.text(280, 930, "NEPTUNE", 42, fill=YEL)
        _usb_logo(P, 700, 500, 0.95 * pulse, CY, 16)
        P.text(700, 930, "USB", 42, fill=CY)
        return {"all": (60, 60, 940, 980), "neptune": (100, 80, 460, 980), "usb": (500, 160, 900, 980)}
    _usb_logo(P, 500, 470, 1.25 * pulse, CY, 20)
    if mode == "ss": P.text(860, 450, "SS", 110, fill=YEL)
    if mode == "battery":
        P.rect(720, 160, 900, 260, fill=None, outline=YEL, w=8, r=10)
        P.rect(900, 190, 920, 230, fill=YEL, outline=None)
        P.rect(735, 175, 735 + 150 * (0.3 + 0.7 * ((t * 0.5) % 1)), 245, fill=YEL, outline=None)
    hl = sc.get("hl")
    if hl == "shapes":
        for (x0, y0, x1, y1) in [(260, 210, 420, 370), (580, 170, 760, 340), (420, 760, 580, 920)]:
            if blink(t, 1.5): P.dashed_rect(x0, y0, x1, y1)
    if sc.get("label"): P.text(500, 960, sc["label"], 52, fill=YEL)
    return {"logo": (130, 60, 870, 960), "head": (380, 60, 620, 300), "circle": (230, 190, 450, 390), "square": (560, 150, 780, 360), "base": (380, 740, 620, 940)}


def rj45(P, t, sc):
    """Ethernet (RJ45) plug on its cable with packets flowing. label; parts plug/contacts/clip/cable."""
    P.rect(455, 560, 545, 1000, fill=FILL2, outline=CY, w=5, r=20)
    for k in range(4):
        f = (t * 0.5 + k / 4) % 1
        P.rect(478, 960 - f * 380, 522, 990 - f * 380, fill=YEL, outline=None, r=6)
    P.rect(400, 470, 600, 580, fill=FILL, outline=CY, w=6, r=14)
    P.rect(330, 180, 670, 480, fill=DARK, outline=WHITE, w=6, r=10)
    for i in range(8):
        x = 360 + i * 40
        P.rect(x, 200, x + 22, 300, fill=YEL, outline=None, r=3)
        P.line([(x + 11, 300), (x + 11, 470)], fill=[(255,140,40),(255,255,255),(60,200,90),(60,120,255),(255,255,255),(60,200,90),(255,255,255),(150,90,40)][i], w=8)
    P.poly([(440, 480), (560, 480), (530, 620), (470, 620)], fill=FILL2, outline=METAL, w=4)
    P.text(500, 120, sc.get("label", "ETHERNET"), 56, fill=CY)
    return {"plug": (290, 90, 710, 640), "contacts": (330, 170, 670, 320), "clip": (400, 460, 600, 640), "cable": (380, 560, 620, 1000)}

def honeycomb(P, t, sc):
    """Cell network. mode one (one big city tower), cells (hexagon grid, a tower per cell), handoff (a car's call passes cell to cell). label; parts map/tower/cell."""
    mode = sc.get("mode", "cells")
    def tower(x, y, s, col):
        P.line([(x - 22 * s, y + 60 * s), (x, y - 40 * s), (x + 22 * s, y + 60 * s)], fill=col, w=6 * s)
        P.line([(x - 14 * s, y + 25 * s), (x + 14 * s, y + 25 * s)], fill=col, w=4 * s)
        P.circle(x, y - 46 * s, 9 * s, fill=col, outline=None)
    if mode == "one":
        P.rect(90, 120, 910, 860, fill=FILL, outline=(40, 90, 70), w=4, r=20)
        for k in range(4):
            f = (t * 0.4 + k / 4) % 1; r = 40 + 420 * f
            P.circle(500, 470, r, outline=CY if f < 0.7 else (40, 110, 140), w=6)
        tower(500, 470, 2.4, YEL)
        for i, (x, y) in enumerate([(220, 230), (780, 260), (250, 720), (760, 700), (380, 300), (640, 640)]):
            busy = i < 2 or blink(t, 1, i * 0.3)
            P.rect(x - 18, y - 30, x + 18, y + 30, fill=DARK, outline=RED if not busy else GREEN, w=4, r=6)
        if sc.get("label"): P.text(500, 930, sc["label"], 54, fill=YEL)
        return {"map": (60, 90, 940, 900), "tower": (360, 300, 640, 640), "cell": (260, 200, 740, 740)}
    R = 105; w = R * math.sqrt(3)
    cols = [CY, YEL, GREEN]
    centers = []
    for row in range(-2, 3):
        for c in range(-2, 3):
            x = 500 + c * w + (w / 2 if row % 2 else 0); y = 470 + row * R * 1.5
            if 60 < x < 940 and 70 < y < 880: centers.append((x, y, (c + row * 2) % 3 if row % 2 == 0 else (c + row * 2 + 1) % 3))
    carx = 150 + (t * 110) % 700
    for (x, y, k) in centers:
        pts = [(x + R * math.cos(math.radians(60 * i + 30)), y + R * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        on = mode == "handoff" and abs(x - carx) < w / 2 and abs(y - 470) < R
        P.poly(pts, fill=FILL2 if on else FILL, outline=cols[k] if mode == "cells" else (YEL if on else (60, 120, 100)), w=5)
        tower(x, y, 0.8, cols[k] if mode == "cells" else METAL)
    if mode == "handoff":
        P.rect(carx - 40, 500, carx + 40, 540, fill=RED, outline=WHITE, w=4, r=10)
    if sc.get("label"): P.text(500, 945, sc["label"], 54, fill=YEL)
    return {"map": (40, 40, 960, 960), "cell": (500 - w, 470 - R * 1.4, 500 + w, 470 + R * 1.4), "tower": (400, 380, 600, 560)}

def menu_icons(P, t, sc):
    """The three-line menu icon and its food-named cousins. mode hamburger (icon), burger (icon becomes a burger), star (on a 1981 window), all (hamburger, kebab, meatballs, bento). label; parts icon."""
    mode = sc.get("mode", "hamburger")
    def ham(cx, cy, s, col):
        for k in (-1, 0, 1): P.rect(cx - 120 * s, cy + k * 80 * s - 18 * s, cx + 120 * s, cy + k * 80 * s + 18 * s, fill=col, outline=None, r=16 * s)
    if mode == "all":
        items = [(280, 270, "HAMBURGER"), (720, 270, "KEBAB"), (280, 700, "MEATBALLS"), (720, 700, "BENTO")]
        for i, (x, y, name) in enumerate(items):
            lit = int(t * 1.2) % 4 == i
            P.rect(x - 170, y - 170, x + 170, y + 130, fill=FILL, outline=YEL if lit else METAL, w=6, r=24)
            col = YEL if lit else CY
            if i == 0: ham(x, y - 30, 0.8, col)
            if i == 1:
                for k in (-1, 0, 1): P.circle(x, y - 30 + k * 70, 24, fill=col, outline=None)
            if i == 2:
                for k in (-1, 0, 1): P.circle(x + k * 80, y - 30, 24, fill=col, outline=None)
            if i == 3:
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1): P.rect(x + a * 60 - 20, y - 30 + b * 60 - 20, x + a * 60 + 20, y - 30 + b * 60 + 20, fill=col, outline=None, r=4)
            P.text(x, y + 175, name, 40, fill=col)
        return {"icon": (80, 80, 920, 920), "hamburger": (90, 80, 470, 470)}
    if mode == "star":
        P.rect(120, 160, 880, 820, fill=FILL, outline=METAL, w=6, r=6)
        P.rect(120, 160, 880, 250, fill=FILL2, outline=METAL, w=6)
        P.text(300, 205, "DOCUMENT", 40, fill=WHITE)
        ham(800, 205, 0.22, YEL if blink(t, 1.5) else CY)
        for k in range(6): P.line([(180, 310 + k * 70), (180 + (520 if k % 3 else 640), 310 + k * 70)], fill=(60, 120, 100), w=10)
        if (t % 3) > 1:
            P.rect(600, 250, 860, 520, fill=DARK, outline=YEL, w=5, r=8)
            for k, m in enumerate(["OPEN", "COPY", "MOVE", "DELETE"]): P.text(620, 290 + k * 62, m, 36, fill=CY, anchor="lm")
        if sc.get("label"): P.text(500, 920, sc["label"], 54, fill=YEL)
        return {"icon": (700, 160, 900, 540), "window": (100, 140, 900, 840)}
    if mode == "burger":
        f = min(1, max(0, (t - 0.6) / 1.2))
        bun = tuple(int(CY[i] + (c - CY[i]) * f) for i, c in enumerate((220, 150, 70)))
        meat = tuple(int(CY[i] + (c - CY[i]) * f) for i, c in enumerate((120, 60, 40)))
        P.rect(260, 260 - 50 * f, 740, 330, fill=bun, outline=None, r=int(18 + 60 * f))
        P.rect(260, 440, 740, 520, fill=meat, outline=None, r=18)
        if f > 0.5: P.rect(240, 410, 760, 440, fill=(80, 200, 80), outline=None, r=10)
        P.rect(260, 630, 740, 700 + 30 * f, fill=bun, outline=None, r=int(18 + 20 * f))
        if sc.get("label"): P.text(500, 880, sc["label"], 56, fill=YEL)
        return {"icon": (200, 160, 800, 780)}
    pulse = 1 + 0.04 * math.sin(t * 4)
    P.rect(220, 220, 780, 720, fill=FILL, outline=METAL, w=6, r=40)
    ham(500, 470, 1.4 * pulse, CY)
    if sc.get("label"): P.text(500, 880, sc["label"], 56, fill=YEL)
    return {"icon": (180, 180, 820, 760)}

def bits_row(P, t, sc):
    """Bits and bytes. mode bits (row of n flipping 0/1 boxes), word (BITE with the I swapped for a Y; swap true/false/"anim"), nibble (8 bits, left half lit). n, label; parts row/bit/half/word."""
    mode = sc.get("mode", "bits")
    if mode == "word":
        x0 = 230
        for i, ch in enumerate("BITE"):
            x = x0 + i * 180
            if ch == "I":
                sw = sc.get("swap", "anim"); swap = (t % 3) > 1.0 if sw == "anim" else bool(sw)
                P.text(x, 500, "I", 220, fill=(90, 110, 100) if swap else WHITE)
                if swap:
                    P.line([(x - 70, 600), (x + 70, 400)], fill=RED, w=14)
                    P.text(x, 250, "Y", 220, fill=YEL)
            else:
                P.text(x, 500, ch, 220, fill=WHITE)
        if sc.get("label"): P.text(500, 820, sc["label"], 56, fill=CY)
        return {"word": (100, 130, 900, 650), "bit": (300, 130, 520, 650), "row": (80, 100, 920, 900)}
    n = int(sc.get("n", 8)); bw = min(100, 820 / n); gap = bw * 0.15
    total = n * bw + (n - 1) * gap; x0 = 500 - total / 2; y0 = 420; y1 = y0 + bw * 1.5
    for i in range(n):
        x = x0 + i * (bw + gap)
        v = int((math.sin(i * 2.3 + int(t * 2) * 1.7) + 1) * 10) % 2
        lit = mode == "nibble" and i < n // 2
        P.rect(x, y0, x + bw, y1, fill=FILL2 if lit else FILL, outline=YEL if lit else GREEN, w=5, r=10)
        P.text(x + bw / 2, (y0 + y1) / 2, str(v), bw * 0.8, fill=YEL if lit else WHITE)
    if mode == "nibble":
        P.line([(x0, y1 + 40), (x0 + total / 2 - gap / 2, y1 + 40)], fill=YEL, w=8)
        P.text(x0 + total / 4, y1 + 100, "4 BITS", 48, fill=YEL)
    if sc.get("label"): P.text(x0 + total / 4 if mode == "nibble" else 500, 250, sc["label"], 64, fill=CY)
    return {"row": (x0 - 60, 170, x0 + total + 60, y1 + 160), "bit": (x0 - 40, y0 - 80, x0 + bw + 40, y1 + 80),
            "half": (x0 - 40, y0 - 120, x0 + total / 2 + 40, y1 + 160), "word": (x0 - 60, 170, x0 + total + 60, y1 + 160)}

def carbon_copy(P, t, sc):
    """Carbon copies. mode stack (top sheet, carbon sheet, copy; a pen writes on both), letter (typed letter with a cc: line), email (compose window To/Cc/Bcc, hl lights a field). label; parts top/carbon/copy/pen (stack), letter/cc (letter), to/cc/bcc/window (email)."""
    mode = sc.get("mode", "stack")
    if mode == "email":
        P.rect(80, 120, 920, 880, fill=FILL, outline=METAL, w=6, r=16)
        P.rect(80, 120, 920, 200, fill=FILL2, outline=METAL, w=6, r=16)
        P.text(130, 160, "NEW MESSAGE", 36, fill=WHITE, anchor="lm")
        hl = sc.get("hl", "")
        rows = {}
        for i, (k, v) in enumerate([("To", "boss@work.com"), ("Cc", "team@work.com"), ("Bcc", "hr@work.com")]):
            y = 250 + i * 100
            on = hl.lower() == k.lower() and blink(t, 1.2)
            P.rect(110, y - 40, 890, y + 40, fill=FILL2 if on else DARK, outline=YEL if hl.lower() == k.lower() else (60, 90, 80), w=4, r=8)
            P.text(140, y, k + ":", 38, fill=YEL if hl.lower() == k.lower() else CY, anchor="lm")
            P.text(300, y, v, 34, fill=WHITE, anchor="lm")
            rows[k.lower()] = (100, y - 70, 900, y + 70)
        for j in range(4): P.rect(130, 580 + j * 60, 870 - (j * 90) % 300, 600 + j * 60, fill=(40, 70, 60), outline=None, r=6)
        if sc.get("label"): P.text(500, 945, sc["label"], 54, fill=YEL)
        rows["window"] = (60, 100, 940, 900)
        return rows
    if mode == "letter":
        P.rect(220, 90, 780, 910, fill=(235, 232, 220), outline=METAL, w=4, r=6)
        P.text(270, 160, "Dear Sir,", 30, fill=(30, 30, 30), anchor="lm")
        for j in range(8): P.rect(270, 220 + j * 50, 730 - (j * 70) % 200, 236 + j * 50, fill=(120, 120, 120), outline=None, r=4)
        P.text(270, 680, "Yours truly,", 30, fill=(30, 30, 30), anchor="lm")
        P.text(270, 740, "J. Smith", 30, fill=(30, 30, 30), anchor="lm")
        P.text(270, 840, "cc: A. Jones", 34, fill=(200, 40, 40) if blink(t, 1) else (30, 30, 30), anchor="lm")
        if sc.get("label"): P.text(500, 50, sc["label"], 50, fill=YEL)
        return {"letter": (180, 60, 820, 940), "cc": (230, 780, 650, 900)}
    # stack: three sheets fanned out, pen writing; strokes appear on top (blue) and copy (black)
    sheets = [("copy", 640, (235, 232, 220)), ("carbon", 420, (25, 25, 30)), ("top", 200, (245, 245, 240))]
    parts = {}
    prog = (t * 0.35) % 1
    for name, y, col in sheets:
        x0, x1 = 250, 830
        P.poly([(x0, y), (x1, y), (x1 - 80, y + 190), (x0 - 80, y + 190)], fill=col, outline=METAL if name != "carbon" else CY, w=4)
        if name != "carbon":
            ink = (40, 70, 200) if name == "top" else (20, 20, 20)
            for j in range(3):
                f = max(0, min(1, prog * 3 - j))
                if f > 0:
                    ys = y + 50 + j * 45; xs = x0 + 10 - (ys - y) * 0.42
                    pts = [(xs + k * 12, ys + 10 * math.sin(k * 1.3)) for k in range(int(40 * f) + 1)]
                    if len(pts) > 1: P.line(pts, fill=ink, w=4)
        parts[name] = (x0 - 120, y - 40, x1 + 40, y + 230)
    j = min(2, int(prog * 3)); f = prog * 3 - j
    ys = 200 + 50 + j * 45; xs = 260 - (ys - 200) * 0.42 + 40 * f * 12
    P.line([(xs, ys), (xs + 70, ys - 200)], fill=YEL, w=14); P.circle(xs, ys, 8, fill=YEL, outline=None)
    parts["pen"] = (xs - 100, ys - 260, xs + 180, ys + 60)
    if sc.get("label"): P.text(500, 910, sc["label"], 54, fill=YEL)
    return parts

def _baby(u, v):
    """Brightness 0..1 of a simple head-and-shoulders portrait at unit coords u,v (0..1)."""
    b = 0.12
    hx, hy = (u - 0.5) / 0.26, (v - 0.40) / 0.30
    if hx * hx + hy * hy < 1:
        b = 0.85 - 0.25 * max(0, hx)
        for ex in (0.41, 0.59):
            if ((u - ex) / 0.05) ** 2 + ((v - 0.37) / 0.03) ** 2 < 1: b = 0.15
        if ((u - 0.5) / 0.08) ** 2 + ((v - 0.53) / 0.025) ** 2 < 1: b = 0.35
    if v > 0.72 and abs(u - 0.5) < 0.22 + (v - 0.72) * 1.4: b = max(b, 0.55)
    if ((u - 0.5) / 0.30) ** 2 + ((v - 0.17) / 0.10) ** 2 < 1 and v < 0.2: b = 0.3
    return b

def pixel_grid(P, t, sc):
    """Pixels. mode photo (portrait sampled on an n x n grid; grow: resolution builds up), zoom (a few huge square pixels, one lit), word (PIX + EL = PIXEL), shapes (square vs split pixels). label; parts grid/cell/face (photo, zoom), word/pix/el (word), square/split (shapes)."""
    mode = sc.get("mode", "photo")
    lab = sc.get("label")
    if mode == "word":
        P.text(280, 300, "PIX", 150, fill=CY); P.text(500, 300, "+", 120, fill=METAL); P.text(700, 300, "EL", 150, fill=YEL)
        P.text(280, 420, "PICTURES", 40, fill=METAL); P.text(700, 420, "ELEMENT", 40, fill=METAL)
        on = (t % 2.4) > 0.6
        P.text(500, 620, "PIXEL", 190 if on else 170, fill=WHITE if on else (120, 140, 130))
        if lab: P.text(500, 850, lab, 54, fill=YEL)
        return {"word": (80, 180, 920, 760), "pix": (120, 180, 440, 470), "el": (560, 180, 840, 470)}
    if mode == "shapes":
        for k, (x0, split) in enumerate([(130, False), (560, True)]):
            c = 310
            P.rect(x0, 280, x0 + c, 280 + c, fill=(130, 140, 135), outline=GREEN, w=6)
            if split:
                P.poly([(x0, 280), (x0 + c, 280), (x0, 280 + c)], fill=(235, 240, 236), outline=YEL, w=6)
            P.text(x0 + c / 2, 680, "SQUARE" if not split else "SPLIT", 52, fill=CY if not split else YEL)
        if lab: P.text(500, 160, lab, 54, fill=YEL)
        return {"square": (90, 200, 480, 760), "split": (520, 200, 910, 760)}
    if mode == "zoom":
        n = 4; c = 180; x0 = 500 - n * c / 2; y0 = 500 - n * c / 2
        lit = int(t * 1.5) % (n * n)
        for r in range(n):
            for q in range(n):
                g = int(255 * _baby(0.3 + q * 0.12, 0.3 + r * 0.12)); col = (g, g, g)
                P.rect(x0 + q * c, y0 + r * c, x0 + (q + 1) * c, y0 + (r + 1) * c, fill=col, outline=YEL if r * n + q == lit else DARK, w=10 if r * n + q == lit else 4)
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"grid": (x0 - 40, y0 - 40, x0 + n * c + 40, y0 + n * c + 120), "cell": (x0 - 30, y0 - 30, x0 + c + 30, y0 + c + 30), "face": (x0 - 40, y0 - 40, x0 + n * c + 40, y0 + n * c + 40)}
    n = int(sc.get("n", 24))
    if sc.get("grow"): n = max(4, min(n, 4 + int(t * 10)))
    S = 720; c = S / n; x0 = 500 - S / 2; y0 = 470 - S / 2
    P.rect(x0 - 16, y0 - 16, x0 + S + 16, y0 + S + 16, fill=DARK, outline=METAL, w=6, r=8)
    for r in range(n):
        for q in range(n):
            g = int(235 * _baby((q + 0.5) / n, (r + 0.5) / n)) + 10
            P.rect(x0 + q * c, y0 + r * c, x0 + (q + 1) * c, y0 + (r + 1) * c, fill=(g, g, g), outline=None)
    if n <= 40:
        for k in range(n + 1):
            P.line([(x0 + k * c, y0), (x0 + k * c, y0 + S)], fill=(30, 70, 50), w=1)
            P.line([(x0, y0 + k * c), (x0 + S, y0 + k * c)], fill=(30, 70, 50), w=1)
    if lab: P.text(500, 910, lab, 54, fill=YEL)
    return {"grid": (x0 - 30, y0 - 30, x0 + S + 30, y0 + S + 30), "face": (x0 + S * 0.2, y0 + S * 0.05, x0 + S * 0.8, y0 + S * 0.75),
            "cell": (x0 + S * 0.35, y0 + S * 0.3, x0 + S * 0.55, y0 + S * 0.45)}

def reply_subject(P, t, sc):
    """Email subject prefixes. mode reply (inbox row 'Re: <subject>', RE blinks), chain (stacked Re: Re: Re: lines), latin (IN RE -> RE), langs (AW: SV: VS: RE: chips). subject, label; parts subject/re (reply), chain, word (latin), langs."""
    mode = sc.get("mode", "reply"); lab = sc.get("label"); subj = sc.get("subject", "Lunch on Friday?")
    if mode == "latin":
        on = (t % 2.4) > 0.8
        P.text(500, 330, "IN RE", 190, fill=(120, 140, 130) if on else WHITE)
        if on:
            P.line([(200, 330), (450, 330)], fill=RED, w=14)
            P.text(500, 620, "RE:", 220, fill=YEL)
        P.text(500, 470, "IN THE MATTER OF", 50, fill=CY)
        if lab: P.text(500, 860, lab, 54, fill=YEL)
        return {"word": (100, 180, 900, 760)}
    if mode == "langs":
        items = [("RE:", "ENGLISH", CY), ("AW:", "GERMAN", YEL), ("SV:", "SWEDISH", GREEN), ("VS:", "FINNISH", RED)]
        for i, (a, b, col) in enumerate(items):
            x = 290 + (i % 2) * 420; y = 290 + (i // 2) * 330
            P.rect(x - 170, y - 120, x + 170, y + 120, fill=FILL2, outline=col, w=6, r=24)
            P.text(x, y - 20, a, 110, fill=col); P.text(x, y + 80, b, 34, fill=METAL)
        if lab: P.text(500, 890, lab, 54, fill=YEL)
        return {"langs": (100, 150, 900, 790)}
    P.rect(70, 150, 930, 850, fill=FILL, outline=METAL, w=6, r=16)
    P.rect(70, 150, 930, 240, fill=FILL2, outline=METAL, w=6, r=16)
    P.text(120, 195, "INBOX", 40, fill=WHITE, anchor="lm")
    if mode == "chain":
        k = min(6, 1 + int(t * 1.6))
        for i in range(k):
            y = 300 + i * 85
            P.rect(100, y - 35, 900, y + 35, fill=FILL2, outline=(60, 90, 80), w=3, r=8)
            pre = "Re: " * (i + 1)
            s = (pre + subj)
            if len(s) > 36: s = s[:34] + ".."
            P.text(130, y, s, 32, fill=YEL if i == k - 1 else WHITE, anchor="lm")
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"chain": (80, 240, 920, 840)}
    rows = [("Re: " + subj, True), ("Your order has shipped", False), ("Team meeting notes", False), ("Weekend plans", False)]
    for i, (s, me) in enumerate(rows):
        y = 310 + i * 120
        P.rect(100, y - 45, 900, y + 45, fill=FILL2 if me else DARK, outline=YEL if me else (60, 90, 80), w=4, r=8)
        if me:
            P.rect(125, y - 30, 225, y + 30, fill=YEL if blink(t, 1.2) else FILL, outline=YEL, w=3, r=6)
            P.text(175, y, "Re:", 34, fill=DARK if blink(t, 1.2) else YEL)
            P.text(250, y, subj, 34, fill=WHITE, anchor="lm")
        else:
            P.text(130, y, s, 32, fill=(150, 170, 160), anchor="lm")
    if lab: P.text(500, 900, lab, 54, fill=YEL)
    return {"subject": (90, 240, 910, 380), "re": (100, 250, 420, 370), "inbox": (60, 140, 940, 860)}

def keypads(P, t, sc):
    """Number pads. mode both (phone 1-2-3 top vs calculator 7-8-9 top), phone, calc, test (layouts Bell Labs tried: circle, two rows, grid). hl: digit that blinks. label. parts phone/calc/top (both), pad (phone/calc), circle/rows/grid (test)."""
    mode = sc.get("mode", "both"); lab = sc.get("label"); hl = str(sc.get("hl", ""))
    PH = ["123", "456", "789", "*0#"]; CA = ["789", "456", "123", "0.="]
    LET = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}
    def pad(x0, y0, rows, col, title, k=1.0, letters=False):
        w = 105 * k; g = 18 * k
        W = 3 * w + 4 * g; H = 4 * w + 5 * g
        P.rect(x0, y0, x0 + W, y0 + H, fill=FILL, outline=col, w=6, r=24 * k)
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                bx = x0 + g + c * (w + g); by = y0 + g + r * (w + g)
                on = ch == hl and blink(t, 1.0)
                top = r == 0 and mode == "both"
                P.rect(bx, by, bx + w, by + w, fill=YEL if on else FILL2, outline=YEL if (top or on) else col, w=4, r=14 * k)
                P.text(bx + w / 2, by + w / 2 - (12 * k if letters and ch in LET else 0), ch, 56 * k, fill=DARK if on else WHITE)
                if letters and ch in LET:
                    P.text(bx + w / 2, by + w * 0.78, LET[ch], 20 * k, fill=DARK if on else CY)
        if title: P.text(x0 + W / 2, y0 - 50, title, 44, fill=col)
        return (x0 - 20, y0 - 90, x0 + W + 20, y0 + H + 20)
    if mode == "test":
        P.text(500, 120, "BELL LABS TESTS", 50, fill=CY)
        P.circle(250, 360, 150, fill=FILL, outline=GREEN, w=5)
        for i in range(10):
            a = -math.pi / 2 + i * 2 * math.pi / 10
            x, y = 250 + 110 * math.cos(a), 360 + 110 * math.sin(a)
            P.circle(x, y, 28, fill=FILL2, outline=GREEN, w=3); P.text(x, y, str((i + 1) % 10), 30, fill=WHITE)
        P.rect(470, 280, 930, 440, fill=FILL, outline=GREEN, w=5, r=16)
        for i in range(10):
            x = 515 + (i % 5) * 92; y = 320 + (i // 5) * 80
            P.rect(x - 34, y - 30, x + 34, y + 30, fill=FILL2, outline=GREEN, w=3, r=8); P.text(x, y, str((i + 1) % 10), 32, fill=WHITE)
        win = (t % 3) > 1.5
        b = pad(345, 560, PH, YEL if win else GREEN, None, k=0.7)
        if win: P.text(500, 960, "WINNER", 48, fill=YEL)
        if lab: P.text(500, 960 if not win else 1010, lab, 44, fill=YEL)
        return {"circle": (90, 200, 410, 520), "rows": (450, 260, 950, 460), "grid": (320, 520, 680, 940), "all": (60, 80, 960, 960)}
    if mode in ("phone", "calc"):
        rows, col, ttl = (PH, CY, "PHONE") if mode == "phone" else (CA, GREEN, "CALCULATOR")
        b = pad(290, 190, rows, col, ttl, k=1.3, letters=(mode == "phone"))
        if lab: P.text(500, 920, lab, 54, fill=YEL)
        return {"pad": b, "top": (b[0], 190, b[2], 460)}
    a = pad(55, 300, PH, CY, "PHONE", letters=True)
    c = pad(555, 300, CA, GREEN, "CALC")
    if blink(t, 1.6):
        P.text(500, 840, "UPSIDE DOWN?", 60, fill=RED)
    if lab: P.text(500, 930, lab, 50, fill=YEL)
    return {"phone": a, "calc": c, "top": (40, 200, 960, 460), "both": (40, 190, 960, 960)}

def lock_screen(P, t, sc):
    """Phone lock screen with a big clock. mode clock (phone showing time), keynote (stage with a minute counter: min, and a phone reveal). time, sub, label. parts clock/phone (clock), stage/timer/reveal (keynote)."""
    mode = sc.get("mode", "clock"); lab = sc.get("label")
    if mode == "keynote":
        P.rect(60, 120, 940, 640, fill=FILL, outline=METAL, w=6, r=12)
        mins = sc.get("min", 41); m = min(mins, int(t * mins / 2.0))
        P.text(500, 240, f"+{m} MIN", 90, fill=YEL)
        P.text(500, 340, "INTO THE KEYNOTE", 40, fill=CY)
        if m >= mins:
            P.rect(430, 390, 570, 620, fill=DARK, outline=WHITE, w=5, r=20)
            P.text(500, 470, sc.get("time", "9:41"), 38, fill=WHITE)
        P.rect(120, 700, 880, 760, fill=FILL2, outline=METAL, w=4, r=8)
        P.circle(500, 640, 34, fill=FILL2, outline=GREEN, w=4); P.rect(470, 674, 530, 700, fill=FILL2, outline=GREEN, w=4)
        if lab: P.text(500, 860, lab, 54, fill=YEL)
        return {"stage": (40, 100, 960, 780), "timer": (180, 170, 820, 380), "reveal": (290, 290, 710, 720)}
    P.rect(290, 60, 710, 940, fill=FILL, outline=METAL, w=8, r=50)
    P.rect(315, 90, 685, 910, fill=DARK, outline=(60, 110, 90), w=3, r=36)
    P.rect(440, 110, 560, 140, fill=(30, 40, 40), outline=None, r=14)
    P.text(500, 230, sc.get("sub", "MONDAY"), 30, fill=CY)
    tm = sc.get("time", "9:41")
    P.text(500, 330, tm, 130 if len(tm) <= 4 else 110, fill=YEL if blink(t, 1.4) else WHITE)
    P.rect(345, 560, 655, 640, fill=FILL2, outline=(60, 110, 90), w=3, r=16)
    P.text(500, 600, "1 NEW MESSAGE", 26, fill=WHITE)
    P.rect(440, 870, 560, 880, fill=WHITE, outline=None, r=4)
    if lab: P.text(500, 760, lab, 48, fill=YEL)
    return {"clock": (320, 160, 680, 420), "phone": (280, 50, 720, 950)}

def hash_sign(P, t, sc):
    """The # sign. mode lb (lb with a bar across, morphing to #), points (# with its 8 line ends lit one by one, OCTO), names (POUND/HASH/NUMBER/OCTOTHORPE chips), word (OCTO + THORPE). label. parts sign/bar (lb), sign/ends (points), names, octo/thorpe/word (word)."""
    mode = sc.get("mode", "points"); lab = sc.get("label")
    def hsh(cx, cy, s, col, w=30):
        P.line([(cx - 0.18 * s, cy - 0.5 * s), (cx - 0.32 * s, cy + 0.5 * s)], fill=col, w=w)
        P.line([(cx + 0.24 * s, cy - 0.5 * s), (cx + 0.10 * s, cy + 0.5 * s)], fill=col, w=w)
        P.line([(cx - 0.5 * s, cy - 0.18 * s), (cx + 0.46 * s, cy - 0.18 * s)], fill=col, w=w)
        P.line([(cx - 0.54 * s, cy + 0.18 * s), (cx + 0.42 * s, cy + 0.18 * s)], fill=col, w=w)
    if mode == "lb":
        ph = (t % 4.0) / 4.0
        P.text(500, 150, "LIBRA PONDO", 60, fill=CY)
        P.text(290, 470, "lb", 280, fill=WHITE)
        bar = ph > 0.25
        if bar: P.line([(140, 410), (440, 410)], fill=YEL, w=16)
        P.text(560, 460, "\u2192", 110, fill=METAL)
        hsh(790, 460, 280, YEL if ph > 0.5 else (90, 110, 100))
        P.text(500, 690, "POUND WEIGHT", 54, fill=GREEN)
        if lab: P.text(500, 860, lab, 54, fill=YEL)
        return {"sign": (100, 120, 950, 760), "bar": (120, 220, 620, 620)}
    if mode == "names":
        items = [("POUND", "USA", CY), ("HASH", "UK", GREEN), ("NUMBER", "#1", YEL), ("OCTOTHORPE", "BELL LABS", RED)]
        for i, (a, b, col) in enumerate(items):
            y = 220 + i * 160
            on = int(t * 1.2) % 4 == i
            P.rect(130, y - 65, 870, y + 65, fill=FILL2 if on else FILL, outline=col, w=7 if on else 4, r=20)
            P.text(500, y - 10, a, 62 if len(a) < 8 else 54, fill=col)
            P.text(500, y + 42, b, 26, fill=METAL)
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"names": (100, 130, 900, 800)}
    if mode == "word":
        P.text(500, 160, "OCTO + THORPE", 70, fill=WHITE)
        P.rect(90, 260, 470, 720, fill=FILL, outline=CY, w=6, r=24)
        hsh(280, 430, 220, CY, 22)
        P.text(280, 640, "8 POINTS", 44, fill=CY)
        P.rect(530, 260, 910, 720, fill=FILL, outline=YEL, w=6, r=24)
        P.circle(720, 400, 70, fill=FILL2, outline=YEL, w=6)
        P.line([(625, 560), (720, 470), (815, 560)], fill=YEL, w=10)
        P.line([(720, 470), (720, 520)], fill=YEL, w=10)
        P.text(720, 640, "JIM THORPE?", 42, fill=YEL)
        if lab: P.text(500, 860, lab, 54, fill=YEL)
        return {"octo": (70, 240, 490, 740), "thorpe": (510, 240, 930, 740), "word": (60, 100, 940, 760)}
    s = 520; cx, cy = 500, 470
    hsh(cx, cy, s, GREEN, 40)
    ends = [(cx - 0.18 * s, cy - 0.5 * s), (cx + 0.24 * s, cy - 0.5 * s), (cx + 0.46 * s, cy - 0.18 * s), (cx + 0.42 * s, cy + 0.18 * s),
            (cx + 0.10 * s, cy + 0.5 * s), (cx - 0.32 * s, cy + 0.5 * s), (cx - 0.54 * s, cy + 0.18 * s), (cx - 0.5 * s, cy - 0.18 * s)]
    k = min(8, int(t * 3) + 1)
    for i, (x, y) in enumerate(ends[:k]):
        P.circle(x, y, 38, fill=YEL, outline=None); P.text(x, y, str(i + 1), 40, fill=DARK)
    P.text(500, 870, lab or "8 POINTS = OCTO", 54, fill=YEL)
    return {"sign": (140, 120, 860, 910), "ends": (140, 120, 860, 910)}

def robot(P, t, sc):
    """A robot from the 1920 play. mode worker (one humanoid worker, label), factory (row of identical workers on a line), revolt (workers with red eyes, arms up), word (ROBOTA -> ROBOT). label. parts robot/head (worker), line (factory), crowd (revolt), word."""
    mode = sc.get("mode", "worker"); lab = sc.get("label")
    def bot(cx, cy, s, col, eye=CY, up=False, ph=0.0):
        P.rect(cx - 0.32 * s, cy - 0.95 * s, cx + 0.32 * s, cy - 0.45 * s, fill=FILL2, outline=col, w=max(3, s * 0.03), r=s * 0.08)
        on = blink(t, 0.6, ph) or eye == RED
        for dx in (-0.13, 0.13):
            P.circle(cx + dx * s, cy - 0.72 * s, 0.06 * s, fill=eye if on else FILL, outline=eye, w=2)
        P.line([(cx - 0.12 * s, cy - 0.56 * s), (cx + 0.12 * s, cy - 0.56 * s)], fill=col, w=max(2, s * 0.02))
        P.rect(cx - 0.4 * s, cy - 0.4 * s, cx + 0.4 * s, cy + 0.35 * s, fill=FILL, outline=col, w=max(3, s * 0.03), r=s * 0.06)
        P.rect(cx - 0.18 * s, cy - 0.25 * s, cx + 0.18 * s, cy + 0.05 * s, fill=FILL2, outline=col, w=2, r=s * 0.03)
        sw = math.sin(t * 3 + ph) * 0.08 * s
        if up:
            P.line([(cx - 0.4 * s, cy - 0.3 * s), (cx - 0.62 * s, cy - 0.85 * s + sw)], fill=col, w=max(4, s * 0.07))
            P.line([(cx + 0.4 * s, cy - 0.3 * s), (cx + 0.62 * s, cy - 0.85 * s - sw)], fill=col, w=max(4, s * 0.07))
        else:
            P.line([(cx - 0.4 * s, cy - 0.3 * s), (cx - 0.55 * s, cy + 0.25 * s + sw)], fill=col, w=max(4, s * 0.07))
            P.line([(cx + 0.4 * s, cy - 0.3 * s), (cx + 0.55 * s, cy + 0.25 * s - sw)], fill=col, w=max(4, s * 0.07))
        P.line([(cx - 0.2 * s, cy + 0.35 * s), (cx - 0.22 * s, cy + 0.9 * s)], fill=col, w=max(4, s * 0.08))
        P.line([(cx + 0.2 * s, cy + 0.35 * s), (cx + 0.22 * s, cy + 0.9 * s)], fill=col, w=max(4, s * 0.08))
    if mode == "word":
        on = (t % 2.6) > 1.0
        P.text(500, 330, "ROBOTA", 190, fill=WHITE if not on else (120, 140, 130))
        if on:
            P.line([(730, 330), (850, 330)], fill=RED, w=14)
            P.text(500, 640, "ROBOT", 200, fill=YEL)
        P.text(500, 470, "FORCED LABOR", 56, fill=CY)
        if lab: P.text(500, 870, lab, 54, fill=YEL)
        return {"word": (80, 180, 920, 760)}
    if mode == "factory":
        P.rect(40, 720, 960, 770, fill=FILL2, outline=METAL, w=5, r=10)
        off = (t * 60) % 230
        for i in range(-1, 5):
            x = 80 + i * 230 + off
            if -60 < x < 1060: bot(x, 520, 185, GREEN, ph=i * 0.4)
        for i in range(9): P.circle(90 + i * 103, 745, 14, fill=DARK, outline=METAL, w=3)
        P.text(500, 150, lab or "ROSSUM'S UNIVERSAL ROBOTS", 44, fill=YEL)
        return {"line": (30, 120, 970, 800)}
    if mode == "revolt":
        for i, x in enumerate([200, 500, 800]):
            bot(x, 560 - (60 if i == 1 else 0), 300 if i == 1 else 240, RED, eye=RED, up=True, ph=i)
        P.text(500, 150, lab or "THE ROBOTS REBEL", 54, fill=RED)
        return {"crowd": (40, 100, 960, 900)}
    bot(500, 590, 420, GREEN)
    P.text(500, 110, lab or "R.U.R. 1920", 56, fill=YEL)
    return {"robot": (180, 60, 820, 1000), "head": (330, 160, 670, 450)}

def _flame(P, cx, by, h, t, ph=0.0):
    for k, (col, f) in enumerate([(RED, 1.0), ((255, 150, 60), 0.7), (YEL, 0.42)]):
        hh = h * f * (1 + 0.12 * math.sin(t * 9 + ph + k)); ww = h * 0.38 * f
        P.poly([(cx - ww, by), (cx - ww * 0.6, by - hh * 0.5), (cx + math.sin(t * 6 + ph) * ww * 0.3, by - hh),
                (cx + ww * 0.6, by - hh * 0.5), (cx + ww, by)], fill=col, outline=None)

def _bricks(P, x0, y0, x1, y1, col=(200, 90, 60)):
    P.rect(x0, y0, x1, y1, fill=(60, 26, 18), outline=col, w=5)
    rows = max(2, int((y1 - y0) / 36)); bh = (y1 - y0) / rows
    for r in range(1, rows): P.line([(x0, y0 + r * bh), (x1, y0 + r * bh)], fill=col, w=2)
    bw = (x1 - x0) / 2
    for r in range(rows):
        xm = x0 + bw * (0.5 if r % 2 else 1.0)
        if x0 < xm < x1: P.line([(xm, y0 + r * bh), (xm, y0 + (r + 1) * bh)], fill=col, w=2)

def firewall(P, t, sc):
    """Where the word firewall came from. mode houses (row of houses, brick wall stops fire), car (engine bay | firewall | cabin), net (your network | wall | internet, bad packets bounce), word (FIRE + WALL). label. parts houses/wall/fire (houses), engine/wall/cabin (car), inside/wall/outside (net), word."""
    mode = sc.get("mode", "houses"); lab = sc.get("label")
    if mode == "word":
        P.text(500, 380, "FIRE", 200, fill=(255, 150, 60)); P.text(500, 600, "WALL", 200, fill=(220, 120, 90))
        if lab: P.text(500, 820, lab, 56, fill=YEL)
        return {"word": (100, 220, 900, 760)}
    if mode == "car":
        P.poly([(60, 700), (90, 560), (260, 520), (380, 400), (720, 400), (860, 540), (950, 570), (950, 700)], fill=FILL, outline=GREEN, w=6)
        for x in (220, 790): P.circle(x, 710, 75, fill=DARK, outline=METAL, w=8)
        P.rect(110, 560, 330, 680, fill=FILL2, outline=METAL, w=4, r=10)
        P.text(220, 620, "ENGINE", 34, fill=METAL)
        _flame(P, 220, 600, 110, t)
        _bricks(P, 350, 420, 395, 690)
        P.circle(560, 520, 42, fill=FILL2, outline=CY, w=4); P.rect(520, 570, 600, 680, fill=FILL2, outline=CY, w=4, r=14)
        P.text(500, 250, lab or "THE CAR FIREWALL", 54, fill=YEL)
        P.text(372, 860, "FIREWALL", 44, fill=(220, 120, 90))
        return {"engine": (60, 450, 420, 800), "wall": (250, 300, 500, 760), "cabin": (420, 380, 950, 800)}
    if mode == "net":
        P.rect(50, 300, 400, 760, fill=FILL, outline=GREEN, w=5, r=20); P.text(225, 340, "YOUR NETWORK", 34, fill=GREEN)
        for i, (x, y) in enumerate([(150, 480), (300, 480), (150, 640), (300, 640)]):
            P.rect(x - 55, y - 40, x + 55, y + 35, fill=FILL2, outline=CY, w=4, r=6); P.line([(x - 25, y + 50), (x + 25, y + 50)], fill=CY, w=4)
        _bricks(P, 440, 260, 540, 800)
        P.circle(780, 530, 160, fill=(14, 50, 95), outline=CY, w=5); P.text(780, 530, "INTERNET", 40, fill=CY)
        for k in range(4):
            f = (t * 0.5 + k / 4) % 1; y = 360 + k * 110; bad = k % 2 == 0
            x = 700 - f * 300 if f < 0.5 else 400 + (f - 0.5) * 300
            if not bad: x = 700 - f * 620
            if bad and f >= 0.5: x = 550 + (f - 0.5) * 300
            col = RED if bad else GREEN
            if bad or x > 545 or x < 435:
                P.rect(x - 22, y - 16, x + 22, y + 16, fill=col, outline=None, r=4)
        P.text(500, 160, lab or "BLOCKS BAD TRAFFIC", 52, fill=YEL)
        return {"inside": (40, 110, 560, 800), "wall": (300, 110, 700, 840), "outside": (420, 110, 960, 760)}
    # houses
    P.line([(20, 780), (980, 780)], fill=METAL, w=5)
    xs = [70, 260, 560, 750]
    for i, x in enumerate(xs):
        P.rect(x, 520, x + 180, 780, fill=FILL, outline=GREEN, w=5)
        P.poly([(x - 10, 520), (x + 90, 420), (x + 190, 520)], fill=FILL2, outline=GREEN, w=5)
        P.rect(x + 30, 580, x + 80, 640, fill=(255, 150, 60) if i < 2 else FILL2, outline=GREEN, w=3)
        P.rect(x + 100, 680, x + 150, 780, fill=FILL2, outline=GREEN, w=3)
    for i, x in enumerate(xs[:2]): _flame(P, x + 90, 520, 190, t, ph=i)
    _bricks(P, 455, 360, 545, 780)
    P.text(500, 220, lab or "STOPS THE FIRE", 56, fill=YEL)
    return {"houses": (40, 160, 960, 820), "wall": (250, 160, 750, 820), "fire": (40, 160, 560, 800)}

def _cloud(P, cx, cy, s, fill=(14, 40, 70), col=CY, w=5):
    for dx, dy, r in [(-0.5, 0.1, 0.32), (-0.18, -0.2, 0.4), (0.25, -0.12, 0.36), (0.55, 0.12, 0.28), (0.05, 0.18, 0.38)]:
        P.circle(cx + dx * s, cy + dy * s, r * s, fill=fill, outline=col, w=w)
    for dx, dy, r in [(-0.5, 0.1, 0.32), (-0.18, -0.2, 0.4), (0.25, -0.12, 0.36), (0.55, 0.12, 0.28), (0.05, 0.18, 0.38)]:
        P.circle(cx + dx * s, cy + dy * s, r * s - w, fill=fill, outline=None)

def cloud_net(P, t, sc):
    """Why it's called the cloud. mode diagram (boxes wired into a cloud), phone (old phones linked through a cloud), open (cloud fades to show server racks), word (CLOUD COMPUTING 1996). label. parts cloud/boxes (diagram, phone), cloud/racks (open), word."""
    mode = sc.get("mode", "diagram"); lab = sc.get("label")
    if mode == "word":
        _cloud(P, 500, 430, 330)
        P.text(500, 400, "CLOUD", 130, fill=WHITE); P.text(500, 530, "COMPUTING", 76, fill=CY)
        P.text(500, 800, lab or "1996", 70, fill=YEL)
        return {"word": (80, 200, 920, 880)}
    if mode == "open":
        P.text(500, 120, lab or "SOMEONE ELSE'S COMPUTER", 46, fill=YEL)
        for i, x in enumerate([180, 400, 620, 840]):
            P.rect(x - 90, 260, x + 90, 860, fill=FILL, outline=METAL, w=5, r=8)
            for j in range(9):
                y = 290 + j * 62; P.rect(x - 75, y, x + 75, y + 46, fill=FILL2, outline=GREEN, w=2, r=4)
                P.circle(x + 55, y + 23, 7, fill=GREEN if blink(t, 3, i * 0.3 + j * 0.17) else DARK, outline=None)
        f = max(0.0, 1 - t / 1.6)
        if f > 0: _cloud(P, 500, 520, 330 * (0.6 + f * 0.4), w=5)
        return {"racks": (60, 220, 940, 900), "cloud": (60, 220, 940, 900)}
    phone = mode == "phone"
    ends = [(210, 210), (790, 210), (210, 850), (790, 850)]
    for k, (x, y) in enumerate(ends):
        P.line([(x, y), (500, 530)], fill=METAL, w=5)
        f = (t * 0.6 + k / 4) % 1
        P.circle(x + (500 - x) * f, y + (530 - y) * f, 12, fill=YEL, outline=None)
    _cloud(P, 500, 530, 280)
    P.text(500, 540, "?", 160, fill=CY) if not lab else P.text(500, 540, lab, 52, fill=WHITE)
    for k, (x, y) in enumerate(ends):
        if phone:
            P.rect(x - 85, y - 50, x + 85, y + 60, fill=FILL, outline=GREEN, w=5, r=18)
            P.rect(x - 95, y - 85, x + 95, y - 45, fill=FILL2, outline=GREEN, w=5, r=18)
            P.circle(x, y + 5, 32, fill=FILL2, outline=GREEN, w=3)
        else:
            P.rect(x - 90, y - 65, x + 90, y + 55, fill=FILL, outline=GREEN, w=5, r=8)
            P.rect(x - 70, y - 48, x + 70, y + 30, fill=FILL2, outline=CY, w=3)
            P.line([(x - 35, y + 75), (x + 35, y + 75)], fill=GREEN, w=5)
    return {"cloud": (180, 280, 820, 790), "boxes": (100, 110, 900, 940)}

def santa_radar(P, t, sc):
    """NORAD tracks Santa. mode ad (1955 newspaper ad with phone number), redphone (red hotline phone ringing on a desk), radar (green scope with sweep and a sleigh blip), word (NORAD TRACKS SANTA). label, number. parts ad/number (ad), phone/desk (redphone), scope/blip (radar), word."""
    mode = sc.get("mode", "ad"); lab = sc.get("label")
    if mode == "word":
        P.text(500, 380, "NORAD", 200, fill=CY)
        P.text(500, 560, "TRACKS SANTA", 90, fill=RED)
        if lab: P.text(500, 760, lab, 60, fill=YEL)
        return {"word": (80, 200, 920, 820)}
    if mode == "radar":
        cx, cy, R = 500, 540, 360
        P.circle(cx, cy, R, fill=(6, 30, 16), outline=GREEN, w=7)
        for r in (90, 180, 270): P.circle(cx, cy, r, fill=None, outline=(40, 120, 70), w=2)
        P.line([(cx - R, cy), (cx + R, cy)], fill=(40, 120, 70), w=2); P.line([(cx, cy - R), (cx, cy + R)], fill=(40, 120, 70), w=2)
        for k in range(6):
            a = t * 1.6 - k * 0.07
            P.line([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R)], fill=(80, 255 - k * 30, 140 - k * 15), w=8 - k)
        bx = cx - 230 + (t * 40) % 460; by = cy - 120 + math.sin(t) * 40
        for k in range(5): P.circle(bx - k * 22, by + k * 6, 10 - k * 1.5, fill=(255, 222, 70), outline=None)
        P.circle(bx, by, 22, fill=RED if blink(t, 2) else YEL, outline=WHITE, w=3)
        P.text(500, 110, lab or "SANTA SPOTTED", 56, fill=YEL)
        return {"scope": (120, 150, 880, 920), "blip": (bx - 200, by - 200, bx + 200, by + 200)}
    if mode == "redphone":
        P.rect(60, 720, 940, 780, fill=FILL2, outline=METAL, w=5, r=8)
        sh = math.sin(t * 40) * 8 if (t % 1.2) < 0.7 else 0
        P.poly([(300 + sh, 720), (340 + sh, 540), (660 + sh, 540), (700 + sh, 720)], fill=(150, 20, 25), outline=RED, w=6)
        P.circle(500 + sh, 630, 70, fill=(110, 10, 15), outline=(255, 140, 140), w=4)
        for i in range(10):
            a = -math.pi / 2 + i * 0.55
            P.circle(500 + sh + math.cos(a) * 48, 630 + math.sin(a) * 48, 9, fill=DARK, outline=None)
        P.rect(270 + sh, 450 - abs(sh), 730 + sh, 520 - abs(sh), fill=(150, 20, 25), outline=RED, w=6, r=30)
        if (t % 1.2) < 0.7:
            for k in (1, 2):
                P.line([(250 - k * 30, 470 - k * 30), (210 - k * 30, 430 - k * 30)], fill=YEL, w=6)
                P.line([(750 + k * 30, 470 - k * 30), (790 + k * 30, 430 - k * 30)], fill=YEL, w=6)
        P.text(500, 860, sc.get("number", "TOP SECRET LINE"), 48, fill=WHITE)
        P.text(500, 200, lab or "RING RING", 60, fill=YEL)
        return {"phone": (150, 130, 850, 900), "desk": (40, 120, 960, 920)}
    # ad
    P.rect(120, 140, 880, 900, fill=(225, 220, 200), outline=METAL, w=6)
    ink = (30, 30, 30)
    P.text(500, 230, "HEY KIDS!", 80, fill=(170, 20, 20))
    P.text(500, 320, "CALL SANTA", 70, fill=ink)
    P.circle(500, 500, 95, fill=(240, 200, 170), outline=ink, w=4)
    P.poly([(380, 520), (620, 520), (560, 640), (500, 670), (440, 640)], fill=WHITE, outline=ink, w=4)
    P.poly([(410, 440), (590, 440), (520, 350), (480, 350)], fill=(200, 30, 30), outline=ink, w=4)
    P.circle(470, 490, 10, fill=ink, outline=None); P.circle(530, 490, 10, fill=ink, outline=None)
    num = sc.get("number", "ME 2-6681")
    P.rect(180, 720, 820, 830, fill=(255, 240, 120) if blink(t, 1.2) else (225, 220, 200), outline=(170, 20, 20), w=5)
    P.text(500, 775, num, 80, fill=ink)
    P.text(500, 960, lab or "COLORADO SPRINGS, 1955", 48, fill=YEL)
    return {"ad": (100, 120, 900, 1000), "number": (160, 620, 840, 900)}

def human_computer(P, t, sc):
    """When computers were people. mode desk (one person at a desk with paper and an adding machine), room (rows of people at desks), vs (person vs electronic machine), word (COMPUTER = A PERSON WHO COMPUTES). label. parts person/paper/calc (desk), room, person/machine (vs), word."""
    mode = sc.get("mode", "desk"); lab = sc.get("label")
    def person(cx, cy, s, col=CY, ph=0.0):
        P.circle(cx, cy - 0.55 * s, 0.2 * s, fill=FILL2, outline=col, w=max(3, s * 0.025))
        P.poly([(cx - 0.32 * s, cy + 0.2 * s), (cx - 0.22 * s, cy - 0.3 * s), (cx + 0.22 * s, cy - 0.3 * s), (cx + 0.32 * s, cy + 0.2 * s)], fill=FILL, outline=col, w=max(3, s * 0.025))
        hx = cx + 0.25 * s + math.sin(t * 6 + ph) * 0.06 * s
        P.line([(cx + 0.2 * s, cy - 0.2 * s), (hx, cy + 0.15 * s)], fill=col, w=max(3, s * 0.05))
    def desk(cx, cy, s, ph=0.0):
        P.rect(cx - 0.6 * s, cy + 0.2 * s, cx + 0.6 * s, cy + 0.3 * s, fill=FILL2, outline=METAL, w=max(2, s * 0.02))
        P.rect(cx + 0.05 * s, cy + 0.02 * s, cx + 0.45 * s, cy + 0.2 * s, fill=WHITE, outline=METAL, w=2)
    if mode == "word":
        P.text(500, 340, "COMPUTER", 170, fill=GREEN)
        P.text(500, 500, "= A PERSON", 90, fill=WHITE)
        P.text(500, 610, "WHO COMPUTES", 80, fill=CY)
        if lab: P.text(500, 800, lab, 60, fill=YEL)
        return {"word": (60, 200, 940, 860)}
    if mode == "room":
        for r in range(3):
            for c in range(3):
                x = 200 + c * 300; y = 360 + r * 230
                person(x - 30, y, 160, ph=r + c * 0.7); desk(x, y, 160)
        P.text(500, 130, lab or "A ROOM FULL OF COMPUTERS", 46, fill=YEL)
        return {"room": (40, 90, 960, 960)}
    if mode == "vs":
        person(260, 600, 380)
        P.rect(80, 680, 440, 720, fill=FILL2, outline=METAL, w=4)
        P.text(500, 560, "VS", 90, fill=RED)
        P.rect(600, 300, 920, 840, fill=FILL, outline=GREEN, w=6, r=10)
        for j in range(6):
            for i in range(5):
                on = blink(t, 2.5, i * 0.21 + j * 0.37)
                P.circle(650 + i * 55, 360 + j * 70, 14, fill=YEL if on else DARK, outline=GREEN, w=2)
        P.text(500, 160, lab or "PERSON VS MACHINE", 52, fill=YEL)
        return {"person": (40, 200, 500, 900), "machine": (540, 220, 980, 900)}
    # desk
    person(380, 560, 520)
    P.rect(80, 680, 920, 730, fill=FILL2, outline=METAL, w=5)
    P.rect(520, 470, 800, 680, fill=WHITE, outline=METAL, w=4)
    n = int(t * 3) % 6
    for k in range(5):
        if k <= n: P.text(660, 505 + k * 36, ["4,719", "x 3.14", "-----", "14,817", "+ 0.66"][k], 30, fill=(30, 30, 30))
    P.rect(140, 600, 330, 680, fill=FILL, outline=GREEN, w=4, r=6)
    for i in range(4):
        for j in range(2): P.circle(170 + i * 42, 625 + j * 32, 11, fill=DARK, outline=GREEN, w=2)
    P.text(500, 150, lab or "A HUMAN COMPUTER", 56, fill=YEL)
    return {"person": (100, 90, 700, 780), "paper": (480, 420, 840, 720), "calc": (100, 520, 380, 720)}

def switchboard(P, t, sc):
    """Early telephone story. mode board (operator at a cord switchboard), dial (rotary dial turning), hook (candlestick phone, earpiece on its hook), word (big word, from label). label. parts board/operator/plug (board), dial/holes/stop (dial), phone/hook/ear (hook), word."""
    mode = sc.get("mode", "board"); lab = sc.get("label")
    if mode == "word":
        P.text(500, 420, lab or "DIAL", 190, fill=GREEN)
        if sc.get("sub2"): P.text(500, 600, sc["sub2"], 52, fill=YEL)
        return {"word": (60, 250, 940, 700)}
    if mode == "dial":
        P.circle(500, 520, 330, fill=FILL, outline=METAL, w=8)
        ang = -0.9 * max(0.0, math.sin(t * 1.6))
        for k in range(10):
            a = math.radians(-60 - k * 27) + ang
            x, y = 500 + 235 * math.cos(a), 520 + 235 * math.sin(a)
            P.circle(x, y, 48, fill=DARK, outline=GREEN, w=4)
            P.text(x, y, str((k + 1) % 10), 40, fill=WHITE)
        P.circle(500, 520, 110, fill=FILL2, outline=GREEN, w=5)
        P.line([(760, 700), (820, 760)], fill=YEL, w=12)
        P.text(500, 520, lab or "DIAL", 48, fill=YEL)
        return {"dial": (130, 150, 870, 890), "holes": (180, 200, 820, 840), "stop": (680, 620, 880, 820)}
    if mode == "hook":
        P.rect(380, 820, 620, 880, fill=FILL2, outline=METAL, w=5, r=10)
        P.rect(470, 380, 530, 820, fill=FILL, outline=METAL, w=5)
        P.circle(500, 360, 70, fill=FILL2, outline=GREEN, w=5)
        P.circle(500, 360, 30, fill=DARK, outline=GREEN, w=3)
        up = 1 if (int(t * 0.8) % 2) else 0
        P.line([(530, 470), (620, 470), (620, 430)], fill=YEL, w=8)
        ey = 330 - up * 120
        P.rect(600, ey, 680, ey + 170, fill=FILL2, outline=CY, w=5, r=18)
        P.line([(640, ey + 170), (640, 760), (530, 780)], fill=CY, w=4)
        P.text(500, 140, lab or ("ON THE HOOK" if not up else "OFF THE HOOK"), 52, fill=YEL)
        return {"phone": (300, 100, 760, 900), "hook": (520, 380, 720, 520), "ear": (560, 180, 720, 520)}
    # board
    P.rect(160, 150, 900, 760, fill=FILL, outline=METAL, w=6, r=10)
    for r in range(5):
        for c in range(8):
            on = blink(t, 1.3, r * 0.31 + c * 0.17)
            P.circle(230 + c * 88, 220 + r * 80, 20, fill=DARK, outline=GREEN, w=3)
            if on and (r + c) % 3 == 0: P.circle(230 + c * 88, 220 + r * 80, 9, fill=YEL, outline=None)
    for k in range(4):
        x0 = 260 + k * 160; sw = math.sin(t * 2 + k) * 20
        P.line([(x0, 720), (x0 + 40 + sw, 620), (300 + k * 150, 300 + (k % 3) * 80)], fill=RED if k == 1 else CY, w=5)
    P.circle(160, 640, 90, fill=FILL2, outline=CY, w=5)
    P.poly([(60, 900), (90, 740), (230, 740), (260, 900)], fill=FILL, outline=CY, w=5)
    P.line([(200, 760), (330, 560)], fill=CY, w=10)
    P.text(530, 80, lab or "THE OPERATOR", 52, fill=YEL)
    return {"board": (140, 40, 920, 800), "operator": (40, 520, 360, 920), "plug": (240, 440, 620, 760)}

def ledger(P, t, sc):
    """Spreadsheet origin. mode book (open accounting ledger, one grid across both pages), board (blackboard grid, one number changes and the rest redo), screen (early computer with a grid program), word (SPREAD + SHEET). label. parts book/fold/grid (book), board/cell (board), screen/cell (screen), word."""
    mode = sc.get("mode", "book"); lab = sc.get("label")
    def grid(x0, y0, x1, y1, rows, cols, col, nums=None, hi=None, txt=(30, 30, 30), sz=26):
        for i in range(rows + 1): P.line([(x0, y0 + (y1 - y0) * i / rows), (x1, y0 + (y1 - y0) * i / rows)], fill=col, w=2)
        for j in range(cols + 1): P.line([(x0 + (x1 - x0) * j / cols, y0), (x0 + (x1 - x0) * j / cols, y1)], fill=col, w=2)
        if nums:
            for (i, j, s) in nums:
                cx = x0 + (x1 - x0) * (j + 0.5) / cols; cy = y0 + (y1 - y0) * (i + 0.5) / rows
                if hi == (i, j): P.rect(cx - (x1 - x0) / cols / 2 + 3, cy - (y1 - y0) / rows / 2 + 3, cx + (x1 - x0) / cols / 2 - 3, cy + (y1 - y0) / rows / 2 - 3, fill=YEL, outline=None)
                P.text(cx, cy, s, sz, fill=txt)
    if mode == "word":
        P.text(500, 330, "SPREAD", 170, fill=GREEN)
        P.text(500, 470, "+", 100, fill=WHITE)
        P.text(500, 610, "SHEET", 170, fill=CY)
        if lab: P.text(500, 790, lab, 56, fill=YEL)
        return {"word": (60, 200, 940, 860)}
    if mode == "board":
        P.rect(80, 180, 920, 800, fill=(16, 40, 30), outline=(150, 110, 60), w=16)
        step = int(t * 1.2)
        base = [120, 80, 45, 30]
        changed = step >= 2
        vals = [150 if (changed and k == 0) else base[k] for k in range(4)]
        tot = sum(vals)
        nums = [(0, 0, "SALES"), (1, 0, "COSTS"), (2, 0, "RENT"), (3, 0, "TAX"), (4, 0, "TOTAL")]
        for k in range(4): nums.append((k, 1, str(vals[k])))
        nums.append((4, 1, str(tot) if step >= 4 or not changed else "?"))
        grid(140, 240, 860, 740, 5, 2, (200, 220, 210), nums, hi=(0, 1) if changed else None, txt=WHITE, sz=46)
        P.text(500, 870, lab or "CHANGE ONE NUMBER...", 50, fill=YEL)
        return {"board": (60, 160, 940, 920), "cell": (480, 220, 880, 480)}
    if mode == "screen":
        P.rect(140, 120, 860, 690, fill=FILL, outline=METAL, w=8, r=30)
        P.rect(190, 170, 810, 600, fill=DARK, outline=GREEN, w=4, r=10)
        cols = "ABCD"
        for j, c in enumerate(cols): P.text(300 + j * 130, 200, c, 30, fill=CY)
        cur = int(t * 2) % 4
        for i in range(5):
            P.text(220, 250 + i * 66, str(i + 1), 28, fill=CY)
            for j in range(4):
                if (i, j) == (cur, 1): P.rect(240 + j * 130, 225 + i * 66, 360 + j * 130, 275 + i * 66, fill=GREEN, outline=None)
                P.text(300 + j * 130, 250 + i * 66, str((i + 2) * (j + 3) * 7), 28, fill=DARK if (i, j) == (cur, 1) else GREEN)
        P.rect(300, 690, 700, 740, fill=FILL2, outline=METAL, w=5)
        P.rect(120, 760, 880, 900, fill=FILL, outline=METAL, w=6, r=12)
        for r in range(2):
            for c in range(12): P.rect(150 + c * 60, 785 + r * 50, 195 + c * 60, 820 + r * 50, fill=FILL2, outline=(50, 130, 85), w=2, r=3)
        P.text(500, 70, lab or "1979", 50, fill=YEL)
        return {"screen": (130, 40, 870, 760), "cell": (200, 160, 820, 620)}
    # book
    P.poly([(80, 250), (490, 290), (490, 830), (80, 790)], fill=WHITE, outline=METAL, w=4)
    P.poly([(510, 290), (920, 250), (920, 790), (510, 830)], fill=WHITE, outline=METAL, w=4)
    P.line([(500, 280), (500, 840)], fill=(120, 120, 120), w=8)
    for i in range(10):
        y = 330 + i * 46
        P.line([(110, y), (890, y)], fill=(90, 160, 120), w=2)
    for x in [180, 300, 420, 580, 700, 820]: P.line([(x, 310), (x, 790)], fill=(200, 90, 90), w=2)
    sw = (math.sin(t * 2) + 1) / 2
    P.line([(110, 560), (110 + 780 * sw, 560)], fill=YEL, w=10)
    P.text(500, 150, lab or "ONE TABLE, TWO PAGES", 50, fill=YEL)
    return {"book": (60, 100, 940, 860), "fold": (380, 260, 620, 860), "grid": (100, 300, 900, 800)}

def linux_name(P, t, sc):
    """Linux was almost Freax. mode word (FREE + FREAK + X = FREAX), folder (1991 FTP server listing, folder typed as linux, freax crossed out), name (LINUS + UNIX = LINUX), post (1991 newsgroup post 'just a hobby'), everywhere (phone, server racks, supercomputer all running Linux). label. parts word, server/folder (folder), word/linus/unix (name), post/quote (post), phone/racks/all (everywhere)."""
    mode = sc.get("mode", "word"); lab = sc.get("label")
    if mode == "name":
        P.text(290, 300, "LINUS", 110, fill=CY); P.text(500, 300, "+", 90, fill=WHITE); P.text(710, 300, "UNIX", 110, fill=GREEN)
        f = min(1.0, t / 1.2)
        P.line([(290, 370), (500, 370 + 140 * f)], fill=METAL, w=6); P.line([(710, 370), (500, 370 + 140 * f)], fill=METAL, w=6)
        P.text(500, 600, "LINUX", 190, fill=YEL)
        P.text(500, 820, lab or "TOO EGOTISTICAL?", 56, fill=WHITE)
        return {"word": (60, 160, 940, 900), "linus": (120, 200, 480, 420), "unix": (530, 200, 900, 420)}
    if mode == "folder":
        P.rect(90, 130, 910, 870, fill=FILL, outline=METAL, w=8, r=24)
        P.rect(130, 170, 870, 790, fill=DARK, outline=GREEN, w=4, r=10)
        P.text(160, 215, "ftp.funet.fi", 40, fill=CY, anchor="lm")
        P.text(160, 290, "/pub/os/", 44, fill=GREEN, anchor="lm")
        for i, nm in enumerate(["minix/", "unix/"]):
            P.text(230, 370 + i * 70, nm, 44, fill=METAL, anchor="lm")
        P.text(230, 510, "freax/", 44, fill=(130, 90, 90), anchor="lm"); P.line([(220, 512), (420, 512)], fill=RED, w=8)
        word = "linux/"; n = min(len(word), int(t * 5) + 1)
        P.rect(215, 555, 640, 625, fill=FILL2, outline=YEL, w=4, r=8)
        P.text(230, 590, word[:n] + ("_" if blink(t, 2) else ""), 50, fill=YEL, anchor="lm")
        P.text(500, 830, lab or "SEPTEMBER 1991", 46, fill=YEL)
        return {"server": (60, 100, 940, 900), "folder": (160, 450, 700, 660)}
    if mode == "post":
        P.rect(80, 160, 920, 840, fill=WHITE, outline=METAL, w=6, r=14)
        P.rect(80, 160, 920, 250, fill=(200, 215, 210), outline=METAL, w=6, r=14)
        P.text(120, 205, "comp.os.minix", 40, fill=DARK, anchor="lm")
        lines = ["I'm doing a (free)", "operating system", "(just a hobby,", "won't be big and", "professional...)"]
        n = min(len(lines), int(t * 2.2) + 1)
        for i in range(n):
            col = (180, 40, 40) if i in (2, 3, 4) else (30, 30, 30)
            P.text(130, 320 + i * 95, lines[i], 54, fill=col, anchor="lm")
        P.text(500, 100, lab or "AUGUST 25, 1991", 50, fill=YEL)
        return {"post": (60, 60, 940, 860), "quote": (100, 450, 900, 800)}
    if mode == "everywhere":
        # phone
        P.rect(90, 300, 330, 760, fill=FILL, outline=GREEN, w=6, r=34)
        P.rect(115, 345, 305, 700, fill=DARK, outline=CY, w=3, r=10)
        P.text(210, 520, "ANDROID", 30, fill=GREEN)
        # racks
        for i, x in enumerate([450, 640, 830]):
            P.rect(x - 80, 230, x + 80, 820, fill=FILL, outline=METAL, w=5, r=8)
            for j in range(8):
                y = 260 + j * 68; P.rect(x - 66, y, x + 66, y + 50, fill=FILL2, outline=GREEN, w=2, r=4)
                P.circle(x + 48, y + 25, 7, fill=GREEN if blink(t, 3, i * 0.3 + j * 0.17) else DARK, outline=None)
        P.text(500, 130, lab or "RUNS ON LINUX", 64, fill=YEL)
        P.text(640, 880, "SUPERCOMPUTERS", 40, fill=CY)
        return {"phone": (60, 250, 360, 800), "racks": (350, 180, 940, 920), "all": (40, 60, 960, 940)}
    # word
    P.text(500, 230, "FREAX", 190, fill=YEL)
    parts = [("FREE", 200, GREEN), ("FREAK", 500, CY), ("X", 800, RED)]
    n = min(3, int(t * 2) + 1)
    for i in range(n):
        s_, x, c = parts[i]
        P.line([(500, 340), (x, 470)], fill=METAL, w=5)
        P.text(x, 540, s_, 90, fill=c)
    if n == 3: P.text(800, 640, "(UNIX)", 44, fill=METAL)
    P.text(500, 820, lab or "THE NAME HE PICKED", 56, fill=WHITE)
    return {"word": (60, 100, 940, 900)}

def java_cup(P, t, sc):
    """Why Java is called Java. mode tree (oak tree outside an office window), word (OAK crossed out, TAKEN), cup (steaming coffee cup with JAVA), hex (class file bytes CA FE BA BE), script (JAVA vs JAVASCRIPT, not related). label. parts window/tree (tree), word, cup/steam (cup), bytes/file (hex), word (script)."""
    mode = sc.get("mode", "cup"); lab = sc.get("label")
    if mode == "tree":
        P.rect(120, 160, 880, 860, fill=FILL, outline=METAL, w=14, r=8)
        P.line([(500, 160), (500, 860)], fill=METAL, w=10); P.line([(120, 510), (880, 510)], fill=METAL, w=10)
        P.rect(470, 560, 530, 840, fill=(110, 80, 50), outline=(160, 120, 80), w=4)
        sway = math.sin(t * 2) * 10
        for (dx, dy, r) in [(-150, 420, 150), (150, 420, 150), (0, 320, 170), (-80, 520, 130), (90, 530, 130)]:
            P.circle(500 + dx + sway, dy, r, fill=(30, 90, 50), outline=GREEN, w=4)
        P.text(500, 90, lab or "OAK", 70, fill=YEL)
        return {"window": (90, 120, 910, 900), "tree": (300, 140, 700, 860)}
    if mode == "word":
        P.text(500, 330, "OAK", 230, fill=GREEN)
        if t > 0.6: P.line([(230, 420), (770, 240)], fill=RED, w=18)
        if t > 1.0:
            P.rect(260, 540, 740, 680, fill=None, outline=RED, w=10, r=10)
            P.text(500, 610, "TAKEN", 100, fill=RED)
        P.text(500, 820, lab or "TRADEMARK", 56, fill=WHITE)
        return {"word": (60, 150, 940, 880)}
    if mode == "hex":
        P.rect(140, 140, 860, 860, fill=FILL, outline=METAL, w=6, r=14)
        P.text(500, 200, lab or "EVERY JAVA FILE STARTS:", 40, fill=YEL)
        byts = ["CA", "FE", "BA", "BE"]
        n = min(4, int(t * 2.5) + 1)
        for i in range(4):
            x = 230 + i * 180
            P.rect(x - 75, 290, x + 75, 420, fill=FILL2 if i < n else DARK, outline=YEL if i < n else GREEN, w=5, r=10)
            if i < n: P.text(x, 355, byts[i], 70, fill=YEL)
        for r in range(4):
            for c in range(8):
                P.text(205 + c * 84, 500 + r * 80, "%02X" % ((r * 37 + c * 91 + 13) % 256), 36, fill=(50, 130, 85))
        return {"file": (100, 100, 900, 900), "bytes": (130, 260, 870, 450)}
    if mode == "script":
        P.text(500, 260, "JAVA", 150, fill=YEL)
        P.text(500, 470, "JAVASCRIPT", 110, fill=CY)
        P.text(500, 640, "NOT RELATED", 80, fill=RED)
        P.text(500, 800, lab or "JUST MARKETING", 54, fill=WHITE)
        return {"word": (60, 140, 940, 880)}
    # cup
    P.poly([(300, 420), (700, 420), (660, 800), (340, 800)], fill=WHITE, outline=METAL, w=6)
    P.circle(730, 560, 80, fill=None, outline=WHITE, w=22)
    P.poly([(300, 420), (700, 420), (690, 470), (310, 470)], fill=(110, 70, 40), outline=None)
    P.rect(240, 800, 760, 840, fill=METAL, outline=None, r=20)
    for k in range(3):
        x = 400 + k * 100
        pts = [(x + 25 * math.sin(t * 3 + k + y / 40), y) for y in range(160, 400, 12)]
        P.line(pts, fill=METAL, w=6)
    P.text(500, 630, "JAVA", 100, fill=(110, 70, 40))
    if lab: P.text(500, 920, lab, 52, fill=YEL)
    return {"cup": (180, 140, 840, 880), "steam": (300, 120, 700, 440)}

_TILT = ["X", "XX", "XXX", "XXXX", "XXXXX", "XXXXXX", "XXXXXXX", "XXXXXXXX", "XXXXXXXXX", "XXXXX", "XX.XX", "X...XX", "....XX", ".....XX", ".....XX"]
_UPRIGHT = ["......X", "......X", ".....XXX", ".....XXX", "....XXXXX", "....XXXXX", "...XXXXXXX", "...XXXXXXX", "..XXXXXXXXX", "......X", "......X", "......X", "......X", "......X", "......X"]

def _bitmap(P, rows, x0, y0, c, col, ox=0, oy=0, grid=True, n=16, edge=None):
    if grid:
        P.rect(x0, y0, x0 + n * c, y0 + n * c, fill=DARK, outline=METAL, w=4)
        for k in range(n + 1):
            P.line([(x0 + k * c, y0), (x0 + k * c, y0 + n * c)], fill=(30, 70, 50), w=1)
            P.line([(x0, y0 + k * c), (x0 + n * c, y0 + k * c)], fill=(30, 70, 50), w=1)
    for r, row in enumerate(rows):
        for q, ch in enumerate(row):
            if ch == "X":
                x = x0 + (q + ox) * c; y = y0 + (r + oy) * c
                hl = edge and edge(q, r, row)
                P.rect(x + 1, y + 1, x + c - 1, y + c - 1, fill=YEL if hl else col, outline=None)

def cursor_arrow(P, t, sc):
    """Why the mouse pointer is tilted. mode screen (text lines + tilted pointer gliding), bug (1960s screen, upright pointer called 'BUG'), upright (16x16 grid, symmetric arrow, jagged), tilted (16x16 grid, tilted arrow, straight left edge lit), compare (both side by side), today (big pointer + LISA/MAC/WINDOWS). label; parts screen/cursor, grid/tip/edge, left/right/both, cursor/row."""
    mode = sc.get("mode", "screen"); lab = sc.get("label")
    if mode in ("screen", "bug"):
        P.rect(100, 140, 900, 760, fill=FILL, outline=METAL, w=8, r=24)
        P.rect(140, 180, 860, 720, fill=DARK, outline=GREEN, w=4, r=10)
        for k in range(7):
            P.line([(180, 230 + k * 64), (180 + (560 - (k * 97) % 260), 230 + k * 64)], fill=(50, 130, 85), w=14)
        cx = 520 + 120 * math.sin(t * 1.1); cy = 470 + 80 * math.sin(t * 0.8)
        rows = _UPRIGHT if mode == "bug" else _TILT
        c = 11
        for r, row in enumerate(rows):
            for q, ch in enumerate(row):
                if ch == "X":
                    x = cx + q * c - (66 if mode == "bug" else 0); y = cy + r * c
                    P.rect(x, y, x + c, y + c, fill=WHITE, outline=None)
        if mode == "bug":
            P.text(cx + 130, cy + 60, "BUG", 56, fill=YEL)
        P.rect(420, 760, 580, 820, fill=FILL2, outline=METAL, w=4)
        P.text(500, 890, lab or ("1968" if mode == "bug" else "LOOK CLOSER"), 56, fill=YEL)
        return {"screen": (80, 120, 920, 920), "cursor": (cx - 160, cy - 80, cx + 260, cy + 240)}
    if mode in ("upright", "tilted"):
        c = 42; x0 = 500 - 8 * c; y0 = 150
        if mode == "upright":
            _bitmap(P, _UPRIGHT, x0, y0, c, RED if t > 1.2 else WHITE, ox=1, oy=0)
            P.text(500, 900, lab or "BOTH EDGES JAGGED", 54, fill=RED)
            tip = (x0 + 4 * c, y0 - 20, x0 + 11 * c, y0 + 6 * c)
        else:
            edge = (lambda q, r, row: q == 0 and r < 12) if t > 0.8 else None
            _bitmap(P, _TILT, x0, y0, c, WHITE, ox=3, oy=1, edge=edge)
            P.text(500, 900, lab or "ONE STRAIGHT EDGE", 54, fill=YEL)
            tip = (x0 + 1 * c, y0, x0 + 8 * c, y0 + 7 * c)
        return {"grid": (x0 - 40, y0 - 40, x0 + 16 * c + 40, y0 + 16 * c + 140), "tip": tip,
                "edge": (x0 + 1 * c, y0, x0 + 9 * c, y0 + 13 * c)}
    if mode == "compare":
        c = 22
        for k, (rows, ox, oy, col, word) in enumerate([(_UPRIGHT, 1, 0, RED, "UPRIGHT"), (_TILT, 3, 1, GREEN, "TILTED")]):
            x0 = 90 + k * 460; y0 = 260
            _bitmap(P, rows, x0, y0, c, WHITE, ox=ox, oy=oy)
            P.text(x0 + 8 * c, y0 + 16 * c + 60, word, 56, fill=col)
            if k == 0 and t > 1.0: P.text(x0 + 8 * c, y0 - 60, "BLURRY", 44, fill=RED)
            if k == 1 and t > 1.0: P.text(x0 + 8 * c, y0 - 60, "SHARP", 44, fill=GREEN)
        if lab: P.text(500, 860, lab, 52, fill=YEL)
        return {"left": (60, 160, 500, 760), "right": (520, 160, 960, 760), "both": (60, 160, 960, 900)}
    # today
    c = 26; x0 = 330; y0 = 140
    _bitmap(P, _TILT, x0, y0, c, WHITE, ox=0, oy=0, grid=False)
    for i, w in enumerate(["LISA", "MAC", "WINDOWS"]):
        x = 200 + i * 300
        on = t > 0.5 + i * 0.5
        P.rect(x - 130, 640, x + 130, 740, fill=FILL2 if on else DARK, outline=YEL if on else GREEN, w=5, r=12)
        P.text(x, 690, w, 46, fill=YEL if on else (60, 120, 80))
    P.text(500, 860, lab or "SAME TILT", 56, fill=CY)
    return {"cursor": (250, 100, 700, 560), "row": (40, 600, 960, 800)}

def _flame_bird(P, x, y, s, t, col=(255, 140, 40)):
    f = math.sin(t * 6) * 0.08
    P.poly([(x, y - 120 * s), (x + 60 * s, y - 20 * s), (x + 130 * s, y - 90 * s * (1 + f)), (x + 90 * s, y + 60 * s),
            (x, y + 120 * s), (x - 90 * s, y + 60 * s), (x - 130 * s, y - 90 * s * (1 - f)), (x - 60 * s, y - 20 * s)], fill=col, outline=YEL, w=4)
    P.circle(x, y - 40 * s, 22 * s, fill=YEL, outline=None)

def _red_panda(P, x, y, s, t):
    o = (220, 100, 40)
    tail = math.sin(t * 2) * 30
    for k in range(6):
        P.circle(x + (250 + k * 40) * s, y + (180 - k * 55) * s + tail * k / 6 * s, 52 * s, fill=o if k % 2 == 0 else (110, 50, 25), outline=None)
    P.circle(x - 125 * s, y - 120 * s, 60 * s, fill=o, outline=WHITE, w=6)
    P.circle(x + 125 * s, y - 120 * s, 60 * s, fill=o, outline=WHITE, w=6)
    P.circle(x, y, 170 * s, fill=o, outline=None)
    P.circle(x - 80 * s, y - 50 * s, 42 * s, fill=WHITE, outline=None); P.circle(x + 80 * s, y - 50 * s, 42 * s, fill=WHITE, outline=None)
    P.circle(x, y + 70 * s, 75 * s, fill=WHITE, outline=None)
    P.circle(x - 70 * s, y - 10 * s, 18 * s, fill=DARK, outline=None); P.circle(x + 70 * s, y - 10 * s, 18 * s, fill=DARK, outline=None)
    P.circle(x, y + 50 * s, 20 * s, fill=DARK, outline=None)

def fox_names(P, t, sc):
    """Firefox's names. mode window (browser window titled with `name`, flame-bird icon), clash (our `name` vs `owner` box, TAKEN), names (PHOENIX > FIREBIRD > FIREFOX, struck one by one), panda (red panda; label), ad (two-page newspaper spread of tiny donor names). label; parts window/icon, left/right/both, names/phoenix/firebird/firefox, panda/face/tail, paper/names."""
    mode = sc.get("mode", "window"); lab = sc.get("label"); name = sc.get("name", "PHOENIX")
    if mode == "window":
        P.rect(80, 170, 920, 820, fill=FILL, outline=METAL, w=6, r=18)
        P.rect(80, 170, 920, 250, fill=FILL2, outline=METAL, w=6, r=18)
        for i, col in enumerate([RED, YEL, GREEN]): P.circle(130 + i * 45, 210, 14, fill=col, outline=None)
        P.text(560, 210, name, 46, fill=WHITE)
        P.rect(120, 280, 880, 340, fill=DARK, outline=GREEN, w=3, r=20)
        P.text(150, 310, "http://", 32, fill=(60, 140, 90), anchor="lm")
        _flame_bird(P, 500, 560, 1.4, t)
        P.text(500, 900, lab or "2002", 60, fill=YEL)
        return {"window": (60, 140, 940, 960), "icon": (280, 360, 720, 760)}
    if mode == "clash":
        owner = sc.get("owner", "PHOENIX\nTECHNOLOGIES")
        P.rect(50, 300, 440, 640, fill=FILL2, outline=CY, w=6, r=14)
        P.text(245, 400, name, 56, fill=CY); P.text(245, 520, sc.get("ours", "BROWSER"), 40, fill=METAL)
        P.rect(560, 300, 950, 640, fill=FILL2, outline=YEL, w=6, r=14)
        for i, ln in enumerate(owner.split("\n")): P.text(755, 380 + i * 60, ln, 40, fill=YEL)
        P.text(755, 560, sc.get("theirs", "BIOS MAKER"), 40, fill=METAL)
        P.text(500, 470, "VS", 50, fill=WHITE)
        if t > 0.9:
            P.line([(70, 620), (420, 320)], fill=RED, w=14)
            P.text(500, 760, "NAME TAKEN", 70, fill=RED)
        if lab: P.text(500, 180, lab, 54, fill=YEL)
        return {"left": (40, 250, 500, 700), "right": (500, 250, 960, 700), "both": (40, 140, 960, 840)}
    if mode == "names":
        items = [("PHOENIX", "2002"), ("FIREBIRD", "2003"), ("FIREFOX", "2004")]
        k = int(sc.get("upto", 3))
        for i, (w, y) in enumerate(items):
            yy = 260 + i * 220
            col = YEL if i == k - 1 else (CY if i < k else (50, 90, 70))
            P.text(370, yy, w, 92, fill=col); P.text(840, yy, y, 56, fill=METAL)
            if i < k - 1 and t > 0.5 + i * 0.4: P.line([(100, yy), (640, yy)], fill=RED, w=14)
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"names": (60, 140, 960, 860), "phoenix": (100, 160, 940, 360), "firebird": (100, 380, 940, 580), "firefox": (100, 600, 940, 800)}
    if mode == "panda":
        _red_panda(P, 430, 480, 1.0, t)
        P.text(500, 860, lab or "RED PANDA", 64, fill=YEL)
        return {"panda": (150, 230, 900, 760), "face": (240, 280, 620, 700), "tail": (580, 230, 920, 760)}
    # ad
    P.rect(70, 150, 930, 830, fill=(225, 225, 215), outline=METAL, w=6)
    P.line([(500, 150), (500, 830)], fill=(150, 150, 140), w=4)
    P.text(500, 210, sc.get("head", "THANK YOU"), 56, fill=DARK)
    n = min(60, int(t * 30) + 8)
    for r in range(n):
        for q in range(2):
            x = 100 + q * 430
            for j in range(5):
                P.line([(x + j * 78, 270 + r * 9), (x + j * 78 + 60, 270 + r * 9)], fill=(60, 60, 60), w=3)
    P.text(500, 900, lab or "DEC 16, 2004", 56, fill=YEL)
    return {"paper": (40, 120, 960, 960), "names": (90, 250, 500, 600)}

def _mini_win(P, x0, y0, x1, y1, title, col, body=WHITE):
    P.rect(x0, y0, x1, y1, fill=FILL, outline=col, w=5, r=10)
    P.rect(x0, y0, x1, y0 + 56, fill=FILL2, outline=col, w=5, r=10)
    P.text(x0 + 20, y0 + 28, title, 28, fill=body, anchor="lm")
    for j in range(3):
        yy = y0 + 90 + j * 44
        if yy < y1 - 20: P.rect(x0 + 24, yy, x1 - 24 - (j * 70) % 160, yy + 18, fill=(40, 70, 60), outline=None, r=6)

def win_name(P, t, sc):
    """How Windows got its name. mode name (code name INTERFACE MANAGER struck out, WINDOWS appears; upto 1/2), windows (overlapping program windows on a screen), soap (bar of soap with bubbles: Hanson's cosmetics past), brands (MULTI-TOOL WORD -> MICROSOFT WORD), late (PROMISED APR 1984 vs SHIPPED NOV 1985), box ($99 retail box). label; parts tag/old/new (name), screen/front (windows), soap (soap), list/old/new (brands), promised/shipped/both (late), box/price (box)."""
    mode = sc.get("mode", "name"); lab = sc.get("label")
    if mode == "name":
        k = int(sc.get("upto", 2))
        P.text(500, 200, "CODE NAME", 48, fill=METAL)
        P.rect(70, 260, 930, 480, fill=FILL2, outline=CY, w=6, r=16)
        P.text(500, 330, "INTERFACE", 80, fill=CY); P.text(500, 420, "MANAGER", 80, fill=CY)
        if k >= 2:
            if t > 0.6: P.line([(110, 450), (890, 290)], fill=RED, w=16)
            if t > 1.0:
                P.rect(150, 560, 850, 760, fill=FILL2, outline=YEL, w=6, r=16)
                for i, (x, y) in enumerate([(230, 615), (260, 615), (230, 645), (260, 645)]):
                    P.rect(x - 13, y - 13, x + 13, y + 13, fill=CY, outline=None)
                P.text(540, 660, "WINDOWS", 100, fill=YEL)
        if lab: P.text(500, 880, lab, 56, fill=YEL)
        return {"tag": (40, 150, 960, 820), "old": (40, 150, 960, 540), "new": (100, 500, 900, 820)}
    if mode == "windows":
        P.rect(50, 150, 950, 830, fill=(8, 22, 30), outline=METAL, w=6, r=14)
        wins = [(90, 200, 560, 560, "CALENDAR"), (330, 300, 800, 660, "NOTEPAD"), (470, 420, 910, 790, "PAINT")]
        n = min(3, 1 + int(t / 0.7))
        for i, (x0, y0, x1, y1, ti) in enumerate(wins[:n]):
            _mini_win(P, x0, y0, x1, y1, ti, YEL if i == n - 1 else CY)
        P.text(500, 900, lab or "WINDOWS ON A SCREEN", 52, fill=YEL)
        return {"screen": (30, 120, 970, 960), "front": (420, 380, 940, 820)}
    if mode == "soap":
        for i in range(7):
            a = t * 1.3 + i * 0.9
            bx = 230 + (i * 97) % 560; by = 420 - ((t * 90 + i * 60) % 260)
            P.circle(bx, by, 18 + (i % 3) * 10, fill=None, outline=CY, w=4)
        P.rect(260, 460, 740, 700, fill=(230, 160, 90), outline=YEL, w=6, r=60)
        P.rect(300, 500, 700, 660, fill=None, outline=(170, 100, 40), w=4, r=44)
        P.text(500, 580, "SOAP", 80, fill=(110, 60, 20))
        P.text(500, 830, lab or "COSMETICS", 60, fill=YEL)
        return {"soap": (180, 200, 820, 900)}
    if mode == "brands":
        rows = [("MULTI-TOOL WORD", "MICROSOFT WORD"), ("MULTI-TOOL PLAN", "MICROSOFT PLAN"), ("INTERFACE MGR", "MICROSOFT WINDOWS")]
        for i, (o, nw) in enumerate(rows):
            y = 230 + i * 220
            P.text(500, y, o, 50, fill=METAL)
            if t > 0.4 + i * 0.4:
                P.line([(150, y), (850, y)], fill=RED, w=10)
                P.text(500, y + 85, nw, 54, fill=YEL if i == 2 else CY)
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"list": (60, 150, 940, 900), "old": (60, 150, 940, 380), "new": (60, 560, 940, 860)}
    if mode == "late":
        P.rect(60, 250, 460, 650, fill=FILL2, outline=CY, w=6, r=14)
        P.text(260, 320, "PROMISED", 46, fill=CY); P.text(260, 450, "APR", 90, fill=WHITE); P.text(260, 560, "1984", 70, fill=WHITE)
        P.rect(540, 250, 940, 650, fill=FILL2, outline=YEL, w=6, r=14)
        P.text(740, 320, "SHIPPED", 46, fill=YEL); P.text(740, 450, "NOV", 90, fill=WHITE); P.text(740, 560, "1985", 70, fill=WHITE)
        if t > 0.8: P.text(500, 760, "19 MONTHS LATE", 64, fill=RED)
        if lab: P.text(500, 160, lab, 54, fill=YEL)
        return {"promised": (30, 200, 500, 700), "shipped": (500, 200, 970, 700), "both": (30, 120, 970, 840)}
    # box
    P.poly([(260, 260), (680, 260), (760, 200), (340, 200)], fill=FILL2, outline=CY, w=5)
    P.poly([(680, 260), (760, 200), (760, 720), (680, 780)], fill=FILL, outline=CY, w=5)
    P.rect(260, 260, 680, 780, fill=(20, 40, 80), outline=CY, w=6)
    P.rect(400, 320, 540, 460, fill=None, outline=WHITE, w=6)
    P.line([(470, 320), (470, 460)], fill=WHITE, w=6); P.line([(400, 390), (540, 390)], fill=WHITE, w=6)
    P.text(470, 530, "WINDOWS", 58, fill=WHITE); P.text(470, 600, "1.0", 54, fill=CY)
    P.circle(720, 720, 90, fill=YEL, outline=None); P.text(720, 720, "$99", 60, fill=DARK)
    P.text(500, 890, lab or "NOV 20, 1985", 58, fill=YEL)
    return {"box": (180, 150, 860, 860), "price": (600, 600, 840, 840)}

def tukey_words(P, t, sc):
    """John Tukey's words. mode memo (Bell Labs memo page, 'binary information digit' shrinks to BIT), word (BInary digiT with B, I, T lit), rivals (BIGIT, BINIT, BIT; the first two struck), hardsoft (hardware: tube and wires vs software: code lines), paper (journal page with 'software' circled), fft (messy wave split into frequency bars). label; parts memo/word (memo), word (word), list/bit (rivals), hard/soft/both (hardsoft), page/word (paper), wave/bars/both (fft)."""
    mode = sc.get("mode", "memo"); lab = sc.get("label")
    if mode == "memo":
        P.rect(150, 140, 850, 860, fill=(228, 228, 215), outline=METAL, w=6)
        P.text(500, 200, "BELL LABS MEMO", 44, fill=DARK)
        P.text(500, 250, sc.get("date", "JAN 9, 1947"), 36, fill=(70, 70, 70))
        for j in range(4): P.line([(200, 310 + j * 40), (800 - (j * 110) % 260, 310 + j * 40)], fill=(90, 90, 90), w=6)
        if t < 1.2:
            P.text(500, 540, "binary", 52, fill=(20, 20, 20)); P.text(500, 600, "information", 52, fill=(20, 20, 20)); P.text(500, 660, "digit", 52, fill=(20, 20, 20))
        else:
            P.rect(330, 520, 670, 680, fill=None, outline=RED, w=6, r=30)
            P.text(500, 600, "bit", 110, fill=(200, 30, 30))
        for j in range(3): P.line([(200, 740 + j * 40), (780 - (j * 90) % 200, 740 + j * 40)], fill=(90, 90, 90), w=6)
        if lab: P.text(500, 930, lab, 54, fill=YEL)
        return {"memo": (100, 120, 900, 900), "word": (240, 470, 760, 720)}
    if mode == "word":
        x0 = 140
        for i, ch in enumerate("BINARY"):
            on = i < 2
            P.text(x0 + i * 120, 360, ch, 150, fill=YEL if on else (70, 110, 90))
        for i, ch in enumerate("DIGIT"):
            on = i == 4
            P.text(200 + i * 120, 560, ch, 150, fill=YEL if on else (70, 110, 90))
        if t > 0.8: P.text(500, 780, "= BIT", 130, fill=CY)
        if lab: P.text(500, 180, lab, 54, fill=CY)
        return {"word": (60, 230, 940, 880)}
    if mode == "rivals":
        for i, w in enumerate(["BIGIT", "BINIT", "BIT"]):
            y = 270 + i * 210
            P.text(500, y, w, 120, fill=YEL if i == 2 else CY)
            if i < 2 and t > 0.5 + i * 0.4: P.line([(260, y), (740, y)], fill=RED, w=14)
        if lab: P.text(500, 900, lab, 54, fill=YEL)
        return {"list": (60, 150, 940, 880), "bit": (200, 600, 800, 800)}
    if mode == "hardsoft":
        P.rect(40, 220, 480, 720, fill=FILL2, outline=CY, w=6, r=16); P.text(260, 270, "HARDWARE", 44, fill=CY)
        P.circle(260, 430, 70, fill=None, outline=(255, 160, 80), w=6)
        P.rect(210, 430, 310, 580, fill=FILL, outline=(255, 160, 80), w=6, r=10)
        glow = 0.6 + 0.4 * math.sin(t * 4)
        P.line([(240, 470), (280, 470)], fill=(int(255 * glow), int(140 * glow), 40), w=8)
        for j in range(3): P.line([(110 + j * 20, 600), (180 + j * 60, 690)], fill=METAL, w=5)
        P.rect(520, 220, 960, 720, fill=FILL2, outline=YEL, w=6, r=16); P.text(740, 270, "SOFTWARE", 44, fill=YEL)
        code = ["LOAD A", "ADD  B", "JUMP 4", "STORE C", "PRINT"]
        n = min(5, 1 + int(t / 0.35))
        for j, ln in enumerate(code[:n]): P.text(580, 350 + j * 70, ln, 40, fill=GREEN, anchor="lm")
        if lab: P.text(500, 840, lab, 54, fill=YEL)
        return {"hard": (20, 180, 500, 760), "soft": (500, 180, 980, 760), "both": (20, 140, 980, 900)}
    if mode == "paper":
        P.rect(150, 140, 850, 860, fill=(228, 228, 215), outline=METAL, w=6)
        P.text(500, 200, "MATH MONTHLY", 46, fill=DARK); P.text(500, 250, "JANUARY 1958", 36, fill=(70, 70, 70))
        for j in range(12):
            y = 320 + j * 42
            if j == 6:
                P.line([(200, y), (380, y)], fill=(90, 90, 90), w=6)
                P.text(500, y, "software", 44, fill=(200, 30, 30))
                if t > 0.6: P.rect(390, y - 34, 610, y + 34, fill=None, outline=RED, w=5, r=30)
                P.line([(620, y), (800, y)], fill=(90, 90, 90), w=6)
            else:
                P.line([(200, y), (800 - (j * 70) % 220, y)], fill=(90, 90, 90), w=6)
        if lab: P.text(500, 930, lab, 54, fill=YEL)
        return {"page": (100, 120, 900, 900), "word": (300, 480, 700, 730)}
    # fft
    pts = []
    for i in range(80):
        x = 80 + i * 10.5; u = i / 80 * 6 * math.pi + t * 2
        pts.append((x, 360 + 60 * math.sin(u) + 35 * math.sin(3 * u + 1) + 20 * math.sin(7 * u)))
    P.line(pts, fill=CY, w=6)
    _arrow(P, 500, 460, 500, 560, YEL, w=8)
    for i, h in enumerate([200, 40, 130, 30, 20, 80, 15]):
        x = 170 + i * 105; g = min(1, t / 1.2)
        P.rect(x, 860 - h * g * 1.2, x + 70, 860, fill=FILL2, outline=GREEN, w=5)
    if lab: P.text(500, 150, lab, 54, fill=YEL)
    return {"wave": (50, 110, 950, 490), "bars": (100, 560, 900, 900), "both": (40, 140, 960, 900)}

def y2k_clock(P, t, sc):
    """The Y2K bug. mode flip (year odometer 1999 -> 00 read as 1900), card (date field DD MM YY, YY saved), math (age = 00 - 65 = -65),
    money (stacks of cash, amount), site (web page showing JAN 1, 19100), sat (spy satellite + ground dish, data lost), fixed (checklist of systems).
    label; parts digits/year/century (flip), card/field (card), sum/answer (math), stack/amount (money), window/date (site), sat/dish/both (sat), list (fixed)."""
    mode = sc.get("mode", "flip"); lab = sc.get("label")
    if mode == "flip":
        P.rect(90, 220, 910, 560, fill=FILL, outline=METAL, w=6, r=24)
        flipped = t > 1.0
        digs = ["1", "9", "0", "0"] if flipped else ["1", "9", "9", "9"]
        if flipped and t < 1.6: digs = ["1", "9", "?", "?"]
        for i, d in enumerate(digs):
            x = 140 + i * 190
            col = (RED if flipped and i < 2 else YEL) if flipped else GREEN
            P.rect(x, 260, x + 160, 520, fill=DARK, outline=col, w=6, r=14)
            P.line([(x, 390), (x + 160, 390)], fill=FILL2, w=4)
            P.text(x + 80, 392, d, 190, fill=col)
        if flipped and t > 1.6:
            P.text(500, 660, "COMPUTER THINKS: 1900", 50, fill=RED)
        P.text(500, 860, lab or "DEC 31, 1999 -> JAN 1", 50, fill=YEL)
        return {"digits": (80, 180, 920, 720), "year": (480, 220, 920, 560), "century": (90, 220, 520, 560)}
    if mode == "card":
        P.rect(70, 230, 930, 690, fill=(230, 215, 170), outline=YEL, w=5, r=10)
        P.poly([(70, 230), (130, 230), (70, 290)], fill=DARK, outline=None)
        for r in range(9):
            for c in range(28):
                if (r * 7 + c * 13) % 5 == 0:
                    P.rect(110 + c * 29, 300 + r * 40, 122 + c * 29, 322 + r * 40, fill=(40, 40, 40), outline=None)
        fields = [("DD", 150), ("MM", 390), ("YY", 630)]
        for i, (nm, x) in enumerate(fields):
            hl = nm == "YY" and blink(t, 1.2)
            P.rect(x, 600, x + 220, 670, fill=DARK, outline=RED if nm == "YY" else GREEN, w=6 if nm == "YY" else 4, r=8)
            P.text(x + 110, 636, nm if not (nm == "YY" and hl) else "99", 46, fill=RED if nm == "YY" else GREEN)
        P.text(500, 820, lab or "ONLY 2 DIGITS", 56, fill=YEL)
        return {"card": (40, 180, 960, 900), "field": (250, 540, 930, 880)}
    if mode == "math":
        rows = [("BORN", "65"), ("NOW", "00")]
        for i, (a, b) in enumerate(rows):
            y = 270 + i * 150
            P.text(330, y, a, 70, fill=METAL); P.rect(520, y - 60, 760, y + 60, fill=DARK, outline=GREEN, w=5, r=10)
            P.text(640, y, b, 90, fill=GREEN)
        if t > 0.8:
            P.line([(200, 500), (800, 500)], fill=METAL, w=6)
            P.text(500, 610, "AGE = -65", 110, fill=RED)
        P.text(500, 850, lab or "OOPS", 56, fill=YEL)
        return {"sum": (150, 150, 850, 900), "answer": (150, 480, 850, 740)}
    if mode == "money":
        n = min(6, 1 + int(t / 0.35))
        for s in range(n):
            x = 150 + (s % 3) * 250; base = 640 if s < 3 else 430
            for k in range(5):
                y = base - k * 26
                P.rect(x, y, x + 200, y + 40, fill=(30, 110, 60), outline=GREEN, w=3, r=4)
            P.circle(x + 100, base - 104 + 20, 18, fill=None, outline=(150, 230, 170), w=3)
            P.text(x + 100, base - 84, "$", 30, fill=(150, 230, 170))
        P.text(500, 820, sc.get("amount", "$100 BILLION"), 80, fill=YEL)
        if lab: P.text(500, 920, lab, 46, fill=CY)
        return {"stack": (100, 260, 900, 720), "amount": (80, 720, 920, 960)}
    if mode == "site":
        P.rect(70, 170, 930, 760, fill=FILL, outline=CY, w=6, r=14)
        P.rect(70, 170, 930, 240, fill=FILL2, outline=CY, w=6, r=14)
        for i, c in enumerate([RED, YEL, GREEN]): P.circle(115 + i * 40, 205, 12, fill=c, outline=None)
        P.text(500, 320, "MILLENNIUM COUNTDOWN", 40, fill=WHITE)
        P.text(500, 400, "TODAY IS:", 40, fill=METAL)
        P.rect(140, 450, 860, 600, fill=DARK, outline=RED, w=6, r=10)
        P.text(500, 525, "JAN 1, 19100", 84, fill=RED if blink(t, 1.5) else YEL)
        P.text(500, 690, "US NAVAL OBSERVATORY", 34, fill=METAL)
        P.text(500, 870, lab or "FOR 45 MINUTES", 54, fill=YEL)
        return {"window": (40, 130, 960, 960), "date": (120, 420, 880, 630)}
    if mode == "sat":
        sx, sy = 300 + 40 * math.sin(t), 300
        P.rect(sx - 60, sy - 50, sx + 60, sy + 50, fill=FILL2, outline=METAL, w=5, r=8)
        for d in (-1, 1):
            P.rect(sx + d * 70 - (130 if d < 0 else 0), sy - 35, sx + d * 70 + (130 if d > 0 else 0), sy + 35, fill=(20, 50, 90), outline=CY, w=4)
            for k in range(1, 4): P.line([(sx + d * (70 + k * 32), sy - 35), (sx + d * (70 + k * 32), sy + 35)], fill=CY, w=2)
        P.line([(700, 720), (700, 610)], fill=METAL, w=8)
        P.poly([(600, 560), (800, 560), (760, 620), (640, 620)], fill=FILL2, outline=GREEN, w=5)
        P.rect(560, 720, 840, 760, fill=FILL2, outline=METAL, w=4)
        lost = t > 0.8
        for k in range(6):
            f = ((t * 1.5 + k / 6) % 1)
            x = sx + (700 - sx) * f; y = sy + 60 + (560 - sy - 60) * f
            if not lost or f < 0.4: P.circle(x, y, 8, fill=CY if not lost else RED, outline=None)
        if lost:
            P.line([(560, 400), (680, 500)], fill=RED, w=14); P.line([(680, 400), (560, 500)], fill=RED, w=14)
        P.text(500, 870, lab or "DATA LOST", 56, fill=YEL)
        return {"sat": (130, 180, 500, 430), "dish": (520, 360, 880, 800), "both": (60, 140, 940, 940)}
    if mode == "fixed":
        items = sc.get("items", ["BANKS", "POWER GRIDS", "AIRLINES", "PHONES", "HOSPITALS"])
        for i, it in enumerate(items):
            y = 220 + i * 120
            P.rect(170, y - 40, 250, y + 40, fill=DARK, outline=GREEN, w=5, r=8)
            if t > 0.3 + i * 0.35:
                P.line([(185, y), (205, y + 25), (240, y - 30)], fill=GREEN, w=10)
            P.text(300, y, it, 60, fill=WHITE, anchor="lm")
        P.text(500, 220 + len(items) * 120 + 40, lab or "FIXED IN TIME", 56, fill=YEL)
        return {"list": (120, 140, 900, 260 + len(items) * 120 + 80)}
    return {}

def _apple(P, cx, cy, r, col, sticker=None):
    P.circle(cx - r * 0.42, cy, r * 0.82, fill=col, outline=None)
    P.circle(cx + r * 0.42, cy, r * 0.82, fill=col, outline=None)
    P.circle(cx, cy + r * 0.25, r * 0.85, fill=col, outline=None)
    P.circle(cx - r * 0.35, cy - r * 0.25, r * 0.22, fill=(255, 150, 150), outline=None)
    P.line([(cx, cy - r * 0.7), (cx + r * 0.1, cy - r * 1.15)], fill=(120, 80, 40), w=12)
    P.poly([(cx + r * 0.08, cy - r * 0.95), (cx + r * 0.55, cy - r * 1.2), (cx + r * 0.25, cy - r * 0.85)], fill=(60, 170, 70), outline=GREEN, w=3)
    if sticker:
        P.rect(cx - r * 0.55, cy + r * 0.1, cx + r * 0.55, cy + r * 0.5, fill=WHITE, outline=YEL, w=4, r=20)
        P.text(cx, cy + r * 0.3, sticker, r * 0.17, fill=(30, 30, 30))

def mac_name(P, t, sc):
    """How the Macintosh got its name. mode apple (McIntosh apple with sticker), spell (McINTOSH -> MACINTOSH, changed letters lit; upto),
    stereo (hi-fi amplifier with blue meters, McINTOSH LAB), letter (letter dated NOV 16, 1982, DEAR MR. GOW), bicycle (bicycle with code name crossed out),
    mac (1984 compact Mac with smiling face), family (MacBook/iMac/Mac mini row). label; parts apple/sticker, old/new/both, amp/meters, letter/date,
    bike/word, mac/screen, row."""
    mode = sc.get("mode", "apple"); lab = sc.get("label")
    if mode == "apple":
        _apple(P, 500, 470, 300, (200, 30, 40), sc.get("sticker", "McINTOSH"))
        P.text(500, 900, lab or "JEF'S FAVORITE", 56, fill=YEL)
        return {"apple": (130, 70, 870, 860), "sticker": (180, 300, 820, 820)}
    if mode == "spell":
        old, new = "McINTOSH", "MACINTOSH"
        P.text(500, 300, old, 110, fill=RED if t > 0.8 else GREEN)
        if t > 0.8: P.line([(170, 300), (830, 300)], fill=RED, w=10)
        if t > 1.2:
            P.text(500, 520, new, 110, fill=YEL)
            P.rect(185, 440, 345, 600, fill=None, outline=CY, w=6, r=12)
        P.text(500, 800, lab or "SPELLED ON PURPOSE", 54, fill=CY)
        return {"old": (120, 180, 880, 400), "new": (80, 420, 920, 640), "both": (60, 160, 940, 880)}
    if mode == "stereo":
        P.rect(60, 280, 940, 700, fill=(10, 10, 14), outline=METAL, w=6, r=16)
        P.rect(90, 310, 910, 330, fill=(40, 40, 50), outline=None)
        for i, x in enumerate([290, 710]):
            P.rect(x - 170, 360, x + 170, 560, fill=(20, 60, 160), outline=CY, w=5, r=10)
            P.text(x, 400, "WATTS", 26, fill=WHITE)
            a = math.pi * (0.8 - 0.6 * (0.5 + 0.5 * math.sin(t * 3 + i)))
            P.line([(x, 545), (x + 140 * math.cos(a), 545 - 140 * math.sin(a))], fill=WHITE, w=4)
        P.text(500, 620, "McINTOSH", 54, fill=(120, 220, 255))
        for x in (150, 850): P.circle(x, 640, 34, fill=(40, 40, 50), outline=METAL, w=4)
        P.text(500, 860, lab or "HIGH-END AUDIO", 56, fill=YEL)
        return {"amp": (40, 240, 960, 740), "meters": (100, 340, 900, 580)}
    if mode == "letter":
        P.rect(180, 110, 820, 860, fill=(235, 230, 215), outline=YEL, w=5, r=6)
        _apple(P, 260, 190, 40, (200, 30, 40))
        P.text(760, 190, sc.get("date", "NOV 16, 1982"), 30, fill=(40, 40, 40), anchor="rm")
        P.text(240, 290, "DEAR MR. GOW,", 36, fill=(30, 30, 30), anchor="lm")
        n = min(8, int(t * 4) + 1)
        for j in range(n):
            P.rect(240, 350 + j * 48, 760 - (j * 90) % 200, 366 + j * 48, fill=(90, 90, 90), outline=None, r=6)
        P.text(240, 790, "- STEVE JOBS", 34, fill=(30, 30, 30), anchor="lm")
        if lab: P.text(500, 940, lab, 52, fill=YEL)
        return {"letter": (150, 80, 850, 900), "date": (180, 120, 820, 340)}
    if mode == "bicycle":
        for x in (300, 700):
            P.circle(x, 520, 150, fill=None, outline=CY, w=8)
            for k in range(8):
                a = t * 2 + k * math.pi / 4
                P.line([(x, 520), (x + 145 * math.cos(a), 520 + 145 * math.sin(a))], fill=(50, 120, 150), w=2)
        P.line([(300, 520), (440, 380), (640, 380), (700, 520)], fill=YEL, w=10)
        P.line([(440, 380), (500, 520), (640, 380)], fill=YEL, w=10)
        P.line([(500, 520), (300, 520)], fill=YEL, w=8)
        P.line([(420, 340), (480, 340)], fill=METAL, w=12); P.line([(640, 380), (620, 320), (680, 300)], fill=METAL, w=8)
        P.text(500, 180, "BICYCLE", 110, fill=WHITE)
        if t > 1.2: P.line([(170, 230), (830, 130)], fill=RED, w=14)
        P.text(500, 840, lab or "NEW CODE NAME?", 56, fill=YEL)
        return {"bike": (110, 270, 890, 700), "word": (120, 80, 880, 280)}
    if mode == "mac":
        P.rect(300, 120, 700, 760, fill=(225, 215, 190), outline=METAL, w=6, r=24)
        P.rect(345, 170, 655, 420, fill=(30, 34, 36), outline=(120, 120, 110), w=5, r=12)
        P.rect(365, 190, 635, 400, fill=(220, 225, 220), outline=None, r=6)
        # happy mac face
        P.rect(410, 215, 590, 380, fill=None, outline=(30, 30, 30), w=5, r=12)
        P.line([(460, 260), (460, 290)], fill=(30, 30, 30), w=6); P.line([(540, 260), (540, 290)], fill=(30, 30, 30), w=6)
        P.line([(500, 270), (485, 320), (505, 320)], fill=(30, 30, 30), w=4)
        P.line([(455, 340), (500, 355), (545, 340)], fill=(30, 30, 30), w=5)
        P.rect(470, 520, 640, 535, fill=(60, 60, 60), outline=None)
        _apple(P, 360, 520, 22, (200, 30, 40))
        P.rect(330, 760, 670, 790, fill=(200, 190, 165), outline=METAL, w=4, r=6)
        P.text(500, 880, lab or "MACINTOSH, 1984", 56, fill=YEL)
        return {"mac": (200, 90, 800, 940), "screen": (330, 150, 670, 440)}
    if mode == "family":
        items = [("MacBook", 230), ("iMac", 500), ("Mac mini", 770)]
        k = min(3, 1 + int(t / 0.6))
        for i, (nm, x) in enumerate(items[:k]):
            col = YEL if i == k - 1 else CY
            if nm == "iMac":
                P.rect(x - 120, 300, x + 120, 480, fill=DARK, outline=col, w=5, r=12)
                P.line([(x, 480), (x, 560)], fill=col, w=8); P.line([(x - 60, 560), (x + 60, 560)], fill=col, w=8)
            elif nm == "MacBook":
                P.rect(x - 120, 330, x + 120, 500, fill=DARK, outline=col, w=5, r=10)
                P.poly([(x - 150, 500), (x + 150, 500), (x + 170, 540), (x - 170, 540)], fill=FILL2, outline=col, w=5)
            else:
                P.rect(x - 110, 470, x + 110, 540, fill=FILL2, outline=col, w=5, r=16)
            P.text(x, 640, nm, 46, fill=col)
        P.text(500, 820, lab or "ALL FROM ONE APPLE", 52, fill=YEL)
        return {"row": (60, 220, 940, 900)}
    return {}

def _chomp(P, cx, cy, r, t, col=YEL, speed=6.0, dirn=0.0):
    m = 0.12 + 0.6 * abs(math.sin(t * speed))
    pts = [(cx, cy)]
    for k in range(41):
        a = dirn + m / 2 + (2 * math.pi - m) * k / 40
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    P.poly(pts, fill=col, outline=None, w=1)

def arcade_name(P, t, sc):
    """How Puck Man became Pac-Man. mode cabinet (arcade cabinet, marquee text; marquee), pizza (pizza with a slice gone),
    kuchi (square mouth sign rounding into a circle), paku (PAKU PAKU word with a chomper), vandal (big P with a chipped bowl -> looks like an F),
    rename (PUCK MAN crossed out -> PAC-MAN), record (trophy with label). label; parts cabinet/marquee/screen, pizza/slice, square/circle/both,
    word/chomp, letter/both, old/new/both, trophy/num."""
    mode = sc.get("mode", "cabinet"); lab = sc.get("label")
    if mode == "cabinet":
        P.poly([(300, 120), (700, 120), (720, 900), (280, 900)], fill=(20, 20, 60), outline=CY, w=6)
        P.rect(300, 130, 700, 240, fill=(40, 10, 10), outline=YEL, w=5, r=8)
        P.text(500, 185, sc.get("marquee", "PUCK MAN"), 62, fill=YEL)
        P.rect(330, 280, 670, 600, fill=DARK, outline=METAL, w=6, r=10)
        for k in range(7):
            x = 370 + k * 45
            if x > 400 + (t * 60) % 260: P.circle(x, 440, 7, fill=WHITE, outline=None)
        P.rect(345, 300, 655, 330, fill=None, outline=(60, 80, 255), w=4, r=6)
        P.rect(345, 550, 655, 580, fill=None, outline=(60, 80, 255), w=4, r=6)
        _chomp(P, 380 + (t * 60) % 260, 440, 30, t)
        P.rect(330, 630, 670, 720, fill=(30, 30, 80), outline=METAL, w=4, r=6)
        P.circle(430, 675, 22, fill=RED, outline=None); P.line([(430, 675), (430, 645)], fill=METAL, w=8)
        P.rect(470, 760, 530, 820, fill=DARK, outline=YEL, w=4, r=4)
        if lab: P.text(500, 960, lab, 52, fill=YEL)
        return {"cabinet": (200, 90, 800, 990), "marquee": (270, 110, 730, 260), "screen": (310, 260, 690, 620)}
    if mode == "pizza":
        P.circle(500, 470, 300, fill=(200, 120, 40), outline=YEL, w=8)
        P.circle(500, 470, 260, fill=(220, 60, 40), outline=None)
        for (x, y) in [(420, 360), (380, 520), (520, 600), (600, 380), (470, 470), (330, 420)]:
            P.circle(x, y, 26, fill=(150, 20, 30), outline=None)
        go = min(1.0, max(0.0, (t - 0.4) * 1.5))
        a0, a1 = -0.45, 0.45
        dx = 140 * go
        P.poly([(500, 470), (500 + 320 * math.cos(a0), 470 + 320 * math.sin(a0)), (500 + 320 * math.cos(a1), 470 + 320 * math.sin(a1))], fill=(0, 0, 0), outline=None)
        P.poly([(500 + dx, 470), (500 + dx + 300 * math.cos(a0), 470 + 300 * math.sin(a0)), (500 + dx + 300 * math.cos(a1), 470 + 300 * math.sin(a1))], fill=(220, 60, 40), outline=YEL, w=6)
        P.text(500, 880, lab or "ONE SLICE GONE", 56, fill=YEL)
        return {"pizza": (170, 140, 960, 800), "slice": (500, 300, 980, 640)}
    if mode == "kuchi":
        P.rect(140, 300, 420, 580, fill=None, outline=WHITE, w=22)
        P.text(280, 660, "KUCHI = MOUTH", 34, fill=CY)
        P.text(500, 440, ">", 90, fill=YEL)
        r = min(1.0, t / 1.2)
        P.rect(600, 300, 880, 580, fill=YEL if r > 0.9 else None, outline=YEL, w=22, r=140 * r)
        if r > 0.9:
            P.poly([(740, 440), (880, 370), (880, 510)], fill=(0, 0, 0), outline=None)
        P.text(500, 840, lab or "SQUARE, ROUNDED OFF", 52, fill=YEL)
        return {"square": (100, 260, 460, 700), "circle": (560, 260, 920, 620), "both": (80, 220, 940, 900)}
    if mode == "paku":
        P.text(500, 300, "PAKU", 150, fill=YEL)
        P.text(500, 470, "PAKU", 150, fill=YEL if blink(t, 2) else (160, 140, 40))
        _chomp(P, 500, 700, 110, t, speed=5)
        if lab: P.text(500, 900, lab, 52, fill=CY)
        return {"word": (150, 200, 850, 560), "chomp": (250, 380, 750, 860)}
    if mode == "vandal":
        P.line([(330, 200), (330, 760)], fill=YEL, w=70)
        chip = t > 1.0
        P.line([(330, 235), (560, 235)], fill=YEL, w=70)
        P.line([(330, 470), (540, 470)], fill=YEL, w=70)
        if not chip or blink(t, 1.5):
            P.line([(560, 235), (640, 300), (640, 400), (560, 470)], fill=YEL if not chip else (120, 100, 30), w=70)
        if chip:
            for k in range(5):
                P.rect(600 + k * 30, 560 + (k * 37) % 90 + t * 20 % 40, 620 + k * 30, 580 + (k * 37) % 90 + t * 20 % 40, fill=(120, 100, 30), outline=None)
            P.text(800, 420, "= F", 120, fill=RED)
        P.text(500, 900, lab or "CHIP OFF ONE PIECE", 52, fill=CY)
        return {"letter": (220, 140, 720, 820), "both": (180, 120, 960, 960)}
    if mode == "rename":
        P.text(500, 300, "PUCK MAN", 120, fill=RED if t > 0.8 else YEL)
        if t > 0.8: P.line([(170, 300), (830, 300)], fill=RED, w=12)
        if t > 1.2: P.text(500, 540, "PAC-MAN", 130, fill=YEL)
        P.text(500, 800, lab or "NEW NAME FOR AMERICA", 50, fill=CY)
        return {"old": (120, 200, 880, 400), "new": (100, 440, 900, 640), "both": (60, 160, 940, 880)}
    if mode == "record":
        P.poly([(330, 200), (670, 200), (640, 420), (360, 420)], fill=(200, 160, 40), outline=YEL, w=6)
        P.circle(500, 420, 90, fill=(200, 160, 40), outline=YEL, w=6)
        P.rect(470, 500, 530, 600, fill=(200, 160, 40), outline=YEL, w=5)
        P.rect(380, 600, 620, 660, fill=(120, 90, 30), outline=YEL, w=5, r=6)
        _chomp(P, 500, 320, 60, t, col=(255, 240, 150))
        P.text(500, 780, sc.get("num", "~293,000 MACHINES"), 58, fill=WHITE)
        P.text(500, 880, lab or "GUINNESS RECORD", 52, fill=YEL)
        return {"trophy": (150, 150, 850, 940), "num": (100, 720, 900, 940)}
    return {}

def hack_club(P, t, sc):
    """Where the word hacker came from. mode train (model railroad with wires underneath), minutes (club minutes page dated APRIL 5, 1955,
    highlighted line), dict (1959 dictionary entries HACK / HACKER), paper (Nov 20, 1963 newspaper, TELEPHONE HACKERS ACTIVE, with a phone),
    split (builder vs break-in, two sides). label, date; parts layout/train/wires, page/line, page/hack/hacker, paper/headline/phone, left/right/both."""
    mode = sc.get("mode", "train"); lab = sc.get("label")
    if mode == "train":
        P.rect(80, 260, 920, 520, fill=(20, 50, 30), outline=GREEN, w=6, r=10)
        P.rect(80, 520, 920, 560, fill=(70, 50, 30), outline=METAL, w=4)
        P.rect(170, 330, 830, 470, fill=None, outline=METAL, w=10, r=70)
        P.rect(170, 330, 830, 470, fill=None, outline=(90, 70, 50), w=3, r=70)
        x = 200 + (t * 140) % 560
        for k in range(3):
            P.rect(x - k * 70, 310, x - k * 70 + 60, 350, fill=(RED if k == 0 else CY), outline=WHITE, w=3, r=6)
        P.poly([(360, 300), (420, 230), (480, 300)], fill=(40, 90, 50), outline=GREEN, w=3)
        for k in range(9):
            c = [RED, YEL, CY, GREEN][k % 4]
            y0 = 580 + (k % 3) * 40
            P.line([(120 + k * 90, 560), (150 + k * 90, y0 + 60), (110 + k * 90 + 60, 760), (200 + k * 80, 800)], fill=c, w=5)
        for k in range(6):
            P.rect(150 + k * 120, 810, 230 + k * 120, 870, fill=FILL2, outline=YEL if blink(t, 2, k * 0.2) else METAL, w=4, r=4)
        P.text(500, 160, lab or "MIT MODEL RAILROAD CLUB", 46, fill=YEL)
        return {"layout": (60, 100, 940, 600), "train": (150, 260, 850, 520), "wires": (80, 540, 920, 900)}
    if mode == "minutes":
        P.rect(170, 100, 830, 900, fill=(235, 230, 215), outline=YEL, w=5, r=6)
        P.text(500, 170, "MINUTES", 50, fill=(30, 30, 30))
        P.text(500, 230, sc.get("date", "APRIL 5, 1955"), 38, fill=(160, 30, 30))
        for j in range(3): P.rect(230, 300 + j * 45, 770 - j * 60, 316 + j * 45, fill=(120, 120, 120), outline=None, r=6)
        hl = t > 0.6
        P.rect(210, 450, 790, 640, fill=(255, 240, 120) if hl else None, outline=None, r=8)
        for i, ln in enumerate(["...ANYONE WORKING", "OR HACKING ON THE", "ELECTRICAL SYSTEM..."]):
            P.text(500, 490 + i * 55, ln, 36, fill=(30, 30, 30))
        for j in range(3): P.rect(230, 690 + j * 45, 770 - j * 80, 706 + j * 45, fill=(120, 120, 120), outline=None, r=6)
        if lab: P.text(500, 960, lab, 50, fill=YEL)
        return {"page": (140, 80, 860, 930), "line": (170, 260, 830, 700)}
    if mode == "dict":
        P.rect(120, 110, 880, 890, fill=(235, 230, 215), outline=YEL, w=5, r=6)
        P.text(500, 180, "TMRC DICTIONARY, 1959", 38, fill=(30, 30, 30))
        P.text(180, 290, "HACK:", 56, fill=(160, 30, 30), anchor="lm")
        for i, ln in enumerate(["AN ARTICLE OR", "PROJECT WITHOUT", "CONSTRUCTIVE END"]):
            P.text(180, 370 + i * 52, ln, 40, fill=(30, 30, 30), anchor="lm")
        if t > 0.8:
            P.text(180, 600, "HACKER:", 56, fill=(160, 30, 30), anchor="lm")
            for i, ln in enumerate(["ONE WHO HACKS,", "OR MAKES THEM"]):
                P.text(180, 680 + i * 52, ln, 40, fill=(30, 30, 30), anchor="lm")
        if lab: P.text(500, 960, lab, 50, fill=YEL)
        return {"page": (90, 80, 910, 920), "hack": (140, 240, 880, 540), "hacker": (140, 560, 880, 800)}
    if mode == "paper":
        P.rect(110, 120, 890, 880, fill=(225, 222, 210), outline=METAL, w=5, r=4)
        P.text(500, 180, "THE TECH", 60, fill=(30, 30, 30))
        P.text(500, 235, sc.get("date", "NOV 20, 1963"), 30, fill=(90, 90, 90))
        P.line([(140, 265), (860, 265)], fill=(30, 30, 30), w=4)
        P.text(500, 330, "TELEPHONE", 72, fill=(160, 30, 30))
        P.text(500, 410, "HACKERS ACTIVE", 66, fill=(160, 30, 30))
        for j in range(6): P.rect(150, 480 + j * 40, 480 - (j % 3) * 30, 494 + j * 40, fill=(130, 130, 130), outline=None, r=5)
        P.rect(560, 500, 840, 760, fill=(30, 30, 30), outline=None, r=12)
        P.rect(590, 520, 810, 560, fill=(60, 60, 60), outline=None, r=20)
        P.circle(700, 660, 70, fill=(60, 60, 60), outline=WHITE if blink(t, 3) else METAL, w=4)
        if lab: P.text(500, 960, lab, 50, fill=YEL)
        return {"paper": (80, 90, 920, 910), "headline": (120, 270, 880, 460), "phone": (110, 280, 890, 820)}
    if mode == "split":
        P.rect(60, 200, 480, 760, fill=(10, 40, 25), outline=GREEN, w=6, r=16)
        P.rect(520, 200, 940, 760, fill=(50, 10, 10), outline=RED, w=6, r=16)
        P.text(270, 270, "BUILDER", 50, fill=GREEN)
        P.text(730, 270, "BREAK-IN", 50, fill=RED)
        # wrench
        P.line([(170, 600), (330, 420)], fill=METAL, w=26); P.circle(345, 400, 50, fill=METAL, outline=None); P.circle(360, 385, 22, fill=(10, 40, 25), outline=None)
        # lock
        P.rect(640, 460, 820, 640, fill=(120, 30, 30), outline=RED, w=5, r=12)
        P.rect(670, 360, 790, 480, fill=None, outline=METAL, w=18, r=60)
        if blink(t, 1.5): P.circle(730, 540, 22, fill=DARK, outline=None)
        P.text(500, 880, lab or "SAME WORD", 56, fill=YEL)
        return {"left": (40, 180, 500, 780), "right": (500, 180, 960, 780), "both": (30, 150, 970, 940)}
    return {}

def go_board(P, t, sc):
    """Why Atari is called Atari. mode board (Go board, white stone almost surrounded, blinking last liberty), word (ATARI = CHECK),
    names (SYZYGY crossed out TAKEN, then SENTE / ATARI / HANNE list with ATARI picked; all: true shows it finished; title), pong (Pong screen, paddles and ball),
    coins (coin box overflowing with quarters). label; parts board/stone, word/check, old/list/pick, screen/ball, box/coins."""
    mode = sc.get("mode", "board"); lab = sc.get("label")
    if mode == "board":
        P.rect(150, 150, 850, 850, fill=(150, 105, 50), outline=YEL, w=6, r=8)
        for i in range(7):
            P.line([(200 + i * 100, 200), (200 + i * 100, 800)], fill=(40, 25, 10), w=3)
            P.line([(200, 200 + i * 100), (800, 200 + i * 100)], fill=(40, 25, 10), w=3)
        P.circle(500, 500, 44, fill=WHITE, outline=METAL, w=3)
        for (x, y) in [(400, 500), (500, 400), (500, 600)]:
            P.circle(x, y, 44, fill=(20, 20, 20), outline=METAL, w=3)
        if blink(t, 2): P.circle(600, 500, 46, fill=None, outline=RED, w=8)
        if t > 1.2: P.circle(600, 500, 44, fill=(20, 20, 20), outline=METAL, w=3)
        P.text(500, 940, lab or "ONE MOVE FROM CAPTURE", 50, fill=YEL)
        return {"board": (100, 100, 900, 1000), "stone": (320, 320, 700, 680)}
    if mode == "word":
        P.text(500, 330, "ATARI", 190, fill=YEL)
        if t > 0.7:
            P.text(500, 540, "=", 110, fill=WHITE)
            P.text(500, 720, "CHECK", 150, fill=RED if blink(t, 2) else (180, 60, 60))
        if lab: P.text(500, 900, lab, 50, fill=CY)
        return {"word": (100, 180, 900, 480), "check": (100, 450, 900, 960)}
    if mode == "names":
        if sc.get("all"): t = max(t, 2.0)
        P.rect(130, 110, 870, 900, fill=(235, 230, 215), outline=YEL, w=5, r=6)
        P.text(500, 180, sc.get("title", "COMPANY NAME"), 46, fill=(30, 30, 30))
        P.text(500, 290, "SYZYGY", 90, fill=(160, 30, 30))
        P.line([(230, 290), (770, 290)], fill=RED, w=12)
        P.text(500, 380, "TAKEN", 50, fill=RED)
        for i, nm in enumerate(["SENTE", "ATARI", "HANNE"]):
            if t > 0.5 + i * 0.3: P.text(500, 520 + i * 110, nm, 76, fill=(30, 30, 30))
        if t > 1.6: P.rect(300, 580, 700, 680, fill=None, outline=RED, w=8, r=40)
        if lab: P.text(500, 960, lab, 50, fill=YEL)
        return {"old": (150, 200, 850, 430), "list": (150, 440, 850, 880), "pick": (260, 540, 740, 720)}
    if mode == "pong":
        P.rect(150, 170, 850, 770, fill=DARK, outline=METAL, w=8, r=16)
        for k in range(10): P.rect(495, 200 + k * 56, 505, 230 + k * 56, fill=WHITE, outline=None)
        y1 = 470 + 150 * math.sin(t * 2.2); y2 = 470 + 150 * math.sin(t * 2.2 + 1.3)
        P.rect(200, y1 - 50, 222, y1 + 50, fill=WHITE, outline=None)
        P.rect(778, y2 - 50, 800, y2 + 50, fill=WHITE, outline=None)
        ph = (t * 0.9) % 2; bx = 230 + 540 * (ph if ph < 1 else 2 - ph)
        P.rect(bx - 12, 470 + 200 * math.sin(t * 3) - 12, bx + 12, 470 + 200 * math.sin(t * 3) + 12, fill=WHITE, outline=None)
        P.text(400, 250, "3", 70, fill=WHITE); P.text(600, 250, "2", 70, fill=WHITE)
        P.text(500, 880, lab or "PONG, 1972", 56, fill=YEL)
        return {"screen": (120, 140, 880, 960), "ball": (300, 250, 700, 700)}
    if mode == "coins":
        P.rect(300, 300, 700, 700, fill=(40, 40, 50), outline=METAL, w=8, r=10)
        P.rect(440, 330, 560, 350, fill=DARK, outline=None)
        n = min(14, int(t * 8))
        for k in range(n):
            x = 330 + (k * 73) % 340; y = 690 - (k // 5) * 30 + (k % 3) * 6
            P.circle(x, y, 30, fill=(200, 200, 210), outline=METAL, w=3)
        for k in range(3):
            yy = 760 + ((t * 300 + k * 120) % 200)
            P.circle(380 + k * 120, yy, 28, fill=(200, 200, 210), outline=METAL, w=3)
        P.text(500, 220, lab or "JAMMED WITH QUARTERS", 50, fill=YEL)
        return {"box": (230, 150, 770, 760), "coins": (260, 560, 740, 1000)}
    return {}

def hanafuda(P, t, sc):
    """Nintendo began as a card maker. mode card (flower card: red sun, hills, pine), shop (old Kyoto shop front, sign, year), name (NIN TEN DO
    tiles + meaning with ?), ventures (taxi, hotel, rice bowl, each crossed out in turn), hand (Ultra Hand scissor arm grabbing a ball),
    timeline (cards -> toy -> console). label, sign, year; parts card/sun, shop/sign, tiles/meaning, taxi/hotel/rice/all, hand/grip, row."""
    mode = sc.get("mode", "card"); lab = sc.get("label")
    if mode == "card":
        sw = 6 * math.sin(t * 1.5)
        P.rect(300 + sw, 140, 700 + sw, 800, fill=(240, 235, 220), outline=YEL, w=6, r=14)
        P.circle(500 + sw, 380, 120, fill=(210, 40, 40), outline=None)
        P.poly([(310 + sw, 620), (420 + sw, 480), (520 + sw, 600), (620 + sw, 500), (690 + sw, 620), (690 + sw, 790), (310 + sw, 790)], fill=(40, 40, 40), outline=None)
        for (x, y) in [(380, 560), (450, 600), (600, 580)]:
            P.circle(x + sw, y, 30, fill=(40, 120, 60), outline=None)
        P.rect(330 + sw, 170, 380 + sw, 330, fill=(200, 60, 60), outline=None, r=6)
        P.text(500, 900, lab or "HANAFUDA, FLOWER CARDS", 50, fill=YEL)
        return {"card": (230, 100, 770, 960), "sun": (340, 220, 660, 540)}
    if mode == "shop":
        P.poly([(120, 330), (500, 160), (880, 330)], fill=(60, 40, 30), outline=METAL, w=5)
        P.rect(170, 330, 830, 800, fill=(110, 75, 45), outline=METAL, w=5)
        P.rect(300, 360, 700, 450, fill=(240, 235, 220), outline=YEL, w=5, r=4)
        P.text(500, 405, sc.get("sign", "NINTENDO"), 56, fill=(160, 30, 30))
        for k in range(4): P.rect(210 + k * 155, 500, 330 + k * 155, 780, fill=(70, 45, 25), outline=(150, 110, 70), w=4)
        for k in range(3): P.rect(250 + k * 160, 640, 310 + k * 160, 720, fill=(240, 235, 220), outline=RED if blink(t, 2, k * 0.3) else METAL, w=3, r=4)
        P.text(500, 900, lab or sc.get("year", "KYOTO, 1889"), 56, fill=YEL)
        return {"shop": (80, 120, 920, 960), "sign": (260, 320, 740, 490)}
    if mode == "name":
        for i, s in enumerate(["NIN", "TEN", "DO"]):
            P.rect(130 + i * 260, 220, 350 + i * 260, 440, fill=FILL2, outline=YEL, w=6, r=12)
            P.text(240 + i * 260, 330, s, 76, fill=YEL)
        if t > 0.6:
            P.text(500, 560, "LEAVE LUCK", 70, fill=WHITE)
            P.text(500, 650, "TO HEAVEN?", 70, fill=WHITE)
        if t > 1.2: P.text(500, 790, "?", 120, fill=RED if blink(t, 2) else (160, 60, 60))
        if lab: P.text(500, 920, lab, 50, fill=CY)
        return {"tiles": (100, 180, 900, 480), "meaning": (100, 480, 900, 880)}
    if mode == "ventures":
        # taxi
        P.rect(70, 420, 330, 560, fill=(220, 180, 40), outline=YEL, w=4, r=20)
        P.rect(120, 360, 280, 430, fill=(220, 180, 40), outline=YEL, w=4, r=12)
        P.rect(170, 330, 230, 360, fill=WHITE, outline=None, r=4)
        P.circle(130, 570, 32, fill=DARK, outline=METAL, w=4); P.circle(270, 570, 32, fill=DARK, outline=METAL, w=4)
        P.text(200, 680, "TAXIS", 44, fill=WHITE)
        # hotel
        P.rect(390, 260, 610, 600, fill=(60, 40, 80), outline=(255, 120, 200), w=5)
        for r in range(3):
            for c in range(3): P.rect(410 + c * 70, 290 + r * 90, 450 + c * 70, 340 + r * 90, fill=(255, 220, 120) if blink(t, 1, r + c) else DARK, outline=None)
        P.text(500, 680, "HOTELS", 44, fill=WHITE)
        # rice
        P.circle(800, 480, 120, fill=None, outline=None)
        P.poly([(680, 470), (920, 470), (880, 580), (720, 580)], fill=(200, 60, 60), outline=WHITE, w=4)
        P.circle(800, 470, 110, fill=None, outline=None)
        for k in range(9): P.circle(710 + k * 25, 450 - (k % 3) * 15, 22, fill=WHITE, outline=None)
        P.text(800, 680, "RICE", 44, fill=WHITE)
        for i, x in enumerate([200, 500, 800]):
            if t > 0.6 + i * 0.4:
                P.line([(x - 110, 320), (x + 110, 620)], fill=RED, w=14); P.line([(x + 110, 320), (x - 110, 620)], fill=RED, w=14)
        P.text(500, 860, lab or "ALL FLOPPED", 56, fill=YEL)
        return {"taxi": (40, 280, 360, 740), "hotel": (360, 220, 640, 740), "rice": (640, 300, 960, 740), "all": (20, 200, 980, 960)}
    if mode == "hand":
        ext = 0.5 + 0.5 * math.sin(t * 1.6)
        n = 4; seg = 60 + 40 * ext; x = 160
        P.rect(100, 440, 170, 560, fill=(220, 220, 230), outline=METAL, w=4, r=10)
        for k in range(n):
            P.line([(x, 470), (x + seg, 530)], fill=(240, 240, 250), w=14)
            P.line([(x, 530), (x + seg, 470)], fill=(240, 240, 250), w=14)
            x += seg
        P.line([(x, 470), (x + 60, 440)], fill=(240, 240, 250), w=14); P.line([(x, 530), (x + 60, 560)], fill=(240, 240, 250), w=14)
        P.circle(x + 110, 500, 50, fill=RED, outline=WHITE, w=4)
        P.text(500, 760, lab or "ULTRA HAND, 1966", 58, fill=YEL)
        return {"hand": (60, 300, 960, 860), "grip": (max(300, x - 160), 360, min(980, x + 200), 640)}
    if mode == "timeline":
        P.rect(80, 380, 260, 600, fill=(240, 235, 220), outline=YEL, w=5, r=10)
        P.circle(170, 450, 40, fill=(210, 40, 40), outline=None)
        P.text(170, 660, "1889", 44, fill=WHITE)
        P.text(310, 490, ">", 70, fill=CY)
        P.line([(370, 500), (430, 460), (490, 540), (550, 460), (610, 500)], fill=WHITE, w=12)
        P.text(490, 660, "1966", 44, fill=WHITE)
        P.text(660, 490, ">", 70, fill=CY)
        P.rect(720, 400, 940, 560, fill=FILL2, outline=YEL if blink(t, 2) else CY, w=5, r=20)
        P.circle(770, 480, 18, fill=CY, outline=None); P.circle(890, 480, 18, fill=RED, outline=None)
        P.text(830, 660, "TODAY", 44, fill=WHITE)
        P.text(500, 820, lab or "CARDS > TOYS > GAMES", 52, fill=YEL)
        return {"row": (40, 300, 960, 900)}
    return {}

def _star(P, x, y, r, fill=YEL, outline=None, rot=0.0):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + rot + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    P.poly(pts, fill=fill, outline=outline, w=3)

def sony_name(P, t, sc):
    """Where the name Sony came from. mode word (big SONY), shop (bomb-damaged department store with a radio repair sign),
    rice (failed rice cooker, burnt/raw), longname (TOKYO TSUSHIN KOGYO; short: TOTSUKO?), taken (TTK and TOKYO TELETECH crossed out),
    split (SONUS + SONNY), merge (SONNY loses an N -> SONY), radio (TR-55 pocket radio). label;
    parts word, shop/sign, pot/rice, name/short, left/right/both, sonus/sonny/both, word/extra, radio/logo."""
    mode = sc.get("mode", "word"); lab = sc.get("label")
    if mode == "word":
        g = 1 + 0.03 * math.sin(t * 2)
        P.rect(160, 330, 840, 620, fill=FILL2, outline=CY, w=8, r=24)
        P.text(500, 475, "SONY", int(190 * g), fill=WHITE)
        P.text(500, 760, lab or "LATIN + SLANG", 60, fill=YEL)
        return {"word": (120, 280, 880, 840)}
    if mode == "shop":
        P.rect(150, 220, 850, 820, fill=(40, 40, 46), outline=METAL, w=6)
        P.line([(150, 220), (260, 160), (380, 230), (470, 150), (600, 240), (720, 170), (850, 220)], fill=METAL, w=6)
        for r in range(3):
            for c in range(4):
                x0, y0 = 200 + c * 160, 270 + r * 120
                P.rect(x0, y0, x0 + 100, y0 + 70, fill=DARK if (r + c) % 3 else (255, 220, 120), outline=METAL, w=3)
        P.line([(560, 260), (600, 380), (570, 460), (620, 560)], fill=DARK, w=6)
        P.rect(300, 640, 700, 720, fill=(240, 235, 220), outline=YEL, w=5, r=6)
        P.text(500, 680, sc.get("sign", "RADIO REPAIR"), 46, fill=(160, 30, 30))
        P.rect(440, 740, 560, 820, fill=(110, 75, 45), outline=METAL, w=3)
        P.text(500, 900, lab or "TOKYO, 1945", 56, fill=YEL)
        return {"shop": (100, 130, 900, 960), "sign": (260, 600, 740, 840)}
    if mode == "rice":
        for k in range(3):
            y = 260 - ((t * 60 + k * 50) % 150)
            P.line([(420 + k * 80, y + 60), (440 + k * 80, y + 30), (420 + k * 80, y)], fill=(200, 200, 210), w=6)
        P.rect(300, 330, 700, 370, fill=(200, 200, 210), outline=METAL, w=4, r=14)
        P.rect(320, 370, 680, 650, fill=(180, 180, 190), outline=METAL, w=6, r=30)
        P.circle(500, 330, 28, fill=DARK, outline=METAL, w=4)
        P.rect(200, 680, 480, 780, fill=(60, 30, 20), outline=RED, w=4, r=40)
        P.text(340, 730, "BURNT", 44, fill=RED)
        P.rect(520, 680, 800, 780, fill=WHITE, outline=CY, w=4, r=40)
        P.text(660, 730, "RAW", 44, fill=DARK)
        if t > 0.8:
            P.line([(300, 350), (700, 650)], fill=RED, w=16); P.line([(700, 350), (300, 650)], fill=RED, w=16)
        P.text(500, 880, lab or "FIRST PRODUCT FLOPPED", 50, fill=YEL)
        return {"pot": (240, 160, 760, 700), "rice": (180, 640, 820, 940)}
    if mode == "longname":
        if not sc.get("short"):
            for i, s in enumerate(["TOKYO", "TSUSHIN", "KOGYO"]):
                P.text(500, 230 + i * 130, s, 110, fill=WHITE)
        else:
            P.text(500, 330, "TOKYO TSUSHIN KOGYO", 50, fill=METAL)
            P.text(500, 480, "SHORT:", 60, fill=WHITE)
        if sc.get("short"):
            P.rect(230, 620, 770, 760, fill=FILL2, outline=RED if blink(t, 2) else YEL, w=6, r=18)
            P.text(500, 690, "TOTSUKO?", 84, fill=YEL)
        P.text(500, 880, lab or "SAY IT FAST", 56, fill=CY)
        return {"name": (80, 140, 920, 520), "short": (200, 580, 800, 940)}
    if mode == "taken":
        for i, (s, who, sz) in enumerate([("TTK", "A RAILWAY", 110), ("TELETECH", "U.S. COMPANY", 64)]):
            x = 270 + i * 460
            P.rect(x - 200, 330, x + 200, 530, fill=FILL2, outline=CY, w=6, r=18)
            P.text(x, 430, s, sz, fill=WHITE)
            P.text(x, 600, who, 42, fill=METAL)
            if t > 0.6 + i * 0.6:
                P.line([(x - 190, 340), (x + 190, 520)], fill=RED, w=14)
                P.text(x, 680, "TAKEN", 56, fill=RED)
        P.text(500, 860, lab or "NAMES ALREADY USED", 54, fill=YEL)
        return {"left": (40, 280, 500, 740), "right": (500, 280, 960, 740), "both": (30, 260, 970, 920)}
    if mode == "split":
        for i, (w, m1, m2, col) in enumerate([("SONUS", "LATIN:", "SOUND", CY), ("SONNY", "SLANG:", "YOUNG BOY", YEL)]):
            x = 270 + i * 460
            P.rect(x - 190, 300, x + 190, 480, fill=FILL2, outline=col, w=6, r=18)
            P.text(x, 390, w, 84, fill=WHITE)
            P.text(x, 560, m1, 44, fill=METAL); P.text(x, 630, m2, 50, fill=col)
        P.text(500, 390, "+", 80, fill=GREEN if blink(t, 1.5) else WHITE)
        if lab: P.text(500, 820, lab, 52, fill=YEL)
        return {"sonus": (40, 240, 500, 700), "sonny": (500, 240, 960, 700), "both": (30, 220, 970, 900)}
    if mode == "merge":
        letters = "SONNY"; x0 = 500 - 2 * 160
        for i, ch in enumerate(letters):
            x = x0 + i * 160
            drop = i == 3 and t > 0.7
            P.text(x, 420 + (min(1, t - 0.7) * 130 if drop else 0), ch, 170, fill=RED if drop else WHITE)
        if t > 0.7:
            P.line([(x0 + 3 * 160 - 70, 340 + min(1, t - 0.7) * 130), (x0 + 3 * 160 + 70, 500 + min(1, t - 0.7) * 130)], fill=RED, w=14)
        if t > 1.6:
            P.rect(260, 700, 740, 860, fill=FILL2, outline=CY, w=6, r=20)
            P.text(500, 780, "SONY", 110, fill=WHITE)
        if lab: P.text(500, 930, lab, 48, fill=YEL)
        return {"word": (100, 280, 900, 640), "extra": (440, 300, 760, 760), "all": (60, 240, 940, 960)}
    if mode == "radio":
        P.rect(300, 200, 700, 760, fill=(235, 230, 215), outline=METAL, w=6, r=30)
        for r in range(6):
            for c in range(6):
                P.circle(390 + c * 44, 290 + r * 44, 12, fill=(120, 120, 110), outline=None)
        P.rect(340, 580, 660, 640, fill=(200, 60, 60), outline=None, r=8)
        P.text(500, 612, "SONY", 48, fill=WHITE)
        P.circle(620, 700, 36, fill=(180, 170, 150), outline=METAL, w=4)
        P.line([(500, 200), (500, 120 + 10 * math.sin(t * 3))], fill=METAL, w=8)
        P.text(500, 860, lab or "TR-55, 1955", 60, fill=YEL)
        return {"radio": (220, 100, 780, 940), "logo": (300, 520, 700, 700)}
    return {}

def samsung_stars(P, t, sc):
    """Samsung began as a trading shop. mode shop (storefront, dried fish and noodles), stars (SAM = 3, SUNG = STAR, three stars),
    meaning (three = big, plentiful, strong; star = shining forever), goods (sugar sack + wool yarn), tv (black-and-white TV with static),
    logo (three-star emblem -> 1993 blue oval), phone (modern phone). label, sign; parts shop/sign/fish, stars/word, three/star,
    sugar/wool/both, tv/screen, old/new/both, phone/screen."""
    mode = sc.get("mode", "shop"); lab = sc.get("label")
    if mode == "shop":
        P.poly([(120, 300), (500, 160), (880, 300)], fill=(60, 40, 30), outline=METAL, w=5)
        P.rect(160, 300, 840, 760, fill=(100, 70, 45), outline=METAL, w=5)
        P.rect(250, 330, 750, 420, fill=(240, 235, 220), outline=YEL, w=5, r=4)
        P.text(500, 375, sc.get("sign", "SAMSUNG"), 60, fill=(30, 60, 160))
        for k in range(4):
            x = 240 + k * 130; y = 500 + 8 * math.sin(t * 2 + k)
            P.poly([(x - 50, y), (x, y - 26), (x + 40, y), (x, y + 26)], fill=(200, 170, 120), outline=WHITE, w=3)
            P.poly([(x + 40, y), (x + 70, y - 24), (x + 70, y + 24)], fill=(200, 170, 120), outline=WHITE, w=3)
            P.line([(x, 460), (x, 474)], fill=METAL, w=3)
        P.rect(260, 600, 740, 740, fill=(70, 45, 25), outline=(150, 110, 70), w=4)
        for k in range(12): P.line([(290 + k * 38, 620), (300 + k * 38, 720)], fill=(240, 220, 150), w=5)
        P.text(500, 880, lab or "DAEGU, KOREA, 1938", 52, fill=YEL)
        return {"shop": (80, 120, 920, 960), "sign": (220, 300, 780, 450), "fish": (160, 430, 840, 770)}
    if mode == "stars":
        for i in range(3):
            on = t > 0.3 + i * 0.35
            _star(P, 250 + i * 250, 300, 100, fill=YEL if on else FILL2, outline=YEL, rot=0.1 * math.sin(t * 2 + i))
        P.text(500, 560, "SAM = THREE", 76, fill=WHITE)
        P.text(500, 670, "SUNG = STAR", 76, fill=CY)
        P.text(500, 840, lab or "THREE STARS", 60, fill=YEL)
        return {"stars": (100, 160, 900, 440), "word": (80, 480, 920, 920)}
    if mode == "meaning":
        P.text(500, 180, "THREE =", 64, fill=CY)
        for i, s in enumerate(["BIG", "PLENTIFUL", "STRONG"]):
            if t > 0.3 + i * 0.3: P.text(500, 280 + i * 80, s, 60, fill=WHITE)
        _star(P, 500, 620, 70, fill=YEL if blink(t, 1.5) else (200, 170, 50))
        P.text(500, 760, "STAR = SHINING", 60, fill=YEL)
        P.text(500, 840, "FOREVER", 60, fill=YEL)
        if lab: P.text(500, 940, lab, 44, fill=METAL)
        return {"three": (100, 120, 900, 500), "star": (100, 520, 900, 900)}
    if mode == "goods":
        P.poly([(150, 360), (430, 360), (460, 720), (120, 720)], fill=(235, 230, 215), outline=METAL, w=5)
        P.line([(170, 360), (210, 320), (370, 320), (410, 360)], fill=METAL, w=6)
        P.text(290, 540, "SUGAR", 60, fill=(120, 60, 40))
        P.circle(720, 540, 160, fill=(170, 60, 80), outline=WHITE, w=5)
        for k in range(6):
            a = k * math.pi / 6 + t * 0.4
            P.line([(720 - 150 * math.cos(a), 540 - 150 * math.sin(a)), (720 + 150 * math.cos(a), 540 + 150 * math.sin(a))], fill=(230, 140, 160), w=5)
        P.line([(860, 600), (920, 700), (880, 780)], fill=(170, 60, 80), w=8)
        P.text(290, 800, "1950s", 48, fill=WHITE); P.text(720, 800, "WOOL", 48, fill=WHITE)
        P.text(500, 910, lab or "STILL NO ELECTRONICS", 50, fill=YEL)
        return {"sugar": (80, 260, 500, 860), "wool": (520, 340, 940, 860), "both": (40, 240, 960, 960)}
    if mode == "tv":
        P.rect(220, 220, 780, 680, fill=(90, 60, 40), outline=METAL, w=6, r=30)
        P.rect(270, 270, 640, 630, fill=DARK, outline=METAL, w=5, r=40)
        import random
        rng = random.Random(int(t * 12))
        for k in range(90):
            x = rng.randint(290, 615); y = rng.randint(290, 610); g = rng.randint(80, 240)
            P.rect(x, y, x + 10, y + 6, fill=(g, g, g), outline=None)
        for k in range(2): P.circle(710, 360 + k * 110, 30, fill=(60, 40, 30), outline=METAL, w=4)
        P.line([(400, 220), (320, 100)], fill=METAL, w=6); P.line([(600, 220), (680, 100)], fill=METAL, w=6)
        P.line([(300, 680), (280, 750)], fill=METAL, w=8); P.line([(700, 680), (720, 750)], fill=METAL, w=8)
        P.text(500, 860, lab or "BLACK AND WHITE TV", 52, fill=YEL)
        return {"tv": (180, 80, 820, 940), "screen": (250, 250, 660, 650)}
    if mode == "logo":
        P.rect(90, 300, 450, 620, fill=FILL2, outline=METAL, w=5, r=20)
        for i in range(3): _star(P, 160 + i * 110, 430, 46, fill=YEL if blink(t, 1, i * 0.2) else (200, 170, 50))
        P.text(270, 540, "SAMSUNG", 46, fill=WHITE)
        P.text(270, 680, "UNTIL 1993", 40, fill=METAL)
        P.text(500, 460, ">", 70, fill=CY)
        a, b = P.p(560, 390), P.p(960, 530)
        P.d.ellipse([a, b], fill=(20, 40, 160), outline=WHITE, width=P.w(4))
        P.text(760, 460, "SAMSUNG", 54, fill=WHITE)
        P.text(760, 680, "1993", 40, fill=METAL)
        P.text(500, 860, lab or "THE STARS WENT AWAY", 52, fill=YEL)
        return {"old": (60, 260, 480, 740), "new": (540, 300, 980, 740), "both": (40, 240, 980, 940)}
    if mode == "phone":
        P.rect(340, 140, 660, 820, fill=DARK, outline=METAL, w=8, r=44)
        P.rect(365, 190, 635, 770, fill=(10, 30, 70), outline=CY, w=3, r=24)
        P.circle(500, 165, 8, fill=METAL, outline=None)
        for r in range(4):
            for c in range(3):
                P.rect(390 + c * 85, 230 + r * 95, 450 + c * 85, 290 + r * 95, fill=(40, 90, 160) if blink(t, 1, r * 0.2 + c * 0.1) else (30, 60, 120), outline=None, r=14)
        P.text(500, 700, "SAMSUNG", 40, fill=WHITE)
        P.text(500, 900, lab or "TODAY", 56, fill=YEL)
        return {"phone": (280, 100, 720, 960), "screen": (340, 170, 660, 800)}
    return {}

def _person(P, x, y, s=1.0, col=CY):
    P.circle(x, y - 70 * s, 34 * s, fill=FILL2, outline=col, w=5)
    P.rect(x - 50 * s, y - 30 * s, x + 50 * s, y + 90 * s, fill=FILL2, outline=col, w=5, r=int(30 * s))

def xbox_name(P, t, sc):
    """Why the Xbox is called Xbox. mode word (big XBOX, label), direct (Direct3D/DirectSound/DirectPlay/DirectInput -> DIRECTX),
    team (four engineers + console idea, label), box (PC-style box labelled DIRECTX BOX), shorten (DIRECTX BOX, DIRECT crossed out -> XBOX),
    names (rejected names list MARZ/VERV/FACE/11-X crossed out one by one), console (console + controller, label).
    parts word; list/x; team/idea; box/label; long/short/both; list/top; console/pad."""
    mode = sc.get("mode", "word"); lab = sc.get("label")
    if mode == "word":
        g = 1 + 0.03 * math.sin(t * 2)
        P.rect(160, 330, 840, 620, fill=FILL2, outline=GREEN, w=8, r=24)
        P.text(500, 475, sc.get("word", "XBOX"), int(170 * g), fill=WHITE)
        P.text(500, 760, lab or "A PLACEHOLDER", 60, fill=YEL)
        return {"word": (120, 280, 880, 840)}
    if mode == "direct":
        names = ["3D", "SOUND", "PLAY", "INPUT"]
        for i, s in enumerate(names):
            y = 200 + i * 105
            P.text(350, y, "DIRECT", 58, fill=WHITE)
            on = t > 0.3 + i * 0.25
            P.text(640, y, s, 58, fill=CY if on else FILL2)
        if t > 1.5:
            P.line([(150, 650), (850, 650)], fill=METAL, w=4)
            P.text(350, 750, "DIRECT", 80, fill=WHITE)
            P.rect(560, 690, 700, 810, fill=FILL2, outline=YEL if blink(t, 1.5) else GREEN, w=6, r=14)
            P.text(630, 750, "X", 90, fill=YEL)
        P.text(500, 900, lab or "X = FILL IN THE BLANK", 50, fill=YEL)
        return {"list": (100, 130, 900, 620), "x": (150, 600, 850, 960)}
    if mode == "team":
        for i in range(4):
            _person(P, 200 + i * 200, 560 + 10 * math.sin(t * 2 + i), 1.0, col=[CY, GREEN, YEL, CY][i])
        P.rect(330, 170, 670, 360, fill=FILL2, outline=YEL, w=5, r=30)
        P.poly([(460, 360), (500, 420), (520, 360)], fill=FILL2, outline=YEL, w=5)
        P.rect(400, 220, 600, 310, fill=DARK, outline=GREEN, w=4, r=10)
        P.circle(440, 265, 10, fill=GREEN, outline=None); P.circle(560, 265, 10, fill=GREEN, outline=None)
        P.text(500, 820, lab or "DIRECTX TEAM, 1998", 54, fill=YEL)
        return {"team": (80, 400, 920, 900), "idea": (280, 130, 720, 450)}
    if mode == "box":
        P.rect(230, 300, 770, 620, fill=(30, 36, 34), outline=METAL, w=6, r=16)
        for k in range(6): P.line([(280, 340 + k * 20), (460, 340 + k * 20)], fill=METAL, w=3)
        P.rect(520, 340, 720, 380, fill=DARK, outline=METAL, w=3)
        P.circle(700, 560, 22, fill=GREEN if blink(t, 1) else FILL2, outline=GREEN, w=3)
        P.rect(290, 460, 640, 560, fill=FILL2, outline=CY, w=5, r=10)
        P.text(465, 510, sc.get("tag", "DIRECTX BOX"), 46, fill=WHITE)
        P.text(500, 760, lab or "A PC JUST FOR GAMES", 54, fill=YEL)
        return {"box": (180, 240, 820, 680), "label": (260, 420, 680, 600)}
    if mode == "shorten":
        P.text(300, 330, "DIRECT", 100, fill=RED if t > 0.8 else WHITE)
        P.text(710, 330, "X BOX", 100, fill=WHITE)
        if t > 0.8:
            P.line([(100, 330), (500, 330)], fill=RED, w=14)
        if t > 1.5:
            P.text(500, 520, "v", 70, fill=METAL)
            P.rect(270, 600, 730, 760, fill=FILL2, outline=GREEN, w=7, r=20)
            P.text(500, 680, "XBOX", 110, fill=WHITE)
        P.text(500, 880, lab or "EMAIL SHORTHAND", 52, fill=YEL)
        return {"long": (100, 230, 900, 440), "short": (220, 540, 780, 940), "both": (60, 200, 940, 960)}
    if mode == "names":
        items = sc.get("items", ["MARZ", "VERV", "FACE", "11-X"])
        for i, s in enumerate(items):
            y = 220 + i * 140
            P.rect(260, y - 55, 740, y + 55, fill=FILL2, outline=CY, w=5, r=14)
            P.text(500, y, s, 72, fill=WHITE)
            if t > 0.6 + i * 0.45:
                P.line([(270, y - 45), (730, y + 45)], fill=RED, w=12)
        P.text(500, 860, lab or "REJECTED", 60, fill=RED)
        return {"list": (120, 120, 880, 940), "top": (200, 120, 800, 460)}
    if mode == "console":
        P.rect(180, 240, 820, 520, fill=(25, 30, 28), outline=METAL, w=6, r=20)
        P.circle(500, 380, 70, fill=DARK, outline=GREEN, w=6)
        P.text(500, 382, "X", 70, fill=GREEN if blink(t, 1) else WHITE)
        P.rect(230, 300, 380, 330, fill=DARK, outline=METAL, w=3)
        P.poly([(330, 600), (670, 600), (740, 700), (690, 780), (600, 730), (400, 730), (310, 780), (260, 700)], fill=(30, 36, 34), outline=METAL, w=5)
        for k, c in enumerate([GREEN, RED, CY, YEL]):
            dx, dy = [(0, 30), (30, 0), (-30, 0), (0, -30)][k]
            P.circle(610 + dx, 660 + dy, 14, fill=c, outline=None)
        P.rect(360, 650, 420, 670, fill=METAL, outline=None); P.rect(380, 630, 400, 690, fill=METAL, outline=None)
        P.text(500, 880, lab or "NOVEMBER 2001", 56, fill=YEL)
        return {"console": (140, 180, 860, 560), "pad": (220, 560, 780, 820)}
    return {}

def canon_name(P, t, sc):
    """Where the name Canon came from. mode word (big CANON, label), lab (small Tokyo workshop, label), goddess (many-armed Kannon with flames),
    proto (KWANON prototype camera, PROTOTYPE stamp), sound (KWANON -> CANON), meaning (SCRIPTURE/RULE/STANDARD), tm (trademark certificate, year),
    hansa (camera body with NIKKOR lens tag), rivals (CANON vs NIKON). parts word; lab/door; figure/arms; camera/stamp; old/new/both;
    list; paper/year; body/lens; left/right/both."""
    mode = sc.get("mode", "word"); lab = sc.get("label")
    def cam(x, y, s, name, lens_tag=None):
        P.rect(x - 220 * s, y - 90 * s, x + 220 * s, y + 90 * s, fill=(30, 30, 32), outline=METAL, w=6, r=int(16 * s))
        P.rect(x - 220 * s, y - 90 * s, x + 220 * s, y - 40 * s, fill=(190, 190, 195), outline=METAL, w=4, r=int(12 * s))
        P.rect(x - 170 * s, y - 130 * s, x - 100 * s, y - 90 * s, fill=(190, 190, 195), outline=METAL, w=4)
        P.rect(x + 100 * s, y - 130 * s, x + 170 * s, y - 90 * s, fill=(190, 190, 195), outline=METAL, w=4)
        P.circle(x, y + 20 * s, 80 * s, fill=(50, 50, 55), outline=METAL, w=5)
        P.circle(x, y + 20 * s, 48 * s, fill=(20, 40, 60), outline=CY, w=4)
        P.text(x, y - 65 * s, name, int(28 * s), fill=DARK)
        if lens_tag:
            P.rect(x - 110 * s, y + 130 * s, x + 110 * s, y + 190 * s, fill=FILL2, outline=YEL, w=4, r=10)
            P.text(x, y + 160 * s, lens_tag, int(36 * s), fill=YEL)
    if mode == "word":
        g = 1 + 0.03 * math.sin(t * 2)
        P.rect(160, 330, 840, 620, fill=FILL2, outline=RED, w=8, r=24)
        P.text(500, 475, sc.get("word", "CANON"), int(160 * g), fill=WHITE)
        P.text(500, 760, lab or "A GODDESS", 60, fill=YEL)
        return {"word": (120, 280, 880, 840)}
    if mode == "lab":
        P.poly([(170, 330), (500, 200), (830, 330)], fill=(60, 45, 35), outline=METAL, w=5)
        P.rect(210, 330, 790, 720, fill=(90, 70, 50), outline=METAL, w=5)
        P.rect(260, 360, 740, 430, fill=(240, 235, 220), outline=YEL, w=4, r=4)
        P.text(500, 395, sc.get("sign", "OPTICAL LAB"), 46, fill=(120, 30, 30))
        P.rect(440, 560, 560, 720, fill=(60, 40, 25), outline=METAL, w=4)
        for k in range(2):
            x0 = 270 + k * 340
            P.rect(x0, 480, x0 + 120, 580, fill=(255, 220, 120) if blink(t, 0.5, k * 0.3) else DARK, outline=METAL, w=3)
        P.text(500, 860, lab or "TOKYO, 1933", 56, fill=YEL)
        return {"lab": (120, 160, 880, 940), "door": (380, 440, 620, 760)}
    if mode == "goddess":
        cx, cy = 500, 470
        n = 18
        for k in range(n):
            a = math.pi * (0.1 + 0.8 * k / (n - 1)) + math.pi
            ww = 0.05 * math.sin(t * 2 + k * 0.5)
            r1, r2 = 90, 250 + 20 * math.sin(k * 1.7)
            P.line([(cx + r1 * math.cos(a + ww), cy + 60 + r1 * math.sin(a + ww)), (cx + r2 * math.cos(a + ww), cy + 60 + r2 * math.sin(a + ww))], fill=YEL, w=7)
            P.circle(cx + r2 * math.cos(a + ww), cy + 60 + r2 * math.sin(a + ww), 12, fill=YEL, outline=None)
        for k in range(14):
            a = math.pi * (k / 13) + math.pi
            fl = 330 + 25 * math.sin(t * 6 + k)
            P.poly([(cx + 300 * math.cos(a - 0.08), cy + 60 + 300 * math.sin(a - 0.08)),
                    (cx + fl * math.cos(a), cy + 60 + fl * math.sin(a)),
                    (cx + 300 * math.cos(a + 0.08), cy + 60 + 300 * math.sin(a + 0.08))], fill=(255, 120, 40), outline=RED, w=3)
        P.circle(cx, cy - 60, 50, fill=FILL2, outline=WHITE, w=5)
        P.poly([(cx - 70, cy - 10), (cx + 70, cy - 10), (cx + 100, cy + 230), (cx - 100, cy + 230)], fill=FILL2, outline=WHITE, w=5)
        P.circle(cx, cy - 120, 14, fill=YEL, outline=None)
        P.text(500, 860, lab or "KANNON", 60, fill=YEL)
        return {"figure": (250, 250, 750, 760), "arms": (140, 120, 860, 760)}
    if mode == "proto":
        cam(500, 440, 1.3, "KWANON")
        if t > 0.8:
            P.rect(290, 620, 710, 720, fill=None, outline=RED, w=7, r=8)
            P.text(500, 670, "PROTOTYPE", 64, fill=RED)
        P.text(500, 860, lab or "1934", 60, fill=YEL)
        return {"camera": (160, 220, 840, 640), "stamp": (240, 580, 760, 940)}
    if mode == "sound":
        P.text(500, 280, "KWANON", 120, fill=WHITE)
        P.text(500, 440, "v", 80, fill=METAL)
        if t > 0.8:
            P.rect(200, 520, 800, 700, fill=FILL2, outline=GREEN, w=7, r=20)
            P.text(500, 610, "CANON", 120, fill=WHITE)
        P.text(500, 840, lab or "SAY THEM OUT LOUD", 52, fill=YEL)
        return {"old": (120, 180, 880, 380), "new": (160, 480, 840, 740), "both": (80, 160, 920, 920)}
    if mode == "meaning":
        P.text(500, 190, "CANON =", 80, fill=CY)
        for i, s in enumerate(["SCRIPTURE", "A RULE", "A STANDARD"]):
            if t > 0.3 + i * 0.35:
                P.text(500, 330 + i * 120, s, 70, fill=YEL if i == 2 else WHITE)
        P.text(500, 860, lab or "IN ENGLISH", 54, fill=METAL)
        return {"list": (100, 120, 900, 700)}
    if mode == "tm":
        P.rect(230, 180, 770, 760, fill=(240, 235, 220), outline=YEL, w=6, r=10)
        P.text(500, 260, "TRADEMARK", 52, fill=(120, 30, 30))
        P.text(500, 400, "Canon", 110, fill=(20, 40, 120))
        for k in range(4): P.line([(290, 500 + k * 40), (710, 500 + k * 40)], fill=(170, 165, 150), w=4)
        P.circle(640, 680, 50, fill=(200, 40, 40) if t > 0.6 else (230, 200, 200), outline=(150, 20, 20), w=4)
        P.text(500, 870, lab or sc.get("year", "1935"), 64, fill=YEL)
        return {"paper": (180, 140, 820, 800), "year": (300, 800, 700, 940)}
    if mode == "hansa":
        cam(500, 400, 1.3, sc.get("name", "CANON"), lens_tag="NIKKOR" if t > 0.6 else None)
        P.text(500, 860, lab or "LENS BY NIPPON KOGAKU", 46, fill=YEL)
        return {"body": (160, 180, 840, 620), "lens": (320, 360, 680, 700)}
    if mode == "rivals":
        for i, (s, col) in enumerate([("CANON", RED), ("NIKON", YEL)]):
            x = 270 + i * 460
            P.rect(x - 175, 320, x + 175, 520, fill=FILL2, outline=col, w=7, r=18)
            P.text(x, 420, s, 70, fill=WHITE)
        P.text(500, 420, "VS", 60, fill=CY if blink(t, 1.5) else WHITE)
        P.text(500, 760, lab or "RIVALS", 60, fill=YEL)
        return {"left": (40, 260, 500, 580), "right": (500, 260, 960, 580), "both": (30, 240, 970, 860)}
    return {}

DEVICES = {f.__name__: f for f in [retro_pc, monitor, pc_tower, cpu_chip, ram_stick, psu, hdd, floppy_525, floppy_35,
                                    usb_floppy, usb_stick, earth, ruler, moth_logbook, room_computer, relay, ssd, storage_bar, dram_cell, power_button, keyboard, error_window, drive_letters, big_text,
                                    motherboard, gpu, cooler, flow, browser, netpath,
                                    battery, phone, phone_back, disk_blocks, captcha, coffee_pot, inbox, spam_can, qr_code, bars, airflow, sizes, usb_plug, runes, router, brick_phone, mic_phone, wood_mouse, cookie, power_symbols, apple_logo, cmd_symbol, imac, start_menu, trojan_horse, usb_trident, rj45, honeycomb, menu_icons, bits_row, carbon_copy, pixel_grid, reply_subject, keypads, lock_screen, hash_sign, robot, firewall, cloud_net, santa_radar, human_computer, switchboard, ledger, linux_name, java_cup, cursor_arrow, fox_names, win_name, tukey_words, y2k_clock, mac_name, arcade_name, hack_club, go_board, hanafuda, sony_name, samsung_stars, xbox_name, canon_name]}
