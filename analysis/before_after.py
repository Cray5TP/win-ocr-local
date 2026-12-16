"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

KO = "--ko" in sys.argv   # python analysis/before_after.py --ko -> before-after.ko.png only (Korean captions; the OCR input and tool output stay as they are)
T = lambda en, ko: ko if KO else en
KO_FONT = "C:/Windows/Fonts/NotoSansKR-VF.ttf"   # any Korean TTF; override with env KO_FONT


def _ko(size, path=None, bold=False):
    f = ImageFont.truetype(path or os.environ.get("KO_FONT", KO_FONT), size)
    try:  # 가변 글꼴은 기본이 Thin이라 굵기를 지정한다
        f.set_variation_by_name("Bold" if bold else "Medium" if size >= 24 else "Regular")
    except (OSError, AttributeError):
        pass  # 가변 글꼴이 아님
    return f
BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    if KO and not mono and not extra:
        extra = [os.environ.get("KO_FONT", KO_FONT)]
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            return _ko(size, n) if KO and not mono else ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, ("이전", "이후") if KO else ("Before", "After"), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import os, pathlib, subprocess, sys, tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tests.synth import EN_FONT, EN_TEXT, render  # noqa: E402  synthetic image: Arial text on white, slightly blurred

tmp = pathlib.Path(tempfile.mkdtemp())
img, ann = tmp / "label.png", tmp / "label_boxes.png"
render(EN_TEXT, EN_FONT, 40, blur=0.8, path=img)
env = {**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT)}
r = subprocess.run([sys.executable, "-m", "win_ocr", str(img), "--annotate", str(ann), "--text"], capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT)
out = (r.stdout + r.stderr).strip().splitlines()

before = Image.open(img).convert("RGB")
txt = term([("$ python -m win_ocr label.png --annotate label_boxes.png --text", DIM)] + [(l.replace("\t", "   "), GREEN) for l in out], 14, "win-ocr")
a = Image.open(ann).convert("RGB")
a = a.resize((PW, a.height * PW // a.width))
after = Image.new("RGB", (PW, a.height + 8 + txt.height), BG)
after.paste(a, (0, 0)); after.paste(txt, (0, a.height + 8))
compose(before, after,
        T("A synthetic image of label text (Arial on white, slightly blurred). Pixels only: nothing to copy, search or parse.",
          "라벨 글자를 합성한 이미지예요(흰 바탕에 Arial, 살짝 흐림). 픽셀뿐이라 복사도 검색도 파싱도 못 해요."),
        T("Real output of python -m win_ocr on that image: word boxes drawn on it, and the recognized text lines, from the OCR already in Windows.",
          "그 이미지에 python -m win_ocr를 돌린 실제 출력이에요. 단어 상자가 그려지고, Windows에 이미 있는 OCR이 읽은 글줄이 나와요."),
        str(ROOT / "assets" / ("before-after.ko.png" if KO else "before-after.png")))
