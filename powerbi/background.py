"""Draw the page background (sidebar, icon tiles, card frames, titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout is in 1280x720 canvas units; drawn at 2x, saved at exactly 1280x720
(Power BI shows a background image at its pixel size).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F4F6FA", "#1E293B", "#FFFFFF", "#E2E6EE"
TEXT, MUTED, ACCENT = "#0F172A", "#64748B", "#14B8A6"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168
TILES = {"A": (216, 180, 628, 264), "B": (856, 180, 408, 264),
         "C": (216, 456, 388, 248), "D": (616, 456, 648, 248)}
KPIS = [("🏥", "#14B8A6", "Nursing Homes"), ("📆", "#3B82F6", "Nurse Hrs / Resident"),
        ("🌙", "#8B5CF6", "Weekend Nurse Hrs"), ("🩺", "#F97066", "Weekend RN Hours"),
        ("💸", "#F59E0B", "Total Fines")]
TITLES = {"A": "The Sawtooth · Nurse Hours per Resident by Day of Week",
          "B": "14,690 Nursing Homes · by Overall Star Rating",
          "C": "Nurse Hours per Resident by Ownership",
          "D": "Top 6 States by Total Fines"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, base=(255, 255, 255), k=0.16):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + b * (1 - k)) for a, b in zip(c, base))


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([820 * S, -280 * S, 1420 * S, 240 * S], fill="#D3EEF0")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, verdict card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=ACCENT, r=10, outline=None)
d.text((38 * S, 40 * S), "🩺", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Sawtooth", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "US nursing-home staffing", font=f(FONT, 10), fill="#94A3B8")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#94A3B8")
box(d, 12, 116, 172, 36, fill="#2A3A55", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill="#2DD4BF")
d.text((36 * S, 134 * S), "📉", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "Staffing Overview", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 520, 172, 184, fill="#25334B", r=12, outline="#33435E")
d.text((24 * S, 534 * S), "THE FINDING", font=f(BOLD, 9), fill="#2DD4BF")
d.text((24 * S, 552 * S), "Every weekend, registered\nnurse hours per resident\nfall by about 43% across\nUS nursing homes, while\nresidents need the same care.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 648 * S), "14.7M daily payroll rows\n2017 Q1 - 2019 Q3\nData: CMS PBJ, Care Compare\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#94A3B8", spacing=3 * S)

# Header.
d.text((216 * S, 18 * S), "Who Staffs America's Nursing Homes on Weekends?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 46 * S), "Nurse staffing, star ratings and fines · CMS data for 14,690 facilities",
       font=f(FONT, 11), fill=MUTED)
box(d, 1064, 18, 200, 44)                             # slicer slot

# KPI cards: tinted icon tile + label; the value is a Power BI card at (x+64, y+34).
for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 14, 104, 40, 40, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 14) * S, 164 * S, (x + 186) * S, 166 * S], S, fill=color)
    d.text(((x + 34) * S, 124 * S), icon, font=f(EMOJI, 18), embedded_color=True, anchor="mm")
    d.text(((x + 66) * S, 94 * S), label, font=f(FONT, 11), fill=MUTED)

# Chart tiles with baked titles; the visual goes at (x+8, y+36, w-16, h-44).
for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 13), fill=TEXT)

im.save("powerbi/bg_sawtooth@2x.png", dpi=(192, 192))  # sharp: use in an Image visual (Fit), not as canvas background
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_sawtooth.png", dpi=(96, 96))
print("ok")
