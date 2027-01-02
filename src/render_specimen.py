"""
Aun Sans (อุ่น แซนส์) — Visual Specimen & Proof Sheet Renderer (HarfBuzz + Pillow)

Generates two high-resolution PNG proofs:
  1. specimen/proof_dating_ui.png  — Mixed Thai/English dating app UI & shaping stress tests
  2. specimen/proof_glyph_grid.png — Full character table (Latin + all 44 Thai consonants + vowels/digits)
"""

from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SPEC = ROOT / "specimen"
SPEC.mkdir(parents=True, exist_ok=True)

LIGHT_TTF = str(DIST / "AunSans-Light.ttf")
REG_TTF = str(DIST / "AunSans-Regular.ttf")
SB_TTF = str(DIST / "AunSans-SemiBold.ttf")
BOLD_TTF = str(DIST / "AunSans-Bold.ttf")


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size, layout_engine=ImageFont.Layout.RAQM)


def render_dating_ui_proof() -> pathlib.Path:
    W, H = 1440, 1780
    img = Image.new("RGB", (W, H), "#fdf8f5")
    draw = ImageDraw.Draw(img)

    # Header card
    draw.rounded_rectangle([48, 42, W - 48, 250], radius=28, fill="#fff3f6", outline="#efd6dd", width=2)
    f_hero = load_font(SB_TTF, 64)
    f_sub = load_font(REG_TTF, 28)
    f_h2 = load_font(SB_TTF, 34)
    f_body = load_font(REG_TTF, 28)
    f_body_sb = load_font(SB_TTF, 28)
    f_small = load_font(REG_TTF, 22)
    f_big = load_font(REG_TTF, 52)
    f_big_sb = load_font(SB_TTF, 52)

    draw.text((88, 66), "Aun Sans  อุ่น แซนส์  ♥", font=f_hero, fill="#2b2124")
    draw.text((88, 168), "Harmonized Crisp Humanist Latin & Modern Loopless Thai (Light 300 to Bold 700)", font=f_sub, fill="#8b5a68")

    y = 285
    # Bilingual Mixed Harmony Lines
    draw.text((64, y), "1. Mixed Thai + English Bilingual Harmony (Optical Size & Weight Match)", font=f_h2, fill="#d95d78")
    y += 58
    lines = [
        (f_big_sb, "It's a Match! ใจตรงกันแล้ว ♥"),
        (f_big, "Say hi to พลอย — อุ่นใจทุกคำคุย"),
        (f_body_sb, "Ploy (พลอย), 26  •  2.4 km away  •  ออนไลน์เมื่อสักครู่"),
        (f_body, "ชอบจิบกาแฟช้าๆ วันอาทิตย์ ฟังเพลงอินดี้ แล้วเดินเล่นริมแม่น้ำยามเย็น"),
        (f_body, "Looking for someone warm, kind & playful for cozy weekend coffee dates."),
    ]
    for fnt, txt in lines:
        draw.text((64, y), txt, font=fnt, fill="#2b2124")
        y += int(fnt.size * 1.48)

    y += 22
    # Thai OpenType Shaping Stress Test Card
    draw.rounded_rectangle([48, y, W - 48, y + 320], radius=24, fill="#ffffff", outline="#eddcd6", width=2)
    draw.text((82, y + 26), "2. Thai OpenType Shaping Verification (ccmp / mark / mkmk)", font=f_h2, fill="#3f8a8c")
    shaping_rows = [
        ("SARA AM (ำ → ํ + า):  น้ำ  ค่ำ  จำ  สำคัญ  รำลึก  ตำนาน", f_big),
        ("Stacked Tones (mkmk): พี่ กี้ คืนนี้ ปิ๊ง ฝันดี ฟิน ผู้หญิง อุ่น", load_font(REG_TTF, 46)),
        ("Removable Foot & Low:  หญิง  ฐาน  กตัญญู  ฎีกา  ฏัก  ฤๅษี", f_body_sb),
    ]
    sy = y + 86
    for txt, fnt in shaping_rows:
        draw.text((82, sy), txt, font=fnt, fill="#2b2124")
        sy += int(fnt.size * 1.45)

    y += 352
    # Dating App Chat UI Mockup
    draw.text((64, y), "3. Live Dating App Chat & Profile Preview (15px-24px UI Scale @ 2x Retina)", font=f_h2, fill="#d95d78")
    y += 56

    # Left phone card: Chat
    px0, py0, px1, py1 = 64, y, 710, y + 500
    draw.rounded_rectangle([px0, py0, px1, py1], radius=34, fill="#ffffff", outline="#e7cfd7", width=3)
    draw.rounded_rectangle([px0, py0, px1, py0 + 106], radius=34, fill="#d95d78")
    draw.rectangle([px0, py0 + 68, px1, py0 + 106], fill="#d95d78")
    draw.text((px0 + 30, py0 + 22), "Ploy (พลอย), 26 ♥", font=load_font(SB_TTF, 32), fill="#ffffff")
    draw.text((px0 + 30, py0 + 66), "Matched today • 2.4 km away", font=f_small, fill="#ffe7ed")

    # Incoming bubble
    draw.rounded_rectangle([px0 + 26, py0 + 132, px1 - 95, py0 + 258], radius=22, fill="#faf1ec", outline="#eddcd6", width=2)
    draw.text((px0 + 48, py0 + 152), "Hi! ดีใจที่ได้ Match กันนะคะ", font=f_body, fill="#2b2124")
    draw.text((px0 + 48, py0 + 196), "ร้านกาแฟแถวอารีย์ชื่ออะไรเอ่ย?", font=f_body, fill="#2b2124")

    # Outgoing bubble
    draw.rounded_rectangle([px0 + 95, py0 + 282, px1 - 26, py0 + 412], radius=22, fill="#d95d78")
    draw.text((px0 + 118, py0 + 302), "สวัสดีครับพลอย! ชื่อร้าน Warm Cup", font=f_body, fill="#ffffff")
    draw.text((px0 + 118, py0 + 348), "คืนนี้ว่างไหม ไปนั่งคุยกันได้นะ", font=f_body, fill="#ffffff")
    draw.text((px1 - 215, py0 + 432), "อ่านแล้ว • 21:42", font=f_small, fill="#8e7880", features=["tnum"])

    # Right card: Features & Sizes
    rx0, ry0, rx1, ry1 = 746, y, W - 48, y + 500
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=34, fill="#ffffff", outline="#e7cfd7", width=3)
    draw.text((rx0 + 32, ry0 + 28), "Weight & Optical Feature Check", font=f_h2, fill="#6c465c")
    sample_sizes = [
        (LIGHT_TTF, 32, "Light 300: ความรัก & Romance"),
        (REG_TTF, 32, "Regular 400: ความรัก & Romance"),
        (SB_TTF, 32, "SemiBold 600: ความรัก & Romance"),
        (BOLD_TTF, 32, "Bold 700: ความรัก & ÅØŁ Ế ฿"),
        (REG_TTF, 24, "Default: a ล ส ร  |  0123456789  21:45"),
        (REG_TTF, 24, "ss01 + tnum: a ล ส ร  |  0123456789  21:45"),
        (REG_TTF, 22, "Tiếng Việt: Nguyễn Thị Phượng • Cà phê"),
        (REG_TTF, 20, "Small UI: อุ่นใจทุกข้อความ • Send a warm hello ♥"),
        (BOLD_TTF, 20, "Small Bold: ใจตรงกันแล้ว! อะไร ใคร ไร้ โป้ (j)"),
    ]
    ry = ry0 + 82
    for idx, (fp, sz, txt) in enumerate(sample_sizes):
        fnt = load_font(fp, sz)
        feats = ["ss01", "tnum"] if idx == 5 else None
        draw.text((rx0 + 32, ry), txt, font=fnt, fill="#2b2124", features=feats)
        ry += int(sz * 1.48) + 6

    out = SPEC / "proof_dating_ui.png"
    img.save(out)
    return out


def render_glyph_grid_proof() -> pathlib.Path:
    W, H = 1520, 1780
    img = Image.new("RGB", (W, H), "#ffffff")
    draw = ImageDraw.Draw(img)

    f_title = load_font(SB_TTF, 34)
    f_cell = load_font(REG_TTF, 50)
    f_cell_sb = load_font(SB_TTF, 50)
    f_lbl = load_font(REG_TTF, 18)

    draw.text((48, 30), "Aun Sans Regular — Full Character Inventory Proof (Latin + Thai)", font=f_title, fill="#2b2124")

    sections = [
        ("Latin Uppercase & Lowercase", "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"),
        ("Latin Digits & Punctuation", "0123456789!@#$%^&*()-_=+[]{}|;:'\",.<>?/–—‘’“”•…€×♥"),
        ("All 44 Thai Consonants (ก–ฮ)", "กขฃคฅฆงจฉชซฌญฎฏฐฑฒณดตถทธนบปผฝพฟภมยรลวศษสหฬอฮ"),
        ("Thai Vowels, Marks (with ก base), Punctuation & Digits",
         ["เ", "แ", "โ", "ใ", "ไ", "ะ", "า", "ำ", "ๅ", "ฤ", "ฦ",
          "กั", "กิ", "กี", "กึ", "กื", "ก็", "ก์", "กํ", "กุ", "กู",
          "ก่", "ก้", "ก๊", "ก๋", "กี้", "ปิ๊", "น้ำ", "ญุ", "ฐุ",
          "ฯ", "ๆ", "฿", "๏", "๚", "๛",
          "๐", "๑", "๒", "๓", "๔", "๕", "๖", "๗", "๘", "๙"]),
    ]

    y = 95
    cols = 13
    cell_w = (W - 96) // cols
    cell_h = 84

    for title, items in sections:
        draw.text((48, y), title, font=load_font(SB_TTF, 24), fill="#d95d78")
        y += 38
        seq = list(items) if isinstance(items, str) else items
        for idx, ch in enumerate(seq):
            r = idx // cols
            c = idx % cols
            x0 = 48 + c * cell_w
            y0 = y + r * cell_h
            draw.rectangle([x0, y0, x0 + cell_w - 4, y0 + cell_h - 4], outline="#f0e4e0", fill="#fffdfb")
            # Baseline guide
            draw.line([x0 + 6, y0 + 62, x0 + cell_w - 10, y0 + 62], fill="#f4dde3", width=1)
            draw.text((x0 + 18, y0 + 10), ch, font=f_cell, fill="#2b2124")
        rows = (len(seq) + cols - 1) // cols
        y += rows * cell_h + 24

    out = SPEC / "proof_glyph_grid.png"
    img.save(out)
    return out


if __name__ == "__main__":
    p1 = render_dating_ui_proof()
    p2 = render_glyph_grid_proof()
    print("Rendered proofs:")
    print(" ", p1)
    print(" ", p2)
