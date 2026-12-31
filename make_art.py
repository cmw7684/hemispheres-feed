#!/usr/bin/env python3
"""Draw The Weeks Podcast artwork.

  python3 make_art.py                  -> cover.jpg (square podcast art) and scene.png (16:9 background for episode scenes)
  python3 make_art.py word --date 2026-12-07 --word "ebullient" --pos "adjective" \
        --pron "ih-BUL-ee-uhnt" --definition "Cheerful and full of energy." \
        --example "She was ebullient after the good news."
                                       -> words/2026-12-07.png (the Word of the Week card) and records it in words.json
  python3 make_art.py recap --date 2026-12-11
                                       -> words/recap-2026-12-11.png listing that Monday-to-Friday week's words
"""
import argparse, json, os, textwrap
from datetime import date, timedelta
from PIL import Image, ImageDraw, ImageFont

NAVY = (16, 27, 51)
NAVY2 = (26, 41, 74)
CREAM = (246, 240, 228)
GOLD = (214, 165, 76)
MUTED = (160, 172, 196)
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def centre(d, W, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def week_strip(d, cx, y, cell, gap, highlight=None):
    """Seven little calendar squares: the 'week' motif."""
    days = "MTWTFSS"
    total = 7 * cell + 6 * gap
    x0 = cx - total / 2
    for i, ch in enumerate(days):
        x = x0 + i * (cell + gap)
        on = highlight is None or i == highlight
        d.rounded_rectangle([x, y, x + cell, y + cell], radius=cell // 6,
                            fill=GOLD if on and highlight is not None else NAVY2,
                            outline=GOLD, width=max(2, cell // 18))
        fnt = f(SANS_B, int(cell * 0.45))
        w = d.textlength(ch, font=fnt)
        d.text((x + (cell - w) / 2, y + cell * 0.22), ch, font=fnt,
               fill=NAVY if on and highlight is not None else CREAM)


def cover():
    W = 1400
    img = Image.new("RGB", (W, W), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 60, W - 60, W - 60], outline=GOLD, width=6)
    week_strip(d, W / 2, 300, 120, 22, highlight=None)
    centre(d, W, 580, "THE WEEKS", f(SERIF_B, 158), CREAM)
    centre(d, W, 800, "PODCAST", f(SANS_B, 110), GOLD)
    centre(d, W, 1030, "A daily briefing for Christy", f(SERIF_I, 58), MUTED)
    img.save("cover.jpg", quality=92)

    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([50, 50, W - 50, H - 50], outline=GOLD, width=5)
    week_strip(d, W / 2, 230, 110, 20)
    centre(d, W, 440, "THE WEEKS", f(SERIF_B, 180), CREAM)
    centre(d, W, 670, "PODCAST", f(SANS_B, 100), GOLD)
    img.save("scene.png")


def load_words():
    try:
        with open("words.json") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return []


def wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def word_card(a):
    os.makedirs("words", exist_ok=True)
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([50, 50, W - 50, H - 50], outline=GOLD, width=5)
    centre(d, W, 110, "WORD OF THE WEEK", f(SANS_B, 54), GOLD)
    size = 190
    while d.textlength(a.word, font=f(SERIF_B, size)) > W - 260 and size > 80:
        size -= 6
    centre(d, W, 230, a.word, f(SERIF_B, size), CREAM)
    sub = f"{a.pos}  ·  {a.pron}" if a.pron else a.pos
    centre(d, W, 250 + size + 30, sub, f(SERIF_I, 52), MUTED)
    y = 250 + size + 140
    fnt = f(SERIF, 54)
    for line in wrap(d, a.definition, fnt, W - 360):
        centre(d, W, y, line, fnt, CREAM)
        y += 72
    y += 30
    fnt = f(SERIF_I, 46)
    for line in wrap(d, "“" + a.example + "”", fnt, W - 400):
        centre(d, W, y, line, fnt, GOLD)
        y += 62
    out = f"words/{a.date}.png"
    img.save(out)
    words = [w for w in load_words() if w["date"] != a.date]
    words.append({"date": a.date, "word": a.word, "pos": a.pos, "pron": a.pron,
                  "definition": a.definition, "example": a.example})
    words.sort(key=lambda w: w["date"])
    with open("words.json", "w") as fh:
        json.dump(words, fh, indent=2)
    print(out)


def recap(a):
    os.makedirs("words", exist_ok=True)
    day = date.fromisoformat(a.date)
    monday = day - timedelta(days=day.weekday())
    week = [w for w in load_words() if monday.isoformat() <= w["date"] <= (monday + timedelta(days=4)).isoformat()]
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([50, 50, W - 50, H - 50], outline=GOLD, width=5)
    centre(d, W, 100, "THIS WEEK'S WORDS", f(SANS_B, 58), GOLD)
    y = 230
    for w in week:
        dname = date.fromisoformat(w["date"]).strftime("%A")
        d.text((170, y + 14), dname, font=f(SANS, 40), fill=MUTED)
        d.text((520, y), w["word"], font=f(SERIF_B, 76), fill=CREAM)
        short = w["definition"]
        fnt = f(SERIF_I, 36)
        line = wrap(d, short, fnt, 1250)
        d.text((520, y + 92), line[0] + ("…" if len(line) > 1 else ""), font=fnt, fill=GOLD)
        y += 160
    out = f"words/recap-{a.date}.png"
    img.save(out)
    print(out, f"({len(week)} words)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd")
    w = sub.add_parser("word")
    for k in ("date", "word", "pos", "definition", "example"):
        w.add_argument("--" + k, required=True)
    w.add_argument("--pron", default="")
    r = sub.add_parser("recap")
    r.add_argument("--date", required=True)
    a = p.parse_args()
    if a.cmd == "word":
        word_card(a)
    elif a.cmd == "recap":
        recap(a)
    else:
        cover()
