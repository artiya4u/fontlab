"""
Aun Sans (อุ่น แซนส์) — 4-Screen Romantic Dating App UI Showcase Renderer

Renders a high-resolution PNG showcase (specimen/ui_examples.png) featuring
four real-world mobile dating app screens set exclusively in Aun Sans Regular
and SemiBold with real HarfBuzz Thai+English shaping:
  1. Onboarding / Welcome Hero
  2. Profile Discovery Card
  3. "It's a Match!" Celebration
  4. Bilingual Chat Conversation
"""

from __future__ import annotations

import pathlib
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SPEC = ROOT / "specimen"
SPEC.mkdir(parents=True, exist_ok=True)

REG_TTF = str(DIST / "AunSans-Regular.ttf")
SB_TTF = str(DIST / "AunSans-SemiBold.ttf")


def fnt(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(SB_TTF if bold else REG_TTF, size=size, layout_engine=ImageFont.Layout.RAQM)


def draw_vertical_gradient(
    img: Image.Image,
    box: Tuple[int, int, int, int],
    top_rgb: Tuple[int, int, int],
    bot_rgb: Tuple[int, int, int],
    radius: int = 0,
) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * t)
        gd.line([(0, y), (w, y)], fill=(r, g, b, 255))
    if radius > 0:
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
        img.paste(grad, (x0, y0), mask)
    else:
        img.paste(grad, (x0, y0))


def text_w(draw: ImageDraw.ImageDraw, txt: str, font: ImageFont.FreeTypeFont, features=None) -> int:
    bbox = draw.textbbox((0, 0), txt, font=font, features=features)
    return bbox[2] - bbox[0]


def draw_centered(draw: ImageDraw.ImageDraw, cx: int, y: int, txt: str, font: ImageFont.FreeTypeFont, fill: str, features=None) -> None:
    w = text_w(draw, txt, font, features=features)
    draw.text((cx - w // 2, y), txt, font=font, fill=fill, features=features)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    txt: str,
    font: ImageFont.FreeTypeFont,
    bg: str,
    fg: str,
    pad_x: int = 16,
    pad_y: int = 7,
    outline: Optional[str] = None,
) -> int:
    tw = text_w(draw, txt, font)
    h = int(font.size * 1.45) + pad_y * 2
    w = tw + pad_x * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg, outline=outline, width=2 if outline else 0)
    draw.text((x + pad_x, y + pad_y), txt, font=font, fill=fg)
    return w


def draw_phone_shell(img: Image.Image, draw: ImageDraw.ImageDraw, x0: int, y0: int, pw: int, ph: int, bg: str = "#fffaf8", dark: bool = False) -> None:
    # Subtle drop shadow
    draw.rounded_rectangle([x0 + 6, y0 + 12, x0 + pw + 6, y0 + ph + 12], radius=44, fill="#ebd9d4")
    # Outer bezel
    draw.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=44, fill="#261c20")
    # Inner screen
    m = 10
    draw.rounded_rectangle([x0 + m, y0 + m, x0 + pw - m, y0 + ph - m], radius=36, fill=bg)
    # Dynamic island notch
    nw, nh = 96, 22
    cx = x0 + pw // 2
    draw.rounded_rectangle([cx - nw // 2, y0 + m + 10, cx + nw // 2, y0 + m + 10 + nh], radius=11, fill="#1f161a")
    # Status bar time
    st_col = "#fff5f7" if dark else "#4a393f"
    draw.text((x0 + 32, y0 + m + 10), "21:42", font=fnt(True, 16), fill=st_col, features=["tnum"])
    draw.text((x0 + pw - 74, y0 + m + 10), "5G", font=fnt(True, 15), fill=st_col)


def render_ui_showcase() -> pathlib.Path:
    W, H = 1760, 1040
    img = Image.new("RGB", (W, H), "#fbf3ef")
    draw = ImageDraw.Draw(img)

    # Soft header
    draw.text((56, 36), "Aun Sans  อุ่น แซนส์  —  Dating App UI Showcase ♥", font=fnt(True, 40), fill="#2b2124")
    draw.text((56, 94), "Bilingual Crisp Humanist Latin + Modern Loopless Thai (ไม่มีหัว) across onboarding, discovery, match & chat", font=fnt(False, 22), fill="#7e666e")

    pw, ph = 390, 810
    gap = 30
    start_x = (W - (4 * pw + 3 * gap)) // 2
    y0 = 158
    m = 10

    # ==================================================================
    # SCREEN 1: ONBOARDING / WELCOME HERO
    # ==================================================================
    sx = start_x
    draw_phone_shell(img, draw, sx, y0, pw, ph, bg="#fff8f6", dark=True)
    draw_vertical_gradient(img, (sx + m, y0 + m, sx + pw - m, y0 + 505), (229, 98, 128), (242, 162, 134), radius=34)
    # Re-draw notch & status bar over gradient
    cx1 = sx + pw // 2
    draw.rounded_rectangle([cx1 - 48, y0 + m + 10, cx1 + 48, y0 + m + 32], radius=11, fill="#1f161a")
    draw.text((sx + 32, y0 + m + 10), "21:42", font=fnt(True, 16), fill="#ffffff", features=["tnum"])
    draw.text((sx + pw - 74, y0 + m + 10), "5G", font=fnt(True, 15), fill="#ffffff")

    # Decorative warm translucent circles & heart emblem
    draw.ellipse([cx1 - 74, y0 + 96, cx1 + 74, y0 + 244], fill="#f2849c", outline="#ffd4df", width=3)
    draw_centered(draw, cx1, y0 + 138, "♥", fnt(True, 68), "#ffffff")
    draw_centered(draw, cx1, y0 + 266, "Aun Love", fnt(True, 36), "#ffffff")
    draw_centered(draw, cx1, y0 + 320, "เจอคนที่ใช่ ในจังหวะที่อุ่นใจ", fnt(True, 22), "#fff3f6")
    draw_centered(draw, cx1, y0 + 360, "Warm & genuine connections", fnt(False, 19), "#ffe5ec")
    draw_centered(draw, cx1, y0 + 392, "for meaningful everyday romance.", fnt(False, 19), "#ffe5ec")

    # Bottom white card area
    draw.rounded_rectangle([sx + m, y0 + 458, sx + pw - m, y0 + ph - m], radius=32, fill="#ffffff")
    draw_centered(draw, cx1, y0 + 488, "เริ่มต้นเรื่องราวดีๆ วันนี้", fnt(True, 24), "#2b2124")
    draw_centered(draw, cx1, y0 + 528, "Start your story in Thai or English", fnt(False, 17), "#7b666d")

    # Primary CTA button
    draw.rounded_rectangle([sx + 34, y0 + 578, sx + pw - 34, y0 + 636], radius=29, fill="#d95d78")
    draw_centered(draw, cx1, y0 + 592, "เริ่มค้นหาคนรู้ใจ →", fnt(True, 21), "#ffffff")

    # Secondary button
    draw.rounded_rectangle([sx + 34, y0 + 652, sx + pw - 34, y0 + 708], radius=28, fill="#faf1ec", outline="#ebd7d1", width=2)
    draw_centered(draw, cx1, y0 + 667, "Sign in with Phone", fnt(True, 19), "#4a393f")

    draw_centered(draw, cx1, y0 + 736, "ปลอดภัย • ยืนยันตัวตนจริง 100%", fnt(False, 14), "#947e85")
    draw_centered(draw, cx1, y0 + 760, "By continuing, you agree to our Terms.", fnt(False, 13), "#a69299")

    # ==================================================================
    # SCREEN 2: PROFILE DISCOVERY CARD
    # ==================================================================
    sx = start_x + (pw + gap) * 1
    cx2 = sx + pw // 2
    draw_phone_shell(img, draw, sx, y0, pw, ph, bg="#fffaf8", dark=False)

    # Top app bar
    draw.text((sx + 28, y0 + 54), "Discover", font=fnt(True, 24), fill="#2b2124")
    draw.text((sx + 144, y0 + 57), "• อุ่นใจ", font=fnt(True, 20), fill="#d95d78")
    draw_pill(draw, sx + pw - 118, y0 + 52, "อารีย์", fnt(True, 15), "#f9e4ea", "#a83755", pad_x=14, pad_y=5)

    # Photo card area (warm twilight gradient illustration)
    card_box = (sx + 24, y0 + 102, sx + pw - 24, y0 + 392)
    draw_vertical_gradient(img, card_box, (242, 168, 150), (142, 74, 104), radius=26)
    # Soft warm bokeh circles
    draw.ellipse([sx + 56, y0 + 128, sx + 148, y0 + 220], fill="#f8beaa")
    draw.ellipse([sx + 230, y0 + 146, sx + 340, y0 + 256], fill="#e6929b")
    # Verified badge
    draw_pill(draw, sx + 40, y0 + 120, "Verified • ยืนยันแล้ว", fnt(True, 13), "#fff5f7", "#b53c5b", pad_x=12, pad_y=4)
    # Name & age over card bottom
    draw.text((sx + 42, y0 + 298), "Ploy (พลอย), 26 ♥", font=fnt(True, 28), fill="#ffffff")
    draw.text((sx + 42, y0 + 344), "2.4 km away • อารีย์, กรุงเทพฯ", font=fnt(False, 16), fill="#ffecef", features=["tnum"])

    # Prompt card
    draw.rounded_rectangle([sx + 24, y0 + 408, sx + pw - 24, y0 + 566], radius=22, fill="#ffffff", outline="#efe0da", width=2)
    draw.text((sx + 42, y0 + 424), "เดทแรกในฝันของฉันคือ...", font=fnt(True, 16), fill="#d95d78")
    draw.text((sx + 42, y0 + 456), "จิบกาแฟช้าๆ วันอาทิตย์ ฟังเพลง", font=fnt(False, 19), fill="#2b2124")
    draw.text((sx + 42, y0 + 488), "อินดี้ แล้วเดินเล่นริมแม่น้ำยามเย็น", font=fnt(False, 19), fill="#2b2124")
    draw.text((sx + 42, y0 + 524), "Slow coffee & sunset river walks.", font=fnt(False, 16), fill="#7b666d")

    # Interest chips
    draw.text((sx + 28, y0 + 582), "Interests • ความสนใจ", font=fnt(True, 15), fill="#7b666d")
    px, py = sx + 24, y0 + 612
    for tag in ("Café Hopping", "ฟังเพลงอินดี้", "Film"):
        px += draw_pill(draw, px, py, tag, fnt(True, 14), "#f9e8ec", "#9c3551", pad_x=12, pad_y=5) + 8
    px, py = sx + 24, y0 + 654
    for tag in ("ทาสแมว", "Sunday Brunch", "อุ่นใจ"):
        px += draw_pill(draw, px, py, tag, fnt(True, 14), "#faf1ec", "#5e464e", pad_x=12, pad_y=5, outline="#ecd8d1") + 8

    # Floating Action Buttons (Pass / Super / Heart)
    btn_y = y0 + 738
    draw.ellipse([cx2 - 116, btn_y - 30, cx2 - 56, btn_y + 30], fill="#ffffff", outline="#ebd7d1", width=2)
    draw_centered(draw, cx2 - 86, btn_y - 16, "×", fnt(True, 28), "#8c747c")
    draw.ellipse([cx2 - 36, btn_y - 36, cx2 + 36, btn_y + 36], fill="#d95d78")
    draw_centered(draw, cx2, btn_y - 20, "♥", fnt(True, 34), "#ffffff")
    draw.ellipse([cx2 + 56, btn_y - 30, cx2 + 116, btn_y + 30], fill="#ffffff", outline="#ebd7d1", width=2)
    draw_centered(draw, cx2 + 86, btn_y - 15, "★", fnt(True, 24), "#e8927c") if False else draw_centered(draw, cx2 + 86, btn_y - 16, "+", fnt(True, 26), "#e8927c")

    # ==================================================================
    # SCREEN 3: "IT'S A MATCH!" CELEBRATION
    # ==================================================================
    sx = start_x + (pw + gap) * 2
    cx3 = sx + pw // 2
    draw_phone_shell(img, draw, sx, y0, pw, ph, bg="#2c1922", dark=True)
    draw_vertical_gradient(img, (sx + m, y0 + m, sx + pw - m, y0 + ph - m), (104, 42, 68), (217, 93, 120), radius=34)
    # Re-draw notch & status bar
    draw.rounded_rectangle([cx3 - 48, y0 + m + 10, cx3 + 48, y0 + m + 32], radius=11, fill="#1f161a")
    draw.text((sx + 32, y0 + m + 10), "21:42", font=fnt(True, 16), fill="#ffffff", features=["tnum"])
    draw.text((sx + pw - 74, y0 + m + 10), "5G", font=fnt(True, 15), fill="#ffffff")

    draw_centered(draw, cx3, y0 + 96, "NEW CONNECTION", fnt(True, 14), "#ffd4df")
    draw_centered(draw, cx3, y0 + 124, "It's a Match!", fnt(True, 42), "#ffffff")
    draw_centered(draw, cx3, y0 + 184, "ใจตรงกันแล้ว ♥", fnt(True, 32), "#ffe7ed")

    # Overlapping avatars
    draw.ellipse([cx3 - 118, y0 + 258, cx3 + 8, y0 + 384], fill="#f7b29c", outline="#ffffff", width=4)
    draw.ellipse([cx3 - 8, y0 + 258, cx3 + 118, y0 + 384], fill="#f28aa4", outline="#ffffff", width=4)
    draw_centered(draw, cx3 - 56, y0 + 306, "Ploy", fnt(True, 22), "#ffffff")
    draw_centered(draw, cx3 + 56, y0 + 306, "Beam", fnt(True, 22), "#ffffff")
    # Center heart badge
    draw.ellipse([cx3 - 26, y0 + 350, cx3 + 26, y0 + 402], fill="#ffffff")
    draw_centered(draw, cx3, y0 + 362, "♥", fnt(True, 26), "#d95d78")

    draw_centered(draw, cx3, y0 + 428, "คุณและพลอยต่างก็ถูกใจกัน", fnt(True, 20), "#ffffff")
    draw_centered(draw, cx3, y0 + 462, "ลองส่งข้อความทักทายก่อนไหม?", fnt(False, 17), "#ffe4eb")

    # Quick icebreaker chips
    draw.rounded_rectangle([sx + 28, y0 + 516, sx + pw - 28, y0 + 570], radius=18, fill="#8a3554", outline="#f39ab0", width=2)
    draw_centered(draw, cx3, y0 + 531, "“ร้านกาแฟโปรดแถวอารีย์คือร้านไหน?”", fnt(False, 16), "#ffffff")

    draw.rounded_rectangle([sx + 28, y0 + 584, sx + pw - 28, y0 + 638], radius=18, fill="#8a3554", outline="#f39ab0", width=2)
    draw_centered(draw, cx3, y0 + 599, "“Hi Ploy! Love your film photos”", fnt(False, 16), "#ffffff")

    # Primary white CTA
    draw.rounded_rectangle([sx + 32, y0 + 668, sx + pw - 32, y0 + 726], radius=29, fill="#ffffff")
    draw_centered(draw, cx3, y0 + 683, "ส่งข้อความทักทาย →", fnt(True, 20), "#c84766")
    draw_centered(draw, cx3, y0 + 746, "Keep Swiping • ดูโปรไฟล์ต่อ", fnt(False, 16), "#ffe3ea")

    # ==================================================================
    # SCREEN 4: BILINGUAL CHAT CONVERSATION
    # ==================================================================
    sx = start_x + (pw + gap) * 3
    cx4 = sx + pw // 2
    draw_phone_shell(img, draw, sx, y0, pw, ph, bg="#fffaf8", dark=False)

    # Chat Header
    draw.rounded_rectangle([sx + m, y0 + m, sx + pw - m, y0 + 132], radius=34, fill="#ffffff")
    draw.rectangle([sx + m, y0 + 96, sx + pw - m, y0 + 132], fill="#ffffff")
    draw.line([sx + m, y0 + 132, sx + pw - m, y0 + 132], fill="#f0e0da", width=2)
    draw.rounded_rectangle([cx4 - 48, y0 + m + 10, cx4 + 48, y0 + m + 32], radius=11, fill="#1f161a")
    draw.text((sx + 32, y0 + m + 10), "21:42", font=fnt(True, 16), fill="#4a393f", features=["tnum"])
    draw.text((sx + pw - 74, y0 + m + 10), "5G", font=fnt(True, 15), fill="#4a393f")

    # Avatar + Name
    draw.ellipse([sx + 28, y0 + 62, sx + 82, y0 + 116], fill="#f28aa4")
    draw_centered(draw, sx + 55, y0 + 76, "P", fnt(True, 24), "#ffffff")
    draw.text((sx + 96, y0 + 62), "Ploy (พลอย) ♥", font=fnt(True, 21), fill="#2b2124")
    draw.text((sx + 96, y0 + 93), "ออนไลน์เมื่อสักครู่ • Active now", font=fnt(False, 14), fill="#3f8a8c")

    # Date divider
    draw_centered(draw, cx4, y0 + 150, "วันนี้ • Today", fnt(True, 13), "#9c858d")

    # Bubble 1 (Incoming)
    draw.rounded_rectangle([sx + 24, y0 + 184, sx + pw - 68, y0 + 278], radius=22, fill="#ffffff", outline="#eedbd4", width=2)
    draw.text((sx + 40, y0 + 198), "Hi! ดีใจที่ได้ Match กันนะคะ", font=fnt(False, 18), fill="#2b2124")
    draw.text((sx + 40, y0 + 232), "ร้านกาแฟแถวอารีย์ชื่ออะไรเอ่ย?", font=fnt(False, 18), fill="#2b2124")
    draw.text((sx + 34, y0 + 284), "21:40", font=fnt(False, 13), fill="#9c858d", features=["tnum"])

    # Bubble 2 (Outgoing)
    draw.rounded_rectangle([sx + 68, y0 + 314, sx + pw - 24, y0 + 412], radius=22, fill="#d95d78")
    draw.text((sx + 84, y0 + 328), "สวัสดีครับพลอย! ชื่อ Warm Cup", font=fnt(False, 18), fill="#ffffff")
    draw.text((sx + 84, y0 + 364), "บรรยากาศอุ่นๆ เพลงเพราะมาก", font=fnt(False, 18), fill="#ffffff")
    draw.text((sx + pw - 134, y0 + 418), "อ่านแล้ว 21:41", font=fnt(False, 13), fill="#9c858d", features=["tnum"])

    # Bubble 3 (Incoming - stacked Thai tones test!)
    draw.rounded_rectangle([sx + 24, y0 + 448, sx + pw - 62, y0 + 544], radius=22, fill="#ffffff", outline="#eedbd4", width=2)
    draw.text((sx + 40, y0 + 462), "น่าไปจังเลย! พรุ่งนี้บ่ายว่างไหม", font=fnt(False, 18), fill="#2b2124")
    draw.text((sx + 40, y0 + 498), "ไปดื่มน้ำหวาน & Coffee กันนะ", font=fnt(False, 18), fill="#2b2124")
    draw.text((sx + 34, y0 + 550), "21:42", font=fnt(False, 13), fill="#9c858d", features=["tnum"])

    # Bubble 4 (Outgoing)
    draw.rounded_rectangle([sx + 92, y0 + 580, sx + pw - 24, y0 + 644], radius=22, fill="#d95d78")
    draw.text((sx + 108, y0 + 596), "ได้เลยครับ เจอกัน 14:30 นะ ♥", font=fnt(False, 18), fill="#ffffff", features=["tnum"])
    draw.text((sx + pw - 134, y0 + 650), "อ่านแล้ว 21:42", font=fnt(False, 13), fill="#9c858d", features=["tnum"])

    # Typing indicator
    draw.text((sx + 32, y0 + 686), "พลอยกำลังพิมพ์...", font=fnt(False, 14), fill="#9c858d")

    # Input bar
    draw.rounded_rectangle([sx + 22, y0 + 722, sx + pw - 22, y0 + 776], radius=27, fill="#ffffff", outline="#e8d3cc", width=2)
    draw.text((sx + 42, y0 + 737), "พิมพ์ข้อความ... Say hi", font=fnt(False, 17), fill="#a8939a")
    draw.ellipse([sx + pw - 70, y0 + 729, sx + pw - 30, y0 + 769], fill="#d95d78")
    draw_centered(draw, sx + pw - 50, y0 + 738, "→", fnt(True, 18), "#ffffff")

    # Footer captions under each phone
    captions = [
        "1. Onboarding Hero",
        "2. Profile Discovery",
        "3. Match Celebration",
        "4. Bilingual Chat UI",
    ]
    for idx, cap in enumerate(captions):
        c_x = start_x + idx * (pw + gap) + pw // 2
        draw_centered(draw, c_x, y0 + ph + 22, cap, fnt(True, 18), "#6c465c")

    out = SPEC / "ui_examples.png"
    img.save(out)
    return out


if __name__ == "__main__":
    p = render_ui_showcase()
    print("Rendered UI showcase:", p)
