"""PARISIMA LinkedIn video with motion: every element animates in, numbers count up, bars grow, a pulse travels
the pipeline, and subtitles carry the story so it works with sound off. 1080x1080, 30 fps."""
import math, subprocess, sys
import cairocffi as cairo

W = H = 1080
FPS = 30
INK, OX, BRASS, SLATE, MIST, STONE, WHITE, CREAM = (0x1E,0x1B,0x18),(0x6B,0x1F,0x25),(0xA8,0x83,0x4A),(0x3B,0x4A,0x54),(0xF3,0xF0,0xED),(0xCF,0xC8,0xBF),(0xFF,0xFF,0xFF),(0xEA,0xE5,0xE0)
rgb = lambda c, a=1: (c[0]/255, c[1]/255, c[2]/255, a)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def prog(t, a, d): return ease((t - a) / d)

def font(cx, size, bold=False):
    cx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(size)
def text(cx, x, y, t, size, bold=False, color=INK, alpha=1.0, align="left"):
    font(cx, size, bold); cx.set_source_rgba(*rgb(color, alpha))
    xb, yb, w, h, xa, ya = cx.text_extents(t)
    if align == "center": x = x - w / 2 - xb
    if align == "right": x = x - w - xb
    cx.move_to(x, y); cx.show_text(t); return w
def rise(cx, t, start, x, y, s, size, bold=False, color=INK, align="left", d=0.6):
    p = prog(t, start, d)
    if p > 0: text(cx, x, y + (1 - p) * 40, s, size, bold, color, p, align)
def lines_of(cx, s, size, maxw, bold=False):
    font(cx, size, bold); out, line = [], ""
    for w in s.split():
        test = (line + " " + w).strip()
        if cx.text_extents(test)[2] > maxw and line: out.append(line); line = w
        else: line = test
    if line: out.append(line)
    return out
def rrect(cx, x, y, w, h, r, color, alpha=1.0):
    if w <= 0 or h <= 0: return
    r = min(r, w / 2, h / 2)
    cx.new_sub_path(); cx.arc(x+w-r, y+r, r, -math.pi/2, 0); cx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    cx.arc(x+r, y+h-r, r, math.pi/2, math.pi); cx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); cx.close_path()
    cx.set_source_rgba(*rgb(color, alpha)); cx.fill()
def bg(cx, color): cx.set_source_rgba(*rgb(color)); cx.paint()
def kicker(cx, t, s, color=OX, start=0.1): rise(cx, t, start, 80, 140, s.upper(), 26, True, color)

# ---------------- scenes: (duration, draw, background, subtitles[(start, text)]) ----------------
def s_title(cx, t):
    bg(cx, INK)
    rise(cx, t, 0.1, 80, 140, "ADAPTIVE INTELLIGENCE CHALLENGE 2026", 26, True, BRASS)
    rise(cx, t, 0.5, 80, 420, "Is it too late", 104, True, WHITE)
    rise(cx, t, 0.9, 80, 540, "to go to court?", 104, True, WHITE)
    p = prog(t, 1.6, 1.2)
    cx.set_source_rgba(*rgb(OX)); cx.rectangle(80, 590, 560 * p, 10); cx.fill()
    rise(cx, t, 2.2, 80, 700, "PARISIMA  ·  limitation deadlines for Indian civil cases", 34, False, STONE)
    rise(cx, t, 2.6, 80, 750, "7 Indian languages  ·  Limitation Act, 1963", 34, False, STONE)

def s_problem(cx, t):
    bg(cx, MIST); kicker(cx, t, "The problem")
    v = 5 * ease_io((t - 0.4) / 2.2)
    if t > 0.4: text(cx, 80, 380, f"~{v:.1f} crore" if v < 4.95 else "~5 crore", 150, True, OX)
    rise(cx, t, 1.2, 80, 450, "cases pending in Indian courts (NJDG, 2026)", 34, False, SLATE)
    rise(cx, t, 3.0, 80, 600, "File one day late, and the court", 46, True)
    rise(cx, t, 3.3, 80, 660, "must dismiss the case.", 46, True)
    rise(cx, t, 3.8, 80, 740, "Section 3, Limitation Act. Even if no one objects.", 32, False, SLATE)

STEPS = [("Client's account", "English, Hindi, Marathi, Tamil, Telugu, Kannada, Bengali"), ("4B reader", "trained with Adaption AutoScientist"),
         ("Grounding guard", "every date checked against the account"), ("Reckoner", "counts the days the way the Act does"),
         ("Limitation note", "last day, every step, what to do next")]
def s_pipeline(cx, t):
    bg(cx, MIST); kicker(cx, t, "How it works")
    x0, y0, step = 80, 215, 140
    p_line = clamp((t - 0.6) / 10.5)
    cx.set_source_rgba(*rgb(STONE)); cx.rectangle(x0 + 34, y0 + 60, 6, step * 4 * p_line); cx.fill()
    for i, (a, b) in enumerate(STEPS):
        st = 0.6 + i * 2.4
        p = prog(t, st, 0.7)
        if p <= 0: continue
        y = y0 + i * step
        active = st <= t < st + 2.4 or (i == 4 and t >= st)
        rrect(cx, x0 + 80 + (1 - p) * 60, y, 840, 110, 18, WHITE if not active else (0xFB, 0xF4, 0xF1), p)
        cx.arc(x0 + 37, y + 59, 26, 0, 2 * math.pi); cx.set_source_rgba(*rgb(OX if active else SLATE, p)); cx.fill()
        text(cx, x0 + 37, y + 70, str(i + 1), 30, True, WHITE, p, "center")
        text(cx, x0 + 115 + (1 - p) * 60, y + 52, a, 38, True, OX if active else INK, p)
        text(cx, x0 + 115 + (1 - p) * 60, y + 94, b, 27, False, SLATE, p)
    dot = clamp((t - 0.6) / 10.5)
    if 0 < dot < 1:
        cx.arc(x0 + 37, y0 + 60 + step * 4 * dot, 9, 0, 2 * math.pi); cx.set_source_rgba(*rgb(BRASS)); cx.fill()

def s_danger(cx, t):
    bg(cx, INK); kicker(cx, t, "Letting the engine count", BRASS)
    rise(cx, t, 0.4, 80, 250, "Dangerous errors: more time than the law gives", 36, True, WHITE)
    base_y, maxh = 820, 440
    for i, (label, v, col) in enumerate([("AI model computes the date", 201, (0xE0, 0x6B, 0x5E)), ("Model reads, engine counts", 33, STONE)]):
        p = ease_io((t - 1.0 - i * 0.8) / 1.6)
        h = maxh * v / 201 * p
        x = 140 + i * 430
        rrect(cx, x, base_y - h, 300, h, 10, col)
        if p > 0: text(cx, x + 150, base_y - h - 24, str(round(v * p)), 64, True, WHITE, 1, "center")
        text(cx, x + 150, base_y + 50, label, 26, False, STONE, clamp((t - 1.0) / 0.5), "center")
    if t > 4.2:
        a = clamp((t - 4.2) / 0.5)
        rrect(cx, 700, 300, 260, 90, 45, OX, a)
        text(cx, 830, 360, "−84%", 48, True, WHITE, a, "center")

def s_proof(cx, t):
    bg(cx, MIST); kicker(cx, t, "Checked against real courts")
    items = [(26, "26 / 26", "real Supreme Court and Delhi court verdicts matched by the engine"),
             (None, "33 → 3", "deadlines past the legal limit from hosted readers, guard on"),
             (None, "245/245", "deadlines given offline by the 4-bit reader were right"),
             (None, "0 / 299", "correct case files wrongly flagged")]
    for i, (_, big, small) in enumerate(items):
        st = 0.3 + i * 0.8
        p = prog(t, st, 0.6)
        if p <= 0: continue
        y = 270 + i * 175
        rrect(cx, 80, y - 85, 920 * p, 140, 20, WHITE)
        if i == 0:
            n = round(26 * ease_io((t - st) / 1.0))
            big = f"{n} / 26"
        text(cx, 115, y + 5, big, 64, True, OX, p)
        lines = lines_of(cx, small, 28, 520)
        for k, ln in enumerate(lines[:2]):
            text(cx, 440, y - 22 + k * 36, ln, 28, False, SLATE, p)

def s_train(cx, t):
    bg(cx, INK); kicker(cx, t, "What training changed", BRASS)
    rise(cx, t, 0.3, 80, 230, "Exact last day, 299 held-out cases", 36, True, WHITE)
    for i, (label, v, col) in enumerate([("Qwen3.5-4B, untrained", 0.0, STONE), ("PARISIMA 4B, trained", 99.7, BRASS)]):
        p = ease_io((t - 0.8 - i * 0.9) / 1.6)
        y = 330 + i * 190
        text(cx, 80, y, label, 32, i == 1, WHITE if i else STONE, clamp((t - 0.6 - i * 0.9) / 0.4))
        rrect(cx, 80, y + 24, max(6, 760 * v / 100 * p), 70, 12, col)
        if p > 0.05 or i == 0: text(cx, 80 + max(6, 760 * v / 100 * p) + 20, y + 76, f"{v * p:.1f}%", 48, True, WHITE, max(p, clamp((t - 0.8) / 0.4)))
    rise(cx, t, 3.6, 80, 790, "298 cases fixed, 0 broken  ·  McNemar p = 3.9e-90", 30, False, STONE)
    rise(cx, t, 4.2, 80, 850, "On 23 accounts from real judgments: 0 of 23 \u2192 8 of 23 verdicts", 30, False, STONE)

BOARD = [("PARISIMA 4B", 99.7), ("PARISIMA 4B, offline CPU", 95.7), ("DeepSeek V4 Flash + engine", 58.2),
         ("Qwen3.5-397B", 49.8), ("Nemotron SEA-LION 120B", 44.1), ("Gemma-4-31B", 39.1), ("GLM-5.3-flash", 38.1)]
def s_board(cx, t):
    bg(cx, MIST); kicker(cx, t, "A laptop model beats the giants")
    rise(cx, t, 0.3, 80, 220, "Exact last day, all 299 held-out cases, 7 languages", 34, True)
    for i, (name, v) in enumerate(BOARD):
        p = ease_io((t - 0.8 - i * 0.18) / 1.2)
        y = 290 + i * 86
        text(cx, 80, y + 36, name, 26 if i > 1 else 28, i < 2, OX if i < 2 else SLATE, clamp((t - 0.6 - i * 0.18) / 0.4))
        wbar = 380 * v / 100 * p
        rrect(cx, 470, y + 8, wbar, 42, 8, OX if i < 2 else (0x9A, 0x92, 0x8A))
        if p > 0.05: text(cx, 470 + wbar + 14, y + 39, f"{v * p:.1f}%", 28, True, OX if i < 2 else INK, p)

def s_adaption(cx, t):
    bg(cx, MIST); kicker(cx, t, "Built on Adaption")
    rows = [("Forge + Blueprint", "the Limitation Act itself read into training data, under PARISIMA's rules"),
            ("Invent + Expand", "sets in all 22 scheduled languages and 22,631 translated rows, every label audited"),
            ("Visualize", "found rewrites changed the legal article in 34% of rows"),
            ("AutoScientist", "21 runs, a 2B to 120B size study, and the released 4B reader"),
            ("The finding", "the AI judge preferred a model 44 points worse; the engine caught it")]
    for i, (a, b) in enumerate(rows):
        st = 0.2 + i * 0.6
        p = prog(t, st, 0.6)
        if p <= 0: continue
        y = 235 + i * 140
        cx.set_source_rgba(*rgb(BRASS, p)); cx.rectangle(80, y - 36, 8, 96 * p); cx.fill()
        text(cx, 115 + (1 - p) * 40, y, a, 42, True, OX, p)
        for k, ln in enumerate(lines_of(cx, b, 28, 860)[:2]):
            text(cx, 115 + (1 - p) * 40, y + 42 + k * 34, ln, 28, False, SLATE, p)

def s_offline(cx, t):
    bg(cx, INK); kicker(cx, t, "Private and open", BRASS)
    p = prog(t, 0.4, 0.8)
    cx.save(); cx.translate(540, 420); s = 0.85 + 0.15 * p; cx.scale(s, s)
    rrect(cx, -230, -150, 460, 290, 18, (0x33, 0x2E, 0x2A), p)
    rrect(cx, -205, -125, 410, 240, 8, (0x12, 0x10, 0x0F), p)
    rrect(cx, -290, 140, 580, 26, 10, (0x4A, 0x44, 0x3F), p)
    if t > 1.2:
        lines = ["$ PARISIMA --file account.txt", "reading on CPU ...", "Last day to file: 04.04.2016", "Verdict: in time"]
        shown = int((t - 1.2) * 14)
        k = 0
        for i, ln in enumerate(lines):
            if shown <= k: break
            part = ln[:max(0, shown - k)]
            cx.select_font_face("DejaVu Sans Mono"); cx.set_font_size(22); cx.set_source_rgba(*rgb((0x9F, 0xE0, 0x9F) if i >= 2 else STONE))
            cx.move_to(-185, -80 + i * 44); cx.show_text(part); k += len(ln) + 4
    cx.restore()
    rise(cx, t, 1.0, 540, 690, "Runs offline on a laptop CPU.", 50, True, WHITE, "center")
    rise(cx, t, 1.6, 540, 750, "A client's account never leaves the lawyer's machine.", 30, False, STONE, "center")
    rise(cx, t, 2.6, 540, 860, "Open weights · training data · PARISIMA-Bench · reproducible notebook", 26, False, BRASS, "center")

def s_end(cx, t):
    bg(cx, OX)
    p = prog(t, 0.2, 0.9)
    cx.save(); cx.translate(540, 470); cx.scale(0.9 + 0.1 * p, 0.9 + 0.1 * p)
    text(cx, 0, 0, "PARISIMA", 130, True, WHITE, p, "center"); cx.restore()
    rise(cx, t, 0.8, 540, 560, "Is it too late to go to court? Now you know.", 34, False, STONE, "center")
    rise(cx, t, 1.4, 540, 700, "Built on Adaption  ·  @Adaption  @HackCulture", 34, False, WHITE, "center")
    rise(cx, t, 1.8, 540, 760, "#AdaptiveIntelligenceChallenge", 34, True, BRASS, "center")

SCENES = [
    (5.0, s_title, [(0.0, "In India, a civil case filed even one day late is dismissed.")]),
    (8.5, s_problem, [(0.0, "Nearly 5 crore cases are pending, and every one must first clear the Limitation Act."), (4.6, "Getting the last day right is the first job in every new matter.")]),
    (15.0, s_pipeline, [(0.0, "A client describes the dispute in any of 7 Indian languages."), (3.2, "A 4 billion parameter model, trained with Adaption, reads it into a case file."), (7.0, "A guard checks every date against the client's own words."),
                        (10.2, "Then a rule engine counts the days the way the Act does,"), (12.8, "and writes the note a lawyer keeps on file.")]),
    (8.0, s_danger, [(0.0, "When AI models do the date arithmetic themselves, they make 201 dangerous errors."), (4.6, "When they only read, and the engine counts: 33.")]),
    (6.0, s_proof, [(0.0, "The engine matches 26 of 26 real Supreme Court and Delhi court verdicts."), (3.2, "And a guard stops wrong deadlines before a lawyer sees them.")]),
    (8.0, s_train, [(0.0, "Training is what makes it work: the untrained 4B model gets 0 of 299 last days right."), (4.0, "After training on 1,927 engine-verified rows: 298 of 299.")]),
    (10.0, s_board, [(0.0, "On all 299 held-out cases the 4B reader gets the exact last day in 99.7%, and 95.7% offline on a laptop CPU."), (6.4, "The best of nine large hosted models got 58.2%.")]),
    (8.0, s_adaption, [(0.0, "Built end to end on Adaption: Forge, Invent, Expand, Visualize and AutoScientist,"), (4.2, "and every model chosen on the exact last day, not on a judge's preference.")]),
    (5.0, s_offline, [(0.0, "A client's account never leaves the lawyer's machine.")]),
    (4.5, s_end, [(0.0, "PARISIMA. Open weights on Hugging Face and Kaggle.")]),
]

def subtitle(cx, s, a):
    if a <= 0: return
    lines = lines_of(cx, s, 32, 900, True)
    h = 26 + 44 * len(lines)
    rrect(cx, 60, 1040 - h - 20, 960, h, 16, (0x10, 0x0E, 0x0C), 0.82 * a)
    for i, ln in enumerate(lines):
        text(cx, 540, 1040 - h + 22 + i * 44, ln, 32, True, WHITE, a, "center")

def frame_at(T):
    acc = 0
    for dur, fn, subs in SCENES:
        if T < acc + dur or fn is SCENES[-1][1]:
            t = T - acc
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(s)
            fn(cx, t)
            cur = [x for x in subs if x[0] <= t]
            if cur:
                st, txt = cur[-1]
                nxt = [x[0] for x in subs if x[0] > st] + [dur]
                a = min(clamp((t - st) / 0.25), clamp((nxt[0] - t) / 0.25))
                subtitle(cx, txt, a)
            fade = min(clamp(t / 0.35), clamp((dur - t) / 0.35)) if fn is not s_title else min(1.0, clamp((dur - t) / 0.35))
            if fade < 1:
                cx.set_source_rgba(0, 0, 0, 1 - fade); cx.paint()
            return s
        acc += dur

TOTAL = sum(d for d, _, _ in SCENES)
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for T in map(float, sys.argv[2:]):
            frame_at(T).write_to_png(f"still_{T:05.1f}.png")
    else:
        out = sys.argv[2]
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        n = int(TOTAL * FPS)
        for i in range(n):
            surf = frame_at(i / FPS); surf.flush()
            ff.stdin.write(bytes(surf.get_data())); surf.finish()
        ff.stdin.close(); ff.wait()
        print("frames", n, "seconds", TOTAL, "exit", ff.returncode)
