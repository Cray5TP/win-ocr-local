"""Synthetic test images: text drawn with a font that ships with Windows (never committed)."""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
EN_FONT = FONTS / "arial.ttf"
KO_FONT = FONTS / "malgun.ttf"
EN_TEXT = ["Total sugar 12 g", "Sodium 350 mg per serving", "Open the door at nine"]
KO_TEXT = ["당류 12g 나트륨 350mg", "문을 열고 들어가세요", "오늘은 날씨가 좋습니다"]


def render(lines, font_path, size, blur=0.0, path=None):
    """Black text on white, one line per row. Returns the PIL image (saved if `path`)."""
    font = ImageFont.truetype(str(font_path), size)
    gap = int(size * 1.6)
    im = Image.new("RGB", (max(900, size * 22), gap * len(lines) + size), "white")
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text((size, size // 2 + i * gap), t, fill="black", font=font)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if path:
        im.save(path)
    return im
