import cairocffi as cairo, math
W = H = 1080
INK, OX, BRASS, SLATE, MIST, STONE, WHITE = (0x1E,0x1B,0x18),(0x6B,0x1F,0x25),(0xA8,0x83,0x4A),(0x3B,0x4A,0x54),(0xF3,0xF0,0xED),(0xCF,0xC8,0xBF),(0xFF,0xFF,0xFF)
rgb = lambda c, a=1: (c[0]/255, c[1]/255, c[2]/255, a)
def new(bg=MIST):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(s)
    cx.set_source_rgba(*rgb(bg)); cx.paint(); return s, cx
def text(cx, x, y, t, size, bold=False, color=INK, align="left", face="Inter"):
    cx.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(size); cx.set_source_rgba(*rgb(color))
    xb, yb, w, h, xa, ya = cx.text_extents(t)
    if align == "center": x = x - w/2 - xb
    cx.move_to(x, y); cx.show_text(t); return w
def wrap(cx, x, y, t, size, maxw, lh=1.35, **k):
    cx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if k.get("bold") else cairo.FONT_WEIGHT_NORMAL); cx.set_font_size(size)
    line = ""
    for w in t.split():
        test = (line + " " + w).strip()
        if cx.text_extents(test)[2] > maxw and line:
            text(cx, x, y, line, size, **k); y += size * lh; line = w
        else: line = test
    if line: text(cx, x, y, line, size, **k); y += size * lh
    return y
def rrect(cx, x, y, w, h, r, fill):
    cx.new_sub_path(); cx.arc(x+w-r, y+r, r, -math.pi/2, 0); cx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    cx.arc(x+r, y+h-r, r, math.pi/2, math.pi); cx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); cx.close_path()
    cx.set_source_rgba(*rgb(fill)); cx.fill()
def footer(cx, n, dark=False):
    c = STONE if dark else SLATE
    text(cx, 80, 1010, "PARISIMA  ·  Adaptive Intelligence Challenge 2026  ·  built on Adaption", 22, color=c)
    text(cx, 1000, 1010, f"{n}/9", 22, color=c)
def kicker(cx, t, color=OX): text(cx, 80, 150, t.upper(), 26, bold=True, color=color)

S = []
# 1 title
s, cx = new(INK)
text(cx, 80, 150, "ADAPTIVE INTELLIGENCE CHALLENGE 2026", 26, bold=True, color=BRASS)
text(cx, 80, 420, "Is it too late", 104, bold=True, color=WHITE)
text(cx, 80, 540, "to go to court?", 104, bold=True, color=WHITE)
wrap(cx, 80, 660, "PARISIMA reads a client's account in 7 Indian languages and computes the last day to file under the Limitation Act, 1963.", 38, 920, color=STONE)
text(cx, 80, 900, "Srija Malhar  ·  B.Tech CSE, Jain University", 30, color=BRASS)
footer(cx, 1, True); S.append(s)
# 2 problem
s, cx = new()
kicker(cx, "The problem")
text(cx, 80, 330, "~5 crore", 150, bold=True, color=OX)
text(cx, 80, 400, "cases pending in Indian courts (NJDG, 2026)", 34, color=SLATE)
y = wrap(cx, 80, 540, "Every civil case must first clear the Limitation Act. File one day late and the court must dismiss it, even if no one objects (Section 3).", 44, 920, bold=True)
wrap(cx, 80, y + 40, "16 articles, different clocks, exclusions, restarts and a Supreme Court COVID-19 order. Getting the date right is the first job in every new matter.", 34, 920, color=SLATE)
footer(cx, 2); S.append(s)
# 3 how it works
s, cx = new()
kicker(cx, "How it works")
steps = [("Client's account", "English, Hindi, Marathi, Tamil, Telugu, Kannada, Bengali"),
         ("4B reader (Qwen3.5-4B)", "Trained with Adaption AutoScientist; writes the case file"),
         ("Grounding guard", "Every date must appear in the client's own words"),
         ("Reckoner", "Deterministic Limitation Act engine: 16 articles, Sections 3 to 19"),
         ("Limitation note", "Last day, every step, and what to do next")]
y = 230
for i, (a, b) in enumerate(steps):
    rrect(cx, 80, y, 920, 128, 18, WHITE if i % 2 == 0 else (0xEA, 0xE5, 0xE0))
    text(cx, 115, y + 55, f"{i+1}", 44, bold=True, color=OX)
    text(cx, 175, y + 52, a, 36, bold=True)
    wrap(cx, 175, y + 96, b, 25, 790, color=SLATE)
    y += 148
footer(cx, 3); S.append(s)
# 4 demo screenshot
s, cx = new()
kicker(cx, "Every step, shown")
img = cairo.ImageSurface.create_from_png("demo.png")
sc = min(920 / img.get_width(), 600 / img.get_height())
cx.save(); cx.translate(80, 200); cx.scale(sc, sc); cx.set_source_surface(img, 0, 0); cx.paint(); cx.restore()
wrap(cx, 80, 200 + img.get_height() * sc + 60, "The live demo counts the days the way the Act does, shows each rule it applied, and writes a note for the file.", 34, 920, color=SLATE)
footer(cx, 4); S.append(s)
# 5 evidence
s, cx = new(INK)
kicker(cx, "Checked against real courts", BRASS)
nums = [("11 / 11", "real Supreme Court and Delhi High Court verdicts matched by the engine"),
        ("36 → 5", "wrong deadlines from 9 hosted AI models after the grounding guard"),
        ("33 → 3", "deadlines giving a client more time than the law allows"),
        ("0 / 299", "correct case files wrongly flagged by the guard")]
y = 290
for a, b in nums:
    text(cx, 80, y, a, 76, bold=True, color=WHITE)
    wrap(cx, 430, y - 30, b, 30, 570, color=STONE)
    y += 175
footer(cx, 5, True); S.append(s)
# 6 baseline
s, cx = new()
kicker(cx, "Even large models struggle")
text(cx, 80, 330, "58.2%", 150, bold=True, color=OX)
wrap(cx, 80, 420, "is the best exact last day any of 9 large hosted models reached on 299 test accounts.", 40, 920, bold=True)
wrap(cx, 80, 600, "When models do the date arithmetic themselves, they make 201 dangerous errors. When they only read and the engine counts, 33: an 84% drop. That is the whole design of PARISIMA.", 34, 920, color=SLATE)
footer(cx, 6); S.append(s)
# 7 adaption
s, cx = new()
kicker(cx, "Built on Adaption")
rows = [("Invent", "5 jobs, 11,580 rows, measured row by row"), ("Adaptive Data", "2 datasets, 3,317 verified rows"),
        ("Visualize", "found the rewrites changed the legal article in 34% of rows"), ("AutoScientist", "5 training runs, including an ablation on the rewrites")]
y = 250
for a, b in rows:
    text(cx, 80, y, a, 48, bold=True, color=OX)
    wrap(cx, 80, y + 50, b, 32, 920, color=SLATE)
    y += 165
footer(cx, 7); S.append(s)
# 8 offline + open
s, cx = new(INK)
kicker(cx, "Private and open", BRASS)
wrap(cx, 80, 320, "Runs offline on a laptop CPU.", 64, 920, bold=True, color=WHITE)
wrap(cx, 80, 430, "A client's privileged account never has to leave the lawyer's machine.", 36, 920, color=STONE)
wrap(cx, 80, 640, "Open weights on Hugging Face and Kaggle, the training data, PARISIMA-Bench, and a notebook that reproduces every number.", 36, 920, color=STONE)
footer(cx, 8, True); S.append(s)
# 9 close
s, cx = new(OX)
text(cx, 540, 470, "PARISIMA", 130, bold=True, color=WHITE, align="center")
text(cx, 540, 560, "Limitation Act, 1963  ·  7 Indian languages", 36, color=STONE, align="center")
text(cx, 540, 700, "Built on Adaption  ·  @Adaption  @HackCulture", 34, color=WHITE, align="center")
text(cx, 540, 760, "#AdaptiveIntelligenceChallenge", 34, bold=True, color=BRASS, align="center")
footer(cx, 9, True); S.append(s)
for i, s in enumerate(S, 1):
    s.write_to_png(f"s{i}.png")
print(len(S), "slides")
