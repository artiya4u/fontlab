"""
Aun Sans (อุ่น แซนส์) — Automated Thai + English OCR Readability Benchmark

Uses Tesseract OCR (tha / eng / tha+eng) to objectively measure legibility of
Aun Sans Regular & SemiBold against a commercial reference (MiSansTH-Medium),
reporting line-by-line character accuracy and exact character mismatches.
"""

from __future__ import annotations

import difflib
import pathlib
import subprocess
import tempfile
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent

THAI_SENTENCES = [
    "เจอคนที่ใช่ในจังหวะที่อุ่นใจ",
    "สวัสดีครับพลอย ร้านกาแฟแถวอารีย์ชื่ออะไร",
    "ชอบจิบกาแฟช้าๆ วันอาทิตย์ ฟังเพลงอินดี้ แล้วเดินเล่นริมแม่น้ำยามเย็น",
    "คืนนี้ว่างไหม พรุ่งนี้บ่ายไปดื่มน้ำหวานกันนะ",
    "คุณและพลอยต่างก็ถูกใจกัน ลองส่งข้อความทักทายก่อนไหม",
    "น้ำ ค่ำ จำ สำคัญ รำลึก ตำนาน พี่ กี้ ปิ๊ง ฝันดี ฟิน ผู้หญิง อุ่น",
    "เดทแรกในฝันของฉันคือ จิบกาแฟช้าๆ และเดินเล่นริมแม่น้ำ",
    "ขวด ข้าว คอ คน ฆ้อง งู จาน ฉิ่ง ช้าง โซ่ เฌอ หญิง ฎีกา ฏัก ฐาน",
    "มณโฑ เฒ่า เณร เด็ก เต่า ถุง ทหาร ธง หนู ใบไม้ ปลา ผึ้ง ฝา พาน ฟัน",
    "สำเภา ม้า ยักษ์ เรือ ลิง แหวน ศาลา ฤาษี เสือ หีบ จุฬา อ่าง นกฮูก",
]

ENG_SENTENCES = [
    "Looking for someone warm, kind and playful for weekend coffee dates.",
    "It is a Match! Say hi to Ploy, 26 - 2.4 km away.",
    "Slow coffee and sunset river walks. Send a warm hello today.",
]


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[-1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def ocr_line(font_path: str, text: str, lang: str, font_size: int = 44) -> str:
    f = ImageFont.truetype(font_path, size=font_size, layout_engine=ImageFont.Layout.RAQM)
    tmp_img = Image.new("RGB", (2400, 140), "#ffffff")
    d = ImageDraw.Draw(tmp_img)
    bbox = d.textbbox((40, 28), text, font=f)
    w = max(400, bbox[2] + 60)
    h = max(120, bbox[3] + 44)
    img = Image.new("RGB", (w, h), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((40, 28), text, font=f, fill="#000000")

    with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tf:
        img.save(tf.name)
        res = subprocess.run(
            ["tesseract", tf.name, "stdout", "-l", lang, "--psm", "7"],
            capture_output=True,
            text=True,
            check=False,
        )
    return " ".join(res.stdout.strip().split())


def norm(s: str) -> str:
    # Normalize whitespace and canonically equivalent Thai SARA AM (ำ == ํ + า)
    return "".join(s.split()).replace("\u0e33", "\u0e4d\u0e32")


def evaluate_font(label: str, font_path: str, font_size: int = 44) -> Tuple[float, float]:
    print(f"\n================ {label} ({font_size}px) ================")
    t_chars, t_errs = 0, 0
    for s in THAI_SENTENCES:
        got = ocr_line(font_path, s, "tha", font_size=font_size)
        na, nb = norm(s), norm(got)
        err = levenshtein(na, nb)
        t_chars += len(na)
        t_errs += err
        acc = 100.0 * max(0, len(na) - err) / max(1, len(na))
        status = "OK" if err == 0 else f"ERR={err}"
        print(f"  [THA {acc:5.1f}% {status:6s}] EXP: {s}")
        if err > 0:
            print(f"                      GOT: {got}")

    e_chars, e_errs = 0, 0
    for s in ENG_SENTENCES:
        got = ocr_line(font_path, s, "eng", font_size=font_size)
        na, nb = norm(s), norm(got)
        err = levenshtein(na, nb)
        e_chars += len(na)
        e_errs += err
        acc = 100.0 * max(0, len(na) - err) / max(1, len(na))
        status = "OK" if err == 0 else f"ERR={err}"
        print(f"  [ENG {acc:5.1f}% {status:6s}] EXP: {s}")
        if err > 0:
            print(f"                      GOT: {got}")

    tha_acc = 100.0 * max(0, t_chars - t_errs) / max(1, t_chars)
    eng_acc = 100.0 * max(0, e_chars - e_errs) / max(1, e_chars)
    print(f"  >>> SUMMARY {label}: Thai OCR = {tha_acc:.1f}% ({t_chars - t_errs}/{t_chars}) | English OCR = {eng_acc:.1f}% ({e_chars - e_errs}/{e_chars})")
    return tha_acc, eng_acc


if __name__ == "__main__":
    fonts = [
        ("Aun Sans Regular", str(ROOT / "dist/AunSans-Regular.ttf")),
        ("Aun Sans SemiBold", str(ROOT / "dist/AunSans-SemiBold.ttf")),
    ]
    misans = pathlib.Path("/home/robot/.local/share/fonts/MiSansTH/MiSansTH-Medium.ttf")
    if misans.exists():
        fonts.append(("Ref: MiSansTH Medium", str(misans)))
    for lbl, fp in fonts:
        evaluate_font(lbl, fp, font_size=44)
