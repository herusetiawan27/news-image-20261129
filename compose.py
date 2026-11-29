#!/usr/bin/env python3
"""Draw the front page for Sunday 29 November 2026 as a 1024x1024 PNG.

The page is a broadsheet: a masthead, one lead story with a picture, a
row of three shorter stories, a two-panel bottom row, and a source line
along the foot. Six stories appear, each one dated Sunday 29 November
2026 in the reporting it came from:

  lead     Spain's snap election, the far right near power (Reuters)
  column 1 Myanmar airstrikes on a wedding and a market (AFP)
  column 2 Taiwan's split local vote, Beijing's answer (Al Jazeera)
  column 3 Zelenskyy counts a week of drones and bombs (ANI)
  bottom 1 Mike Love of the Beach Boys dies at 85 (Reuters / AP)
  bottom 2 Jordan church attack toll reaches ten (AFP)

Layout is planned in pixels from the top: the masthead ends at y=172,
the lead block runs to roughly y=526, the three columns to roughly
y=751, the bottom row to roughly y=960, and the footer sits below that.
Every picture panel carries an ILLUSTRATION tag in its corner.
Running this file writes entry.png beside it; the entrypoint program
(main.ts) is what runs at judging time, and it only copies that file.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
CREAM = (247, 242, 231)
BLACK = (20, 20, 20)
CRIMSON = (176, 42, 33)
ASH = (90, 90, 90)
BORDER = (30, 30, 30)
PALE = (238, 232, 214)

SERIF_BLACK = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BLACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def typeface(path, points):
    return ImageFont.truetype(path, points)


class Sheet:
    """The page being drawn, with the text helpers the layout uses."""

    def __init__(self):
        self.img = Image.new("RGB", (SIDE, SIDE), CREAM)
        self.pen = ImageDraw.Draw(self.img)

    def width_of(self, text, face):
        return self.pen.textlength(text, font=face)

    def centred(self, text, top, face, fill=BLACK):
        left = (SIDE - self.width_of(text, face)) / 2
        self.pen.text((left, top), text, font=face, fill=fill)

    def wrapped(self, text, face, width):
        lines = []
        pending = ""
        for word in text.split():
            trial = f"{pending} {word}".strip()
            if self.width_of(trial, face) <= width:
                pending = trial
            else:
                lines.append(pending)
                pending = word
        if pending:
            lines.append(pending)
        return lines

    def paragraph(self, left, top, text, face, width, leading, fill=BLACK):
        y = top
        for line in self.wrapped(text, face, width):
            self.pen.text((left, y), line, font=face, fill=fill)
            y += leading
        return y

    def caption_tag(self, left, top):
        face = typeface(SANS_BLACK, 13)
        label = "ILLUSTRATION"
        tag_right = left + self.width_of(label, face) + 12
        self.pen.rectangle([left, top, tag_right, top + 20], fill=BLACK)
        self.pen.text((left + 6, top + 3), label, font=face,
                      fill=(255, 255, 255))


def ballot_scene(sheet, x0, y0, w, h):
    """Polling station: the Spanish flag as three bands over a ballot box."""
    pen = sheet.pen
    pen.rectangle([x0, y0, x0 + w, y0 + h], fill=PALE)
    pen.rectangle([x0, y0, x0 + w, y0 + 34], fill=CRIMSON)
    pen.rectangle([x0, y0 + 34, x0 + w, y0 + 68], fill=(240, 200, 60))
    pen.rectangle([x0, y0 + 68, x0 + w, y0 + 102], fill=CRIMSON)
    # the box itself, with a sloped lid and a dark slot
    box_x, box_y, box_w, box_h = x0 + 110, y0 + 118, 132, 78
    mid = box_x + box_w // 2
    pen.rectangle([box_x, box_y, box_x + box_w, box_y + box_h],
                  fill=(46, 96, 60))
    pen.polygon([(box_x - 10, box_y), (mid, box_y - 26),
                 (box_x + box_w + 10, box_y)], fill=(34, 74, 46))
    pen.rectangle([mid - 22, box_y - 22, mid + 22, box_y - 14], fill=BLACK)
    # the ballot paper, halfway into the slot, with two red marks
    pen.polygon([(mid - 16, box_y - 62), (mid + 16, box_y - 62),
                 (mid + 16, box_y - 20), (mid - 16, box_y - 20)],
                fill=(255, 255, 255))
    pen.line([mid - 10, box_y - 50, mid + 10, box_y - 50],
             fill=CRIMSON, width=3)
    pen.line([mid - 10, box_y - 40, mid + 10, box_y - 40],
             fill=CRIMSON, width=3)
    # voters at either side, a head and shoulders each
    for head_x in (x0 + 26, x0 + 300):
        pen.ellipse([head_x, y0 + 150, head_x + 18, y0 + 168],
                    fill=(60, 60, 60))
        pen.rectangle([head_x + 2, y0 + 168, head_x + 16, y0 + h],
                      fill=(60, 60, 60))
    pen.rectangle([x0, y0, x0 + w, y0 + h], outline=BORDER, width=2)
    sheet.caption_tag(x0 + 8, y0 + h - 28)


def record_scene(sheet, x0, y0, w, h):
    """A vinyl disc beside a guitar neck, for the music story."""
    pen = sheet.pen
    pen.rectangle([x0, y0, x0 + w, y0 + h], fill=PALE)
    # the record: black disc, two groove rings, red label, pale centre
    cx, cy = x0 + 62, y0 + h // 2 + 6
    pen.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=BLACK)
    for radius in (34, 26):
        pen.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                    outline=ASH, width=1)
    pen.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=CRIMSON)
    pen.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CREAM)
    # the neck, leaning up to the right, with its headstock and strings
    pen.polygon([(x0 + 96, y0 + h - 14), (x0 + 104, y0 + 12),
                 (x0 + 118, y0 + 12), (x0 + 112, y0 + h - 14)],
                fill=(120, 72, 32))
    pen.polygon([(x0 + 100, y0 + 2), (x0 + 122, y0 + 2),
                 (x0 + 122, y0 + 16), (x0 + 100, y0 + 16)],
                fill=(60, 40, 20))
    for k in range(4):
        pen.line([x0 + 104 + k * 4, y0 + 16, x0 + 100 + k * 4, y0 + h - 16],
                 fill=(220, 220, 220), width=1)
    pen.rectangle([x0, y0, x0 + w, y0 + h], outline=BORDER, width=2)
    sheet.caption_tag(x0 + 8, y0 + h - 28)


def chapel_scene(sheet, x0, y0, w, h):
    """A church front at dusk, windows lit, one candle in front."""
    pen = sheet.pen
    # dusk sky, lightening row by row towards the ground
    for row in range(h):
        t = row / h
        shade = (int(58 + 30 * t), int(56 + 28 * t), int(66 + 26 * t))
        pen.line([x0, y0 + row, x0 + w, y0 + row], fill=shade)
    centre = x0 + w // 2
    pen.rectangle([x0 + 30, y0 + 44, x0 + w - 30, y0 + h],
                  fill=(226, 218, 196))
    pen.polygon([(x0 + 22, y0 + 46), (centre, y0 + 18),
                 (x0 + w - 22, y0 + 46)], fill=(120, 72, 32))
    # the cross on the gable: an upright and a crossbar
    pen.rectangle([centre - 5, y0 + 4, centre + 5, y0 + 20], fill=CRIMSON)
    pen.line([centre - 11, y0 + 10, centre + 11, y0 + 10],
             fill=CRIMSON, width=3)
    # doorway with a rounded top, and two windows, all lit the same warm
    glow = (240, 200, 90)
    pen.rectangle([centre - 10, y0 + h - 34, centre + 10, y0 + h], fill=glow)
    pen.ellipse([centre - 10, y0 + h - 44, centre + 10, y0 + h - 26],
                fill=glow)
    pen.rectangle([x0 + 40, y0 + 58, x0 + 56, y0 + 78], fill=glow)
    pen.rectangle([x0 + w - 56, y0 + 58, x0 + w - 40, y0 + 78], fill=glow)
    # candle and flame at the lower right
    pen.rectangle([x0 + w - 34, y0 + h - 26, x0 + w - 26, y0 + h - 6],
                  fill=CREAM)
    pen.ellipse([x0 + w - 33, y0 + h - 38, x0 + w - 27, y0 + h - 26],
                fill=(255, 190, 60))
    pen.rectangle([x0, y0, x0 + w, y0 + h], outline=BORDER, width=2)
    sheet.caption_tag(x0 + 8, y0 + h - 28)


def build_page():
    sheet = Sheet()
    pen = sheet.pen

    # double-ruled frame around the whole page
    pen.rectangle([14, 14, SIDE - 14, SIDE - 14], outline=BORDER, width=3)
    pen.rectangle([22, 22, SIDE - 22, SIDE - 22], outline=BORDER, width=1)

    # masthead: title, rule, dateline, and the two small side notes
    sheet.centred("THE WORLD TODAY", 34, typeface(SERIF_BLACK, 64))
    pen.line([40, 122, SIDE - 40, 122], fill=BORDER, width=3)
    sheet.centred("SUNDAY 29 NOVEMBER 2026", 132,
                  typeface(SANS_BLACK, 27), fill=CRIMSON)
    pen.text((44, 138), "GLOBAL EDITION",
             font=typeface(SANS_BLACK, 15), fill=ASH)
    side_note = "ONE DAY • SIX STORIES"
    side_face = typeface(SANS_BLACK, 15)
    pen.text((SIDE - 44 - sheet.width_of(side_note, side_face), 138),
             side_note, font=side_face, fill=ASH)
    pen.line([40, 172, SIDE - 40, 172], fill=BORDER, width=1)

    # lead story: kicker, headline, text on the left, picture on the right
    lead_x, lead_y = 44, 188
    pen.text((lead_x, lead_y), "SPAIN  •  LEAD STORY",
             font=typeface(SANS_BLACK, 16), fill=CRIMSON)
    head_bottom = sheet.paragraph(
        lead_x, lead_y + 26,
        "SPAIN VOTES AS FAR RIGHT EYES FIRST TASTE OF POWER",
        typeface(SERIF_BLACK, 35), 936, 44)
    lead_text = (
        "Spaniards voted on Sunday in a snap election that could end "
        "Pedro Sánchez's eight years in office and bring the far right "
        "into national government for the first time since democracy "
        "returned. The People's Party leads at about 31%, with Vox, at "
        "18%, holding the balance."
    )
    text_bottom = sheet.paragraph(lead_x, head_bottom + 10, lead_text,
                                  typeface(SERIF_PLAIN, 19), 560, 27)
    art_x, art_y, art_w, art_h = 628, head_bottom + 6, 352, 210
    ballot_scene(sheet, art_x, art_y, art_w, art_h)
    lead_bottom = max(text_bottom, art_y + art_h + 8)

    # middle row: three text columns under a rule, dividers between them
    mid_y = lead_bottom + 14
    pen.line([40, mid_y - 8, SIDE - 40, mid_y - 8], fill=BORDER, width=2)
    stories = [
        ("MYANMAR",
         "AIRSTRIKES KILL AT LEAST 30 AT WEDDING AND MARKET",
         "Three military airstrikes on Saturday killed at least 30 "
         "people, witnesses said. A wedding in Moe Bye was hit, killing "
         "21, five of them children; a market in Mrauk-U, Rakhine "
         "state, killed nine more. (AFP)"),
        ("TAIWAN",
         "TAIWAN VOTE SPLIT AS CHINA VOWS REUNIFICATION",
         "The ruling DPP doubled its local wins to 10 of 22 races, "
         "while the KMT kept Taipei. Beijing said on Sunday that no "
         "election result could stop reunification. (Al Jazeera)"),
        ("UKRAINE",
         "ZELENSKYY: 1,960 DRONES AND 1,600 BOMBS IN A WEEK",
         "President Zelenskyy said on Sunday that Russia launched "
         "1,960 drones, more than 1,600 guided bombs and eight "
         "missiles at Ukraine in the past week, hitting substations "
         "in five regions. (ANI)"),
    ]
    col_w, col_gap = 296, 24
    mid_bottom = mid_y
    for index, (kicker, heading, body) in enumerate(stories):
        x = 44 + index * (col_w + col_gap)
        pen.text((x, mid_y), kicker,
                 font=typeface(SANS_BLACK, 15), fill=CRIMSON)
        head_end = sheet.paragraph(x, mid_y + 24, heading,
                                   typeface(SANS_BLACK, 20), col_w, 25)
        end = sheet.paragraph(x, head_end + 6, body,
                              typeface(SANS_PLAIN, 15), col_w, 21)
        mid_bottom = max(mid_bottom, end)
        if index:
            divider_x = x - col_gap // 2
            pen.line([divider_x, mid_y, divider_x, mid_y + 185],
                     fill=(160, 150, 130), width=1)

    # bottom row: two panels, each a small picture with text beside it
    bot_y = mid_bottom + 6 + 12
    pen.line([40, bot_y - 6, SIDE - 40, bot_y - 6], fill=BORDER, width=2)
    panel_w = 458

    pen.text((44, bot_y), "UNITED STATES  •  MUSIC",
             font=typeface(SANS_BLACK, 15), fill=CRIMSON)
    love_head_end = sheet.paragraph(
        44, bot_y + 24, "BEACH BOYS CO-FOUNDER MIKE LOVE DIES AT 85",
        typeface(SANS_BLACK, 20), panel_w, 25)
    love_row = love_head_end + 8
    record_scene(sheet, 44, love_row, 170, 100)
    sheet.paragraph(
        44 + 170 + 16, love_row,
        "Mike Love, who co-wrote and sang lead on 'Surfin' USA' and "
        "'California Girls' and was the Beach Boys' longtime frontman, "
        "died on Saturday. He was 85. (Reuters / AP)",
        typeface(SANS_PLAIN, 15), panel_w - 170 - 16, 19)

    right_x = 44 + panel_w + 28
    pen.text((right_x, bot_y), "JORDAN  •  JUSTICE",
             font=typeface(SANS_BLACK, 15), fill=CRIMSON)
    jordan_head_end = sheet.paragraph(
        right_x, bot_y + 24, "JORDAN CHURCH ATTACK TOLL RISES TO 10",
        typeface(SANS_BLACK, 20), panel_w, 25)
    jordan_row = jordan_head_end + 8
    chapel_scene(sheet, right_x, jordan_row, 170, 100)
    sheet.paragraph(
        right_x + 170 + 16, jordan_row,
        "The death toll from last month's attack on a church in Karak "
        "rose to 10 on Sunday after another wounded victim died. Three "
        "men were sentenced to death for the attack this month. (AFP)",
        typeface(SANS_PLAIN, 15), panel_w - 170 - 16, 19)

    # footer: a rule, then the source line centred under it
    pen.line([40, SIDE - 44, SIDE - 40, SIDE - 44], fill=BORDER, width=2)
    sheet.centred(
        "Sources: Reuters • Associated Press • Agence France-Presse • "
        "Al Jazeera • ANI — every story reported on Sunday 29 November 2026",
        SIDE - 35, typeface(SANS_PLAIN, 12), fill=ASH)

    return sheet.img


if __name__ == "__main__":
    target = Path(__file__).with_name("entry.png")
    build_page().save(target)
    print("saved")
