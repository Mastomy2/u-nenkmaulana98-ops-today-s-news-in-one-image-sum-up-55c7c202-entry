#!/usr/bin/env python3
"""Draw the Monday 7 December 2026 world-news poster.

Renders one 1024x1024 PNG broadsheet front page (image.png) from the
12 verified stories in NEWS.md: two featured stories with illustrations,
a "today" strip of four events still to come, and a briefs band of six
weekend items clearly labelled as background.
Pure Pillow drawing (flat shapes + text) so the output is deterministic:
running it twice writes identical bytes.

Run:  python3 draw_poster.py   # writes image.png next to this file
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "image.png")

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY_LT = (38, 58, 96)
RED = (185, 28, 28)
GOLD = (201, 162, 39)
GREEN = (34, 139, 80)
GREEN_LT = (120, 200, 150)
DARK = (16, 22, 34)
GREY = (110, 110, 105)
RULE = (180, 172, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, color, width, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x, y, w, color=RULE, width=2):
    draw.line([(x, y), (x + w, y)], fill=color, width=width)


def tag(draw, x, y, text, bg=RED, fg=(255, 255, 255), size=15):
    fnt = F_SANS_B(size)
    tw = draw.textlength(text, font=fnt)
    pad = 8
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 12],
                           radius=4, fill=bg)
    draw.text((x + pad, y + 5), text, font=fnt, fill=fg)
    return x + tw + pad * 2


def draw_trading_scene(draw, x, y, w, h):
    """Night trading screen: dark board, rising green chart, tickers."""
    draw.rectangle([x, y, x + w, y + h], fill=DARK)
    # faint grid
    for gx in range(1, 8):
        gxpos = x + w * gx / 8
        draw.line([(gxpos, y + 8), (gxpos, y + h - 8)], fill=(32, 42, 60), width=1)
    for gy in range(1, 4):
        gypos = y + h * gy / 4
        draw.line([(x + 8, gypos), (x + w - 8, gypos)], fill=(32, 42, 60), width=1)
    # rising chart line
    pts = []
    for i in range(9):
        px = x + 16 + i * (w - 32) / 8
        py = y + h * (0.78 - 0.52 * (i / 8) ** 1.15) - (6 if i in (3, 6) else 0)
        pts.append((px, py))
    draw.line(pts, fill=GREEN_LT, width=5, joint="curve")
    # area fill under the line
    base = [(pts[0][0], y + h - 10)] + pts + [(pts[-1][0], y + h - 10)]
    draw.polygon(base, fill=(34, 139, 80))
    draw.line(pts, fill=(190, 240, 200), width=3, joint="curve")
    # arrow head at the top right
    ax, ay = pts[-1]
    draw.polygon([(ax - 14, ay + 2), (ax + 2, ay - 12), (ax + 2, ay + 12)],
                 fill=(190, 240, 200))
    # ticker chips (index names only — no invented figures)
    chips = ["NASDAQ", "NYSE ARCA", "S&P 500"]
    cx = x + 14
    for name in chips:
        fnt = F_SANS_B(13)
        tw = draw.textlength(name, font=fnt)
        draw.rounded_rectangle([cx, y + 12, cx + tw + 16, y + 34],
                               radius=4, fill=(38, 58, 96))
        draw.text((cx + 8, y + 17), name, font=fnt,
                  fill=(255, 255, 255))
        cx += tw + 26
    # clock: 02:00 UTC
    clock = "02:00 UTC"
    fnt = F_SANS_B(15)
    tw = draw.textlength(clock, font=fnt)
    draw.text((x + w - tw - 14, y + h - 28), clock, font=fnt, fill=GOLD)


def draw_ballot_scene(draw, x, y, w, h):
    """Ballot box with a paper going in, under a Mediterranean sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(168, 205, 226))
    # sun
    draw.ellipse([x + w - 66, y + 12, x + w - 18, y + 60], fill=(250, 214, 120))
    # distant hills
    draw.polygon([(x, y + h * 0.62), (x + w * 0.28, y + h * 0.44),
                  (x + w * 0.55, y + h * 0.62), (x + w, y + h * 0.50),
                  (x + w, y + h * 0.62)], fill=(122, 148, 122))
    # ground
    draw.rectangle([x, y + h * 0.62, x + w, y + h], fill=(222, 196, 150))
    # ballot box
    bx, by, bw, bh = x + w * 0.30, y + h * 0.48, w * 0.42, h * 0.40
    draw.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    draw.rectangle([bx - 8, by - 12, bx + bw + 8, by], fill=NAVY_LT)
    draw.rectangle([bx + bw * 0.28, by - 10, bx + bw * 0.72, by - 4],
                   fill=(255, 255, 255))
    # ballot paper sliding in
    px, py = bx + bw * 0.34, by - 58
    draw.polygon([(px, py), (px + 46, py - 6), (px + 52, py + 34),
                  (px + 6, py + 40)], fill=(255, 255, 255))
    draw.line([(px + 10, py + 10), (px + 38, py + 6)], fill=GREY, width=2)
    draw.line([(px + 10, py + 20), (px + 38, py + 16)], fill=GREY, width=2)
    # big check mark on the box front
    cx, cy = bx + bw * 0.5, by + bh * 0.52
    draw.line([(cx - 26, cy), (cx - 8, cy + 20), (cx + 30, cy - 22)],
              fill=GOLD, width=7, joint="curve")
    # small flags: two ballot slips at the base
    for i, fx in enumerate((0.06, 0.80)):
        sx = x + w * fx
        draw.polygon([(sx, y + h - 18), (sx + 34, y + h - 22),
                      (sx + 38, y + h - 4), (sx + 4, y + h)], fill=(255, 255, 255))


def masthead(draw):
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.rectangle([0, 118, W, 124], fill=GOLD)
    draw.text((24, 12), "THE WORLD IN ONE DAY", font=F_SANS_B(21), fill=GOLD)
    draw.text((24, 38), "MONDAY 7 DECEMBER 2026",
              font=F_SERIF_B(46), fill=(255, 255, 255))
    right = "ONE IMAGE  •  ONE DAY  •  THE WHOLE WORLD"
    tw = draw.textlength(right, font=F_SANS_B(15))
    draw.text((W - 24 - tw, 18), right, font=F_SANS_B(15), fill=(200, 210, 230))
    sub = "The day's world news, drawn in one picture — 7 December 2026"
    tw = draw.textlength(sub, font=F_SANS(15))
    draw.text((W - 24 - tw, 88), sub, font=F_SANS(15), fill=(200, 210, 230))


def lead_story(draw):
    x, y, w = 24, 136, 616
    draw_trading_scene(draw, x, y, w, 130)
    ty = y + 142
    tag(draw, x, ty, "LEAD  •  NEW YORK")
    ty += 38
    ty = para(draw, x, ty, "WALL STREET NEVER SLEEPS",
              F_SERIF_B(36), INK, w, leading=40)
    ty = para(draw, x, ty + 6,
              "US stocks begin trading 23 hours a day, five days a week — "
              "the first session opens at 02:00 UTC today. Asian investors "
              "can now trade American shares in their own working hours.",
              F_SANS(17), INK, w, leading=22)
    draw.text((x, ty + 8), "Nasdaq / NYSE Arca  •  7 December",
              font=F_SANS(13), fill=GREY)


def second_story(draw):
    x, y, w = 656, 136, 320
    draw_ballot_scene(draw, x, y, w, 130)
    ty = y + 142
    tag(draw, x, ty, "CYPRUS")
    ty += 38
    ty = para(draw, x, ty, "COUNT DECIDES CYPRUS NORTH",
              F_SERIF_B(27), INK, w, leading=31)
    ty = para(draw, x, ty + 6,
              "Turkish Cypriots voted Sunday for a new 50-seat assembly. "
              "Early counts put the centre-left CTP ahead on 42% — the "
              "final result lands today.",
              F_SANS(16), INK, w, leading=21)
    draw.text((x, ty + 8), "Yenidüzen / CNA  •  7 December",
              font=F_SANS(13), fill=GREY)


def today_strip(draw):
    x, y, w = 24, 572, 976
    draw.rectangle([x, y, x + w, y + 144], fill=NAVY)
    draw.text((x + 16, y + 10), "TODAY — STILL TO COME",
              font=F_SANS_B(17), fill=GOLD)
    items = [
        ("BERLIN", "Berlin hosts EU finance ministers to unlock private capital.",
         "DUE 13:30 GMT"),
        ("SEATTLE", "Monday Night Football: Dallas Cowboys at the defending champion Seahawks.",
         "DUE 20:15 ET"),
        ("NAROOMA", "Beach closures reviewed at 9 a.m. after Sunday's fatal shark attack.",
         "DUE 09:00 AEDT"),
        ("IPOH", "Three teachers to be charged over the SPM exam paper leak.",
         "DUE TODAY"),
    ]
    col_w = (w - 32) / 4
    for i, (kicker, body, due) in enumerate(items):
        cx = x + 16 + i * col_w
        if i:
            draw.line([(cx - 8, y + 40), (cx - 8, y + 132)], fill=NAVY_LT, width=2)
        draw.text((cx, y + 38), kicker, font=F_SANS_B(15), fill=GOLD)
        para(draw, cx, y + 60, body, F_SANS(14.5), (235, 238, 245),
             col_w - 18, leading=19)
        draw.text((cx, y + 118), due, font=F_SANS_B(13), fill=(255, 255, 255))


def briefs_band(draw):
    x, y = 24, 730
    draw.text((x, y), "FROM THE WEEKEND — BACKGROUND",
              font=F_SANS_B(18), fill=NAVY)
    rule(draw, x, y + 30, 976, color=NAVY, width=3)
    briefs = [
        ("Barrow wins a third term in Gambia — 39.3% to Darboe's 34.5%.",
         "Announced Sunday 6 Dec — Xinhua."),
        ("Israel kills Hamas military chief Nafiz Sobaih in a pre-dawn Gaza strike.",
         "Sunday 6 Dec — AP. Six dead in total."),
        ("15,000 gather at Bondi for the “We Are One” memorial.",
         "A man was arrested hours before — Sunday 6 Dec, AFP."),
        ("Verstappen steals the Abu Dhabi finale on the penultimate lap.",
         "Antonelli third, already champion — Sunday 6 Dec, F1."),
        ("Sri Lanka arrests 120 foreigners in a scam-centre raid.",
         "Chinese-backed tip-off — Sunday 6 Dec, AFP."),
        ("Hezbollah launches an open-ended “existence” campaign.",
         "Qassem vows protests — Saturday 5 Dec, Reuters."),
    ]
    col_w = 478
    for i, (head, body) in enumerate(briefs):
        cx = x + (i % 2) * (col_w + 20)
        cy = y + 46 + (i // 2) * 56
        draw.rectangle([cx, cy + 4, cx + 10, cy + 14], fill=RED)
        para(draw, cx + 18, cy, head, F_SANS_B(15), INK, col_w - 18, leading=19)
        draw.text((cx + 18, cy + 38), body, font=F_SANS(13.5), fill=(70, 70, 66))


def footer(draw):
    rule(draw, 24, 946, 976, color=RULE, width=2)
    draw.text((24, 958),
              "Sources: Nasdaq, NYSE Arca, Yenidüzen, CNA, Reuters, NFL/ESPN, "
              "NSW DPI, AAP, Xinhua, AP, AFP, Formula 1.  •  Compiled 7 Dec 2026, 02:45 WITA.",
              font=F_SANS(12.5), fill=GREY)
    draw.text((24, 980),
              "Every featured story is dated Monday 7 December 2026; weekend "
              "items are labelled background. See NEWS.md.",
              font=F_SANS(12.5), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    lead_story(draw)
    second_story(draw)
    today_strip(draw)
    briefs_band(draw)
    footer(draw)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
