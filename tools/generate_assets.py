#здесь нет ничего самописного, весь этот скрипт был украден у @matthewearl и слегка адаптирован под мои нужды, спасибо ему за это
import array
import math
import random
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "assets" / "images"
SOUNDS = ROOT / "assets" / "sounds"

RATE = 22050


INK = (43, 34, 28, 255)
CREAM = (246, 238, 214, 255)
PAPER = (222, 211, 182)

MUSTARD = (214, 168, 54, 255)
BRICK = (184, 78, 56, 255)
DARK_BRICK = (150, 56, 44, 255)
VERMILION = (224, 70, 38, 255)
SAGE = (120, 150, 96, 255)
PLUM = (126, 76, 108, 255)
TEAL = (62, 128, 122, 255)
SALMON = (232, 144, 112, 255)
SLATE = (88, 98, 140, 255)
OLIVE = (128, 132, 60, 255)
OCHRE = (200, 130, 40, 255)
LILAC = (160, 120, 170, 255)
ACID = (180, 196, 60, 255)
ROSE = (214, 96, 120, 255)


class Sketch:
    def __init__(self, name, size):
        self.name = name
        self.size = size
        self.rng = random.Random(name)
        self.img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.c = (size - 1) / 2

    def blob(self, r, n, jitter, rot=0.0, dx=0.0, dy=0.0, stretch=(1.0, 1.0)):
        pts = []
        for i in range(n):
            a = rot + 2 * math.pi * i / n
            rr = r + self.rng.uniform(-jitter, jitter)
            pts.append((self.c + dx + math.cos(a) * rr * stretch[0],
                        self.c + dy + math.sin(a) * rr * stretch[1]))
        return pts

    def wobble(self, points, jitter):
        return [(x + self.rng.uniform(-jitter, jitter), y + self.rng.uniform(-jitter, jitter))
                for x, y in points]

    def shape(self, pts, fill, outline=INK, width=1):
        self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + [pts[0]], fill=outline, width=width)

    def dot(self, x, y, r, fill):
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def line(self, pts, fill=INK, width=1):
        self.d.line(pts, fill=fill, width=width)

    def save(self):
        self.img.save(IMAGES / f"{self.name}.png")
        return self.img


def make_core():
    s = Sketch("core", 60)
    s.shape(s.blob(27, 11, 2.6, rot=0.2), PLUM, width=3)
    for k in range(5):
        x = 14 + k * 7 + s.rng.randint(-1, 1)
        s.line([(x, 44), (x + 9, 35)], fill=(96, 56, 82, 255))
    s.shape(s.blob(13, 7, 2.0, rot=0.9, dx=1, dy=-1), MUSTARD, width=2)
    s.dot(31, 29, 3, INK)
    s.dot(23, 21, 2, CREAM)
    return s.save()


def make_towers():
    s = Sketch("tower_laser", 15)
    s.shape(s.wobble([(7, 1), (14, 13), (0, 13)], 0.8), VERMILION)
    s.dot(7, 9, 1, CREAM)
    s.save()

    s = Sketch("tower_shooter", 15)
    s.shape(s.blob(6.6, 4, 0.7, rot=0.95), MUSTARD)
    s.dot(7, 7, 1.5, INK)
    s.save()

    s = Sketch("tower_circle", 11)
    s.shape(s.blob(4.8, 8, 0.6), SALMON)
    s.line([(3, 3), (7, 7)])
    s.line([(7, 3), (3, 7)])
    s.save()

    s = Sketch("tower_stunner", 16)
    s.shape(s.blob(7.3, 6, 1.0, rot=0.3, stretch=(1.0, 0.85)), TEAL)
    s.line(s.wobble([(4, 8), (6, 5), (8, 9), (10, 5), (12, 8)], 0.3), fill=CREAM)
    s.save()

    s = Sketch("tower_nanite", 16)
    cross = [(6, 1), (10, 1), (10, 6), (15, 6), (15, 10), (10, 10), (10, 15), (6, 15),
             (6, 10), (1, 10), (1, 6), (6, 6)]
    s.shape(s.wobble(cross, 0.5), SAGE)
    s.save()

    s = Sketch("tower_railgun", 17)
    s.shape(s.wobble([(8, 0), (14, 8), (8, 16), (3, 8)], 0.6), PLUM)
    s.line([(8, 4), (8, 12)], fill=CREAM)
    s.save()


def make_projectiles():
    s = Sketch("bullet", 6)
    s.shape(s.blob(2.6, 6, 0.4), INK, outline=None)
    s.save()

    s = Sketch("enemy_bullet", 8)
    s.shape(s.blob(3.4, 7, 0.5), BRICK)
    s.save()


def make_enemies():
    s = Sketch("enemy_weak", 10)
    s.shape(s.blob(4.6, 5, 0.8, rot=0.4), OLIVE)
    s.save()

    s = Sketch("enemy_strong", 16)
    s.shape(s.blob(7.6, 8, 0.6, rot=0.39), DARK_BRICK, width=2)
    s.line([(4, 6), (11, 6)])
    s.line([(4, 10), (11, 10)])
    s.save()

    s = Sketch("enemy_fast", 13)
    bolt = [(8, 0), (2, 7), (6, 7), (4, 12), (11, 4), (7, 4), (9, 0)]
    s.shape(s.wobble(bolt, 0.3), SLATE)
    s.save()

    s = Sketch("enemy_shooter", 12)
    s.shape(s.blob(5.4, 9, 0.5), OCHRE)
    s.dot(6, 5, 2, CREAM)
    s.dot(6, 6, 1, INK)
    s.save()

    s = Sketch("enemy_splitter", 13)
    tri = s.wobble([(6, 0), (12, 11), (0, 11)], 0.5)
    s.shape(tri, LILAC)
    s.line([(6, 7), (6, 2)])
    s.line([(6, 7), (2, 10)])
    s.line([(6, 7), (10, 10)])
    s.save()

    s = Sketch("enemy_shard", 7)
    s.shape(s.wobble([(3, 0), (6, 6), (0, 5)], 0.3), LILAC)
    s.save()

    s = Sketch("enemy_shield", 15)
    s.shape(s.blob(6.8, 10, 0.6), TEAL)
    s.dot(9.5, 6, 4.2, (0, 0, 0, 0))
    s.d.arc((5.3, 1.8, 13.7, 10.2), 90, 270, fill=INK)
    s.save()

    s = Sketch("enemy_sapper", 13)
    s.shape(s.blob(4.8, 9, 0.6, dy=1.5), ACID)
    s.line([(7, 3), (9, 0)])
    s.dot(10, 0, 1, VERMILION)
    s.save()

    s = Sketch("enemy_boss", 28)
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.1
        r = (13.2 if i % 2 == 0 else 9.0) + s.rng.uniform(-1.2, 1.2)
        pts.append((s.c + math.cos(a) * r, s.c + math.sin(a) * r))
    s.shape(pts, ROSE, width=2)
    for ex in (10, 17):
        s.dot(ex, 12, 2.4, CREAM)
        s.dot(ex + 1, 13, 1.1, INK)
    s.line([(10, 18), (13, 17), (15, 19), (18, 17)])
    s.save()


def _wobbly_line(d, rng, p0, p1, color, step=90, jitter=1.0, width=1):
    length = math.dist(p0, p1)
    n = max(1, int(length // step))
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t + rng.uniform(-jitter, jitter)
        y = p0[1] + (p1[1] - p0[1]) * t + rng.uniform(-jitter, jitter)
        pts.append((x, y))
    d.line(pts, fill=color, width=width)


def make_background():
    w, h = 1920, 1080
    rng = random.Random("paper")
    img = Image.new("RGB", (w, h), PAPER)

    tone = Image.new("L", (48, 27), 0)
    tone.putdata([rng.randint(0, 255) for _ in range(48 * 27)])
    tone = tone.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (w, h), (212, 199, 166)), img, tone.point(lambda v: v // 3))

    d = ImageDraw.Draw(img)
    for x in range(0, w, 40):
        _wobbly_line(d, rng, (x, 0), (x, h), (203, 198, 172) if x % 200 else (188, 190, 162))
    for y in range(0, h, 40):
        _wobbly_line(d, rng, (0, y), (w, y), (203, 198, 172) if y % 200 else (188, 190, 162))
    for x in (118, 122):
        _wobbly_line(d, rng, (x, 0), (x, h), (205, 120, 104), jitter=0.6)

    cx, cy = w // 2, h // 2
    for r in (150, 290, 430):
        segs = int(2 * math.pi * r / 18)
        for i in range(0, segs, 2):
            a0 = 2 * math.pi * i / segs
            a1 = 2 * math.pi * (i + 1) / segs
            rr = r + rng.uniform(-1.5, 1.5)
            d.line([(cx + math.cos(a0) * rr, cy + math.sin(a0) * rr),
                    (cx + math.cos(a1) * rr, cy + math.sin(a1) * rr)], fill=(180, 168, 142), width=1)

    stain = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(stain)
    sx, sy = 330, 880
    for k in range(3):
        r = 86 + k * 3 + rng.uniform(-2, 2)
        sd.ellipse((sx - r, sy - r * 0.94, sx + r, sy + r * 0.94), outline=60 - k * 15, width=5)
    stain = stain.filter(ImageFilter.GaussianBlur(2.5))
    img = Image.composite(Image.new("RGB", (w, h), (170, 128, 84)), img, stain)

    d = ImageDraw.Draw(img)
    for _ in range(2500):
        x, y = rng.randrange(w), rng.randrange(h)
        c = rng.randint(170, 200)
        d.point((x, y), fill=(c, c - 10, c - 30))
    img.save(IMAGES / "background.png", optimize=True)


def make_icon(core):
    core.resize((32, 32), Image.NEAREST).save(IMAGES / "icon.png")


def osc(kind, phase):
    p = phase % 1.0
    if kind == "sine":
        return math.sin(2 * math.pi * p)
    if kind == "square":
        return 1.0 if p < 0.5 else -1.0
    if kind == "saw":
        return 2.0 * p - 1.0
    if kind == "tri":
        return 4.0 * abs(p - 0.5) - 1.0
    return random.uniform(-1.0, 1.0)


def tone(f0, f1, dur, kind="square", vol=0.5, attack=0.004, curve=1.5, lowpass=None):
    n = int(dur * RATE)
    out = [0.0] * n
    phase = 0.0
    prev = 0.0
    for i in range(n):
        t = i / n
        freq = f0 * (f1 / f0) ** t if f0 > 0 and f1 > 0 else f0
        phase += freq / RATE
        env = min(1.0, i / max(1, attack * RATE)) * (1.0 - t) ** curve
        sample = osc(kind, phase)
        if lowpass is not None:
            prev += lowpass * (sample - prev)
            sample = prev
        out[i] = sample * env * vol
    return out


def concat(*parts):
    out = []
    for part in parts:
        out.extend(part)
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for track in tracks:
        for i, v in enumerate(track):
            out[i] += v
    return out


def silence(dur):
    return [0.0] * int(dur * RATE)


def write_wav(name, samples, peak=0.85):
    top = max(1e-9, max(abs(s) for s in samples))
    scale = min(1.0, peak / top) * 32767
    data = array.array("h", (int(max(-32767, min(32767, s * scale))) for s in samples))
    with wave.open(str(SOUNDS / name), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(data.tobytes())


def arpeggio(freqs, step, kind="tri", vol=0.5):
    return concat(*(tone(f, f, step, kind, vol, curve=0.8) for f in freqs))


def make_sounds():
    write_wav("shoot.wav", tone(950, 380, 0.07, "square", 0.35, curve=2.0), peak=0.5)
    write_wav("rail.wav", mix(tone(1500, 180, 0.28, "saw", 0.5, curve=1.2),
                              tone(1, 1, 0.12, "noise", 0.35, curve=2.5, lowpass=0.5)), peak=0.6)
    write_wav("enemy_die.wav", mix(tone(1, 1, 0.13, "noise", 0.5, curve=2.0, lowpass=0.35),
                                   tone(320, 70, 0.13, "square", 0.25, curve=2.0)), peak=0.45)
    write_wav("core_hit.wav", mix(tone(170, 55, 0.3, "square", 0.55, curve=1.4),
                                  tone(1, 1, 0.2, "noise", 0.3, curve=2.0, lowpass=0.2)), peak=0.8)
    write_wav("gear.wav", concat(tone(1320, 1320, 0.05, "sine", 0.5, curve=1.0),
                                 tone(1760, 1760, 0.08, "sine", 0.5, curve=1.2)), peak=0.5)
    write_wav("upgrade.wav", arpeggio([523, 659, 784, 1047], 0.07, "tri"), peak=0.7)
    write_wav("click.wav", tone(1000, 800, 0.03, "sine", 0.5, curve=1.0), peak=0.4)
    write_wav("build.wav", tone(440, 700, 0.09, "square", 0.3, curve=1.2), peak=0.45)
    write_wav("explosion.wav", mix(tone(1, 1, 0.5, "noise", 0.7, curve=1.6, lowpass=0.12),
                                   tone(110, 35, 0.4, "sine", 0.6, curve=1.5)), peak=0.85)
    boss = concat(*(tone(f, f, 0.16, "saw", 0.5, curve=0.6, lowpass=0.25) for f in (110, 98, 110, 98, 82)))
    write_wav("boss.wav", boss, peak=0.7)
    write_wav("stage_clear.wav", arpeggio([523, 659, 784, 1047, 1319, 1568], 0.085, "square", 0.3), peak=0.6)
    write_wav("game_over.wav", concat(arpeggio([392, 330, 262], 0.2, "tri"),
                                      tone(196, 98, 0.7, "tri", 0.5, curve=1.2)), peak=0.75)


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def make_music():
    random.seed(7)
    beat = 0.5
    bar = beat * 4
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62),
              (57, 60, 64), (53, 57, 60), (48, 52, 55), (52, 56, 59)]
    total = int(len(chords) * bar * RATE)
    track = [0.0] * total

    def place(samples, start_sec):
        start = int(start_sec * RATE)
        for i, v in enumerate(samples):
            if start + i < total:
                track[start + i] += v

    for b, chord in enumerate(chords):
        t0 = b * bar
        root = chord[0] - 12
        for k in range(8):
            place(tone(note(root + (12 if k % 4 == 3 else 0)), note(root), beat / 2, "tri", 0.45,
                       curve=0.7), t0 + k * beat / 2)
        pattern = [0, 1, 2, 1, 0, 2, 1, 2] * 2
        for k, idx in enumerate(pattern):
            place(tone(note(chord[idx] + 12), note(chord[idx] + 12), beat / 4, "square", 0.09,
                       curve=1.6), t0 + k * beat / 4)
        for k in range(4):
            place(tone(140, 45, 0.18, "sine", 0.6, curve=1.8), t0 + k * beat)
            place(tone(1, 1, 0.05, "noise", 0.12, curve=2.5), t0 + k * beat + beat / 2)
        place(tone(note(chord[2] + 24), note(chord[2] + 24), bar * 0.9, "sine", 0.05, curve=0.4), t0)

    write_wav("music_loop.wav", track, peak=0.6)


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    SOUNDS.mkdir(parents=True, exist_ok=True)
    core = make_core()
    make_towers()
    make_projectiles()
    make_enemies()
    make_background()
    make_icon(core)
    make_sounds()
    make_music()
    print(f"Assets written to {IMAGES.relative_to(ROOT)} and {SOUNDS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
