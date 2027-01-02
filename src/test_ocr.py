"""
Aun Sans (อุ่น แซนส์) — Thai + English OCR readability check

Draws fixed sentences with a font, reads them back with Tesseract, and reports the share of
characters read correctly, averaged over several sizes, plus the characters it mixes up most.
It is an early warning, not a judge: compare versions of a font, and let a reader decide.

    python3 src/test_ocr.py                                  all five weights
    python3 src/test_ocr.py --weights Bold --top 20          one weight, longer list of mix-ups
    python3 src/test_ocr.py --compare old/AunSans-Bold.ttf   another font file, or an older build
    python3 src/test_ocr.py --compare Other[wght].ttf:600    a variable font at one weight
    python3 src/test_ocr.py --lines                          every line that was misread

Needs Tesseract with the `tha` and `eng` language data.
"""

from __future__ import annotations

import argparse
import difflib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEIGHTS = ("Light", "Regular", "Medium", "SemiBold", "Bold")
SIZES = (32, 36, 40, 44, 48, 52, 56, 64)     # one size alone moves the score by about 1% by chance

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


def norm(s: str) -> str:
    # Ignore spaces, and count Thai SARA AM as one character however it was typed (ํ + า == ำ)
    return "".join(s.split()).replace("\u0e4d\u0e32", "\u0e33")


def load_font(path: str, size: int, weight: Optional[int]) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    if weight is not None:
        font.set_variation_by_axes(
            [weight if a["name"] in (b"Weight", "Weight") else a["default"] for a in font.get_variation_axes()]
        )
    return font


def ocr_page(path: str, weight: Optional[int], size: int, lang: str, lines: List[str]) -> List[str]:
    """Draw the lines on one page and return the lines Tesseract read."""
    font = load_font(path, size, weight)
    page = Image.new("L", (int(max(font.getlength(t) for t in lines)) + 80, size * 3 * len(lines) + 40), 255)
    draw = ImageDraw.Draw(page)
    for i, text in enumerate(lines):
        draw.text((40, 20 + size * 3 * i + size), text, font=font, fill=0)
    with tempfile.NamedTemporaryFile(suffix=".png") as tf:
        page.save(tf.name)
        res = subprocess.run(
            ["tesseract", tf.name, "stdout", "-l", lang, "--psm", "6"],
            capture_output=True, text=True, check=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"},
        )
    return [line for line in res.stdout.splitlines() if line.strip()]


def show(s: str) -> str:
    return s.replace("\n", "⏎") or "∅"


class Result:
    def __init__(self) -> None:
        self.scores: Dict[str, List[float]] = {"tha": [], "eng": []}
        self.mixups: Counter = Counter()          # (drawn, read), with one character of context
        self.misread: List[Tuple[int, str, str]] = []

    def mean(self, lang: str) -> float:
        return sum(self.scores[lang]) / len(self.scores[lang])


def evaluate(path: str, weight: Optional[int], sizes: List[int], pool: ThreadPoolExecutor) -> Result:
    jobs = [(size, lang, lines) for size in sizes for lang, lines in (("tha", THAI_SENTENCES), ("eng", ENG_SENTENCES))]
    result = Result()
    for (size, lang, lines), got in zip(jobs, pool.map(lambda j: ocr_page(path, weight, *j), jobs)):
        want_text, got_text = "\n".join(map(norm, lines)), "\n".join(map(norm, got))
        errors = levenshtein(want_text, got_text)
        result.scores[lang].append(100.0 * max(0, len(want_text) - errors) / len(want_text))
        for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, want_text, got_text, autojunk=False).get_opcodes():
            if op != "equal":
                result.mixups[want_text[max(0, a0 - 1):a1 + 1], got_text[max(0, b0 - 1):b1 + 1]] += 1
        if len(got) == len(lines):
            result.misread += [(size, w, g) for w, g in zip(lines, got) if norm(w) != norm(g)]
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="Read Aun Sans back with Tesseract and report how much was read correctly.")
    ap.add_argument("--weights", nargs="*", default=list(WEIGHTS), choices=WEIGHTS, metavar="WEIGHT", help="weights in dist/ (default: all five)")
    ap.add_argument("--sizes", nargs="+", type=int, default=list(SIZES), metavar="PX", help="sizes in px")
    ap.add_argument("--compare", nargs="+", default=[], metavar="FILE[:WGHT]", help="other font files to test the same way")
    ap.add_argument("--top", type=int, default=8, help="how many mix-ups to list per font (default: 8)")
    ap.add_argument("--lines", action="store_true", help="print every misread line")
    args = ap.parse_args()

    if not shutil.which("tesseract"):
        print("Tesseract is not installed (it also needs the tha and eng language data).", file=sys.stderr)
        return 2

    fonts: List[Tuple[str, str, Optional[int]]] = [(f"Aun Sans {w}", str(ROOT / f"dist/AunSans-{w}.ttf"), None) for w in args.weights]
    for item in args.compare:
        path, sep, wght = item.rpartition(":")
        path, weight = (path, int(wght)) if sep and wght.isdigit() else (item, None)
        label = "/".join(pathlib.Path(path).parts[-2:]) + (f" at {weight}" if weight else "")
        fonts.append((label, path, weight))
    missing = [path for _, path, _ in fonts if not pathlib.Path(path).is_file()]
    if missing:
        print("No such font file: " + ", ".join(missing), file=sys.stderr)
        return 2

    results = []
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for label, path, weight in fonts:
            results.append((label, evaluate(path, weight, args.sizes, pool)))

    width = max(len(label) for label, _ in results)
    print(f"Characters read correctly, mean of {len(args.sizes)} size(s): {' '.join(map(str, args.sizes))} px\n")
    print(f"{'':{width}}    Thai  (lowest-highest)   English")
    for label, r in results:
        t = r.scores["tha"]
        print(f"{label:{width}}  {r.mean('tha'):5.1f}%  ({min(t):.1f}-{max(t):.1f})          {r.mean('eng'):5.1f}%")
    for label, r in results:
        print(f"\n{label}: most frequent mix-ups over all sizes (count, drawn > read)")
        for (want, got), count in r.mixups.most_common(args.top):
            print(f"  {count:3d}  {show(want)} > {show(got)}")
        if args.lines:
            for size, want, got in r.misread:
                print(f"  {size}px  {want}\n        {got}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
