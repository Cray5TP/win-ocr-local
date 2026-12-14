"""Read text and word boxes from an image with the OCR built into Windows (Windows.Media.Ocr).

Runs locally through PowerShell: no install, no network, the image never leaves the machine.
Failures come back as an empty result plus a note instead of an exception.
"""
import json
import logging
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

__all__ = ["read", "annotate"]

WORK_SIDE = 2400  # longer side is shrunk to this before OCR; boxes are scaled back
SCRIPT = Path(__file__).with_name("ocr.ps1")
log = logging.getLogger(__name__)

NOTE_NOT_WINDOWS = "Windows.Media.Ocr is only available on Windows"
NOTE_TIMEOUT = "OCR timed out"
NOTE_FAILED = "OCR failed"


def _note_no_lang(lang: str) -> str:
    return (f"No Windows OCR language pack for '{lang}'. Settings > Time & language > Language & region > "
            f"add the language (or PowerShell as admin: Add-WindowsCapability -Online -Name Language.OCR~~~{lang}~0.0.1.0)")


def _fail(note: str) -> dict:
    return {"ok": False, "lines": [], "note": note}


def _union(boxes: list[list[int]]) -> list[int]:
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[0] + b[2] for b in boxes)
    y1 = max(b[1] + b[3] for b in boxes)
    return [x0, y0, x1 - x0, y1 - y0]


def _lines(data: dict, scale: float) -> list[dict]:
    out = []
    for ln in data["lines"]:
        words = [{"text": w["text"], "box": [round(w[k] * scale) for k in ("x", "y", "w", "h")]} for w in ln["words"]]
        if words:
            out.append({"text": ln["text"], "box": _union([w["box"] for w in words]), "words": words})
    return out


def read(image, lang: str = "en-US", timeout: int = 60) -> dict:
    """OCR one image file. Returns {"ok": bool, "lines": [...], "note": str | None}.

    Each line is {"text", "box": [x, y, w, h], "words": [{"text", "box"}]} in original-image pixels.
    `lang` is a BCP-47 tag of an installed Windows OCR language, e.g. "en-US", "ko", "ja".
    """
    if sys.platform != "win32":
        return _fail(NOTE_NOT_WINDOWS)
    try:
        with TemporaryDirectory() as d:
            with Image.open(image) as im:
                im = ImageOps.exif_transpose(im)
                side = max(im.size)
                scale = side / WORK_SIDE if side > WORK_SIDE else 1.0
                if scale != 1.0:
                    im = im.resize((round(im.width / scale), round(im.height / scale)), Image.LANCZOS)
                tmp = Path(d) / "ocr.png"
                im.convert("RGB").save(tmp)  # CMYK / palette JPEGs become plain PNG
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
                 str(tmp.resolve()), lang],
                capture_output=True, timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if proc.returncode == 3:
            return _fail(_note_no_lang(lang))
        if proc.returncode != 0:
            log.warning("OCR exit code %s", proc.returncode)
            return _fail(NOTE_FAILED)
        return {"ok": True, "lines": _lines(json.loads(proc.stdout.decode("utf-8-sig")), scale), "note": None}
    except subprocess.TimeoutExpired:
        return _fail(NOTE_TIMEOUT)
    except Exception:  # unreadable file, broken JSON, ...: never raise to the caller
        log.exception("OCR failed")
        return _fail(NOTE_FAILED)


def annotate(image, result: dict, out) -> None:
    """Save a copy of `image` with every word box drawn on it."""
    with Image.open(image) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
    d = ImageDraw.Draw(im)
    for ln in result["lines"]:
        for w in ln["words"]:
            x, y, bw, bh = w["box"]
            d.rectangle([x, y, x + bw, y + bh], outline=(231, 102, 36), width=2)
    im.save(out)
