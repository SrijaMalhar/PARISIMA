import cairocffi as cairo

W, H = 1200, 1200
INK, OX, BRASS, SLATE, MIST, STONE, WHITE = (0x1E, 0x1B, 0x18), (0x6B, 0x1F, 0x25), (0xA8, 0x83, 0x4A), (0x3B, 0x4A, 0x54), (0xF3, 0xF0, 0xED), (0xCF, 0xC8, 0xBF), (0xFF, 0xFF, 0xFF)
rgb = lambda c, a=1: (c[0] / 255, c[1] / 255, c[2] / 255, a)

s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
cx = cairo.Context(s)
cx.set_source_rgba(*rgb(MIST)); cx.paint()

def text(x, y, t, size, face="Inter", bold=False, color=INK, align="left", italic=False):
    cx.select_font_face(face, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(size); cx.set_source_rgba(*rgb(color))
    xb, yb, w, h, xa, ya = cx.text_extents(t)
    if align == "center": x = x - w / 2 - xb
    if align == "right": x = x - w - xb
    cx.move_to(x, y); cx.show_text(t)
    return w

def rrect(x, y, w, h, r, fill, stroke=None, lw=2):
    cx.new_sub_path()
    cx.arc(x + w - r, y + r, r, -1.5708, 0); cx.arc(x + w - r, y + h - r, r, 0, 1.5708)
    cx.arc(x + r, y + h - r, r, 1.5708, 3.1416); cx.arc(x + r, y + r, r, 3.1416, 4.7124); cx.close_path()
    cx.set_source_rgba(*rgb(fill)); cx.fill_preserve()
    if stroke: cx.set_source_rgba(*rgb(stroke)); cx.set_line_width(lw); cx.stroke()
    else: cx.new_path()

# header
text(80, 120, "PARISIMA", 64, "Crimson Text", True, OX)
text(80, 172, "Limitation reasoning for Indian civil cases", 30, "Crimson Text", False, INK, italic=True)
text(80, 222, "A late suit must be dismissed under Section 3 of the Limitation Act, 1963,", 22, "Inter", False, SLATE)
text(80, 252, "even if nobody objects. This system works out the last day, and shows why.", 22, "Inter", False, SLATE)

# flow
steps = [
    ("1", "A client's account", "English, Hindi, Marathi, Bengali, Tamil, Telugu or Kannada"),
    ("2", "Reader model", "a small model reads the story and writes a case file (to be trained with AutoScientist)"),
    ("3", "Case file", "article, the event that starts time, acknowledgments, payments, filing date"),
    ("4", "Reckoner", "a rule engine applies ss. 3, 4, 12, 14, 18, 19 and the COVID exclusion order"),
    ("5", "Last day and verdict", "with the section behind each step, or a question if a date is missing"),
]
y = 296
for i, (n, title, sub) in enumerate(steps):
    hl = i in (1, 3)
    rrect(80, y, 1040, 104, 14, WHITE, OX if hl else STONE, 3 if hl else 1.5)
    cx.set_source_rgba(*rgb(OX if hl else SLATE)); cx.arc(140, y + 52, 28, 0, 6.2832); cx.fill()
    text(140, y + 62, n, 28, "Crimson Text", True, WHITE, "center")
    text(196, y + 46, title, 30, "Crimson Text", True, INK)
    text(196, y + 80, sub, 20, "Inter", False, SLATE)
    if i < len(steps) - 1:
        cx.set_source_rgba(*rgb(BRASS)); cx.set_line_width(3)
        cx.move_to(140, y + 104); cx.line_to(140, y + 124); cx.stroke()
        cx.move_to(132, y + 116); cx.line_to(140, y + 125); cx.line_to(148, y + 116); cx.stroke()
    y += 124

# rule
text(600, y + 30, "The model never does date arithmetic. The engine never guesses a fact.", 26, "Crimson Text", True, OX, "center", italic=True)

# stats strip
y2 = y + 62
rrect(80, y2, 1040, 96, 14, INK)
stats = [("3,000", "gold-labelled cases"), ("15", "Schedule articles"), ("7", "languages"), ("4", "baseline models")]
for k, (big, small) in enumerate(stats):
    xc = 80 + 1040 * (k + 0.5) / 4
    text(xc, y2 + 50, big, 34, "Crimson Text", True, BRASS, "center")
    text(xc, y2 + 80, small, 18, "Inter", False, MIST, "center")

text(80, H - 40, "Srija Malhar", 20, "Inter", True, INK)
text(1120, H - 40, "Adaptive Intelligence Challenge  |  Adaption x HackCulture", 18, "Inter", False, SLATE, "right")
s.write_to_png("/home/claude/parisima/linkedin/parisima_linkedin.png")
print("ok", y2 + 96)
