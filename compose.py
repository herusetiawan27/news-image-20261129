#!/usr/bin/env python3
"""Draw the 29 November 2026 'THE WORLD TODAY' front page, 1024x1024 PNG.

The six stories below all happened, or were first reported, on Sunday
29 November 2026, checked against dated reporting before drawing:
  LEAD  Spain votes in a snap election; the far right could enter national
        government for the first time since democracy returned (Reuters)
  2     Myanmar military airstrikes hit a wedding venue and a market,
        killing at least 30 (AFP)
  3     Taiwan's local vote splits; China says no result can stop
        reunification (Al Jazeera)
  4     Zelenskyy says Russia launched 1,960 drones and 1,600 guided bombs
        at Ukraine in the past week (ANI)
  5     Beach Boys co-founder Mike Love dies at 85 (Reuters / AP)
  6     Jordan church attack death toll rises to 10 (AFP)
Three editorial illustrations are drawn, each labelled ILLUSTRATION.

The page is built top to bottom inside a fixed budget of 1024 px: masthead
to 172, lead story to about 526, three-column middle row to about 751,
bottom row to about 960, and the source line at the foot. Headlines and
bodies are kept short so no panel runs past its frame.

Run with `python3 compose.py`; it writes entry.png beside itself. The
entrypoint (main.ts) re-verifies the PNG before shipping it, so this
script never runs at judging time.
"""
from PIL import Image, ImageDraw, ImageFont
import math

W = H = 1024
PAPER = (247, 242, 231)
INK = (20, 20, 20)
RED = (176, 42, 33)
GREY = (90, 90, 90)
RULE = (30, 30, 30)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

page = Image.new("RGB", (W, H), PAPER)
pen = ImageDraw.Draw(page)

def measure(text, face):
    return pen.textlength(text, font=face)

def centered(text, y, face, fill=INK):
    pen.text(((W - measure(text, face)) / 2, y), text, font=face, fill=fill)

def wrap_text(text, face, width):
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if measure(trial, face) <= width:
            current = trial
        else:
            lines.append(current); current = word
    if current:
        lines.append(current)
    return lines

def block(x, y, text, face, width, leading, fill=INK):
    for line in wrap_text(text, face, width):
        pen.text((x, y), line, font=face, fill=fill)
        y += leading
    return y

def head(x, y, text, face, width, leading):
    return block(x, y, text, face, width, leading)

def tag_illustration(x, y):
    face = font(SANS_BOLD, 13)
    label = "ILLUSTRATION"
    tag_w = measure(label, face) + 12
    pen.rectangle([x, y, x + tag_w, y + 20], fill=(20, 20, 20))
    pen.text((x + 6, y + 3), label, font=face, fill=(255, 255, 255))

def vote_art(ix, iy, iw, ih):
    """A polling station: red-yellow flag band, a ballot box, a ballot going in."""
    pen.rectangle([ix, iy, ix + iw, iy + ih], fill=(238, 232, 214))
    pen.rectangle([ix, iy, ix + iw, iy + 34], fill=(176, 42, 33))
    pen.rectangle([ix, iy + 34, ix + iw, iy + 68], fill=(240, 200, 60))
    pen.rectangle([ix, iy + 68, ix + iw, iy + 102], fill=(176, 42, 33))
    # ballot box
    bx0, by0, bw, bh = ix + 110, iy + 118, 132, 78
    pen.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(46, 96, 60))
    pen.polygon([(bx0 - 10, by0), (bx0 + bw // 2, by0 - 26),
                 (bx0 + bw + 10, by0)], fill=(34, 74, 46))
    pen.rectangle([bx0 + bw // 2 - 22, by0 - 22, bx0 + bw // 2 + 22, by0 - 14],
                  fill=(20, 20, 20))
    # a ballot sliding into the slot
    pen.polygon([(bx0 + bw // 2 - 16, by0 - 62), (bx0 + bw // 2 + 16, by0 - 62),
                 (bx0 + bw // 2 + 16, by0 - 20), (bx0 + bw // 2 - 16, by0 - 20)],
                fill=(255, 255, 255))
    pen.line([bx0 + bw // 2 - 10, by0 - 50, bx0 + bw // 2 + 10, by0 - 50],
             fill=RED, width=3)
    pen.line([bx0 + bw // 2 - 10, by0 - 40, bx0 + bw // 2 + 10, by0 - 40],
             fill=RED, width=3)
    # raised hands of voters at the sides
    for hx in (ix + 26, ix + 300):
        pen.ellipse([hx, iy + 150, hx + 18, iy + 168], fill=(60, 60, 60))
        pen.rectangle([hx + 2, iy + 168, hx + 16, iy + ih], fill=(60, 60, 60))
    pen.rectangle([ix, iy, ix + iw, iy + ih], outline=RULE, width=2)
    tag_illustration(ix + 8, iy + ih - 28)

def guitar_art(sx, sy, sw, sh):
    """A vinyl record and a guitar neck on a warm stage background."""
    pen.rectangle([sx, sy, sx + sw, sy + sh], fill=(238, 232, 214))
    # vinyl record
    cx, cy, cr = sx + 62, sy + sh // 2 + 6, 42
    pen.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(20, 20, 20))
    for r in (34, 26):
        pen.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 90, 90), width=1)
    pen.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(176, 42, 33))
    pen.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(247, 242, 231))
    # guitar neck rising to the right
    pen.polygon([(sx + 96, sy + sh - 14), (sx + 104, sy + 12),
                 (sx + 118, sy + 12), (sx + 112, sy + sh - 14)],
                fill=(120, 72, 32))
    pen.polygon([(sx + 100, sy + 2), (sx + 122, sy + 2),
                 (sx + 122, sy + 16), (sx + 100, sy + 16)], fill=(60, 40, 20))
    for k in range(4):
        pen.line([sx + 104 + k * 4, sy + 16, sx + 100 + k * 4, sy + sh - 16],
                 fill=(220, 220, 220), width=1)
    pen.rectangle([sx, sy, sx + sw, sy + sh], outline=RULE, width=2)
    tag_illustration(sx + 8, sy + sh - 28)

def church_art(mx, my, mw, mh):
    """A small church facade at dusk with a lit candle in front."""
    for i in range(mh):
        t = i / mh
        shade = (int(58 + 30 * t), int(56 + 28 * t), int(66 + 26 * t))
        pen.line([mx, my + i, mx + mw, my + i], fill=shade)
    # church body and roof
    pen.rectangle([mx + 30, my + 44, mx + mw - 30, my + mh], fill=(226, 218, 196))
    pen.polygon([(mx + 22, my + 46), (mx + mw // 2, my + 18),
                 (mx + mw - 22, my + 46)], fill=(120, 72, 32))
    pen.rectangle([mx + mw // 2 - 5, my + 4, mx + mw // 2 + 5, my + 20],
                  fill=(176, 42, 33))
    pen.line([mx + mw // 2 - 11, my + 10, mx + mw // 2 + 11, my + 10],
             fill=(176, 42, 33), width=3)
    # arched doorway and window, lit warm
    pen.rectangle([mx + mw // 2 - 10, my + mh - 34, mx + mw // 2 + 10, my + mh],
                  fill=(240, 200, 90))
    pen.ellipse([mx + mw // 2 - 10, my + mh - 44, mx + mw // 2 + 10, my + mh - 26],
                fill=(240, 200, 90))
    pen.rectangle([mx + 40, my + 58, mx + 56, my + 78], fill=(240, 200, 90))
    pen.rectangle([mx + mw - 56, my + 58, mx + mw - 40, my + 78], fill=(240, 200, 90))
    # candle flame in the foreground
    pen.rectangle([mx + mw - 34, my + mh - 26, mx + mw - 26, my + mh - 6],
                  fill=(247, 242, 231))
    pen.ellipse([mx + mw - 33, my + mh - 38, mx + mw - 27, my + mh - 26],
                fill=(255, 190, 60))
    pen.rectangle([mx, my, mx + mw, my + mh], outline=RULE, width=2)
    tag_illustration(mx + 8, my + mh - 28)

# ---------- frame ----------
pen.rectangle([14, 14, W - 14, H - 14], outline=RULE, width=3)
pen.rectangle([22, 22, W - 22, H - 22], outline=RULE, width=1)

# ---------- masthead ----------
centered("THE WORLD TODAY", 34, font(SERIF_BOLD, 64))
pen.line([40, 122, W - 40, 122], fill=RULE, width=3)
centered("SUNDAY 29 NOVEMBER 2026", 132, font(SANS_BOLD, 27), fill=RED)
pen.text((44, 138), "GLOBAL EDITION", font=font(SANS_BOLD, 15), fill=GREY)
side = "ONE DAY • SIX STORIES"
pen.text((W - 44 - measure(side, font(SANS_BOLD, 15)), 138), side,
         font=font(SANS_BOLD, 15), fill=GREY)
pen.line([40, 172, W - 40, 172], fill=RULE, width=1)

# ---------- lead story ----------
LX, LY = 44, 188
pen.text((LX, LY), "SPAIN  •  LEAD STORY", font=font(SANS_BOLD, 16), fill=RED)
hy = head(LX, LY + 26, "SPAIN VOTES AS FAR RIGHT EYES FIRST TASTE OF POWER",
          font(SERIF_BOLD, 35), 936, 44)
lead_body = ("Spaniards voted on Sunday in a snap election that could end Pedro Sánchez's eight years in office "
             "and bring the far right into national government for the first time since democracy returned. "
             "The People's Party leads at about 31%, with Vox, at 18%, holding the balance.")
body_end = block(LX, hy + 10, lead_body, font(SERIF, 19), 560, 27)

IX, IY, IW, IH = 628, hy + 6, 352, 210
vote_art(IX, IY, IW, IH)
lead_end = max(body_end, IY + IH + 8)

# ---------- middle row: three text stories ----------
MY = lead_end + 14
pen.line([40, MY - 8, W - 40, MY - 8], fill=RULE, width=2)
columns = [
    ("MYANMAR",
     "AIRSTRIKES KILL AT LEAST 30 AT WEDDING AND MARKET",
     "Three military airstrikes on Saturday killed at least 30 people, witnesses said. A wedding in "
     "Moe Bye was hit, killing 21, five of them children; a market in Mrauk-U, Rakhine state, killed "
     "nine more. (AFP)"),
    ("TAIWAN",
     "TAIWAN VOTE SPLIT AS CHINA VOWS REUNIFICATION",
     "The ruling DPP doubled its local wins to 10 of 22 races, while the KMT kept Taipei. Beijing said "
     "on Sunday that no election result could stop reunification. (Al Jazeera)"),
    ("UKRAINE",
     "ZELENSKYY: 1,960 DRONES AND 1,600 BOMBS IN A WEEK",
     "President Zelenskyy said on Sunday that Russia launched 1,960 drones, more than 1,600 guided "
     "bombs and eight missiles at Ukraine in the past week, hitting substations in five regions. (ANI)"),
]
cw, gap = 296, 24
mid_end = MY
for i, (kicker, heading, body) in enumerate(columns):
    x = 44 + i * (cw + gap)
    pen.text((x, MY), kicker, font=font(SANS_BOLD, 15), fill=RED)
    yy = head(x, MY + 24, heading, font(SANS_BOLD, 20), cw, 25)
    end = block(x, yy + 6, body, font(SANS, 15), cw, 21)
    mid_end = max(mid_end, end)
    if i:
        pen.line([x - gap // 2, MY, x - gap // 2, MY + 185],
                 fill=(160, 150, 130), width=1)
MID_END = mid_end + 6

# ---------- bottom row: Mike Love + Jordan ----------
BY = MID_END + 12
pen.line([40, BY - 6, W - 40, BY - 6], fill=RULE, width=2)
PW = 458
pen.text((44, BY), "UNITED STATES  •  MUSIC", font=font(SANS_BOLD, 15), fill=RED)
hy2 = head(44, BY + 24, "BEACH BOYS CO-FOUNDER MIKE LOVE DIES AT 85",
           font(SANS_BOLD, 20), PW, 25)
ROW = hy2 + 8
SX, SY, SW, SH = 44, ROW, 170, 100
guitar_art(SX, SY, SW, SH)
block(SX + SW + 16, ROW,
      "Mike Love, who co-wrote and sang lead on 'Surfin' USA' and 'California Girls' and was the Beach "
      "Boys' longtime frontman, died on Saturday. He was 85. (Reuters / AP)",
      font(SANS, 15), PW - SW - 16, 19)

GX = 44 + PW + 28
pen.text((GX, BY), "JORDAN  •  JUSTICE", font=font(SANS_BOLD, 15), fill=RED)
hy3 = head(GX, BY + 24, "JORDAN CHURCH ATTACK TOLL RISES TO 10",
           font(SANS_BOLD, 20), PW, 25)
ROW2 = hy3 + 8
MX, MY2, MW, MH = GX, ROW2, 170, 100
church_art(MX, MY2, MW, MH)
block(GX + MW + 16, ROW2,
      "The death toll from last month's attack on a church in Karak rose to 10 on Sunday after another "
      "wounded victim died. Three men were sentenced to death for the attack this month. (AFP)",
      font(SANS, 15), PW - MW - 16, 19)

# ---------- footer ----------
pen.line([40, H - 44, W - 40, H - 44], fill=RULE, width=2)
centered("Sources: Reuters • Associated Press • Agence France-Presse • Al Jazeera • ANI — every story reported on Sunday 29 November 2026",
         H - 35, font(SANS, 12), fill=GREY)

page.save("/home/hatch/workspace/makefun/news-image-20261129/repo/entry.png")
print("saved")
