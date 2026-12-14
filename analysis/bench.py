"""Character accuracy and time per image on planted ground truth.
Images are rendered here with Windows fonts (Arial / Malgun Gothic), so the truth is known exactly.
Run: python analysis/bench.py   -> writes analysis/results.json
"""
import json
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tests import synth  # noqa: E402
from win_ocr import read  # noqa: E402

SIZES = [12, 16, 24, 36, 56]   # font px
BLURS = [0, 1.0, 2.0, 3.0]     # Gaussian blur radius px
SETS = {"en-US": (synth.EN_TEXT, synth.EN_FONT), "ko": (synth.KO_TEXT, synth.KO_FONT)}


def norm(s):
    return "".join(s.split())


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def accuracy(truth, got):
    t, g = norm(truth), norm(got)
    return max(0.0, 1 - lev(t, g) / len(t))


def main():
    tmp = ROOT / "out"
    tmp.mkdir(exist_ok=True)
    # cold start: process spawn + WinRT load for one call, before anything is cached
    rows = []
    for lang, (texts, font) in SETS.items():
        for size in SIZES:
            for blur in BLURS:
                for k, truth in enumerate(texts):
                    p = tmp / f"{lang}_{size}_{blur}_{k}.png"
                    synth.render([truth], font, size, blur, p)
                    t0 = time.perf_counter()
                    r = read(p, lang)
                    dt = time.perf_counter() - t0
                    got = " ".join(ln["text"] for ln in r["lines"])
                    rows.append({"lang": lang, "size": size, "blur": blur, "truth": truth, "got": got,
                                 "ok": r["ok"], "acc": accuracy(truth, got), "seconds": dt})
    # PowerShell start-up alone (no OCR) to separate fixed cost from OCR work
    base = []
    for _ in range(5):
        t0 = time.perf_counter()
        subprocess.run(["powershell", "-NoProfile", "-Command", "exit 0"], capture_output=True)
        base.append(time.perf_counter() - t0)
    ver = subprocess.run(["powershell", "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"],
                         capture_output=True, text=True).stdout.strip()
    secs = [r["seconds"] for r in rows]
    out = {
        "n_images": len(rows), "failed_calls": sum(not r["ok"] for r in rows),
        "windows": platform.platform(), "powershell": ver, "python": platform.python_version(),
        "median_seconds": statistics.median(secs), "p90_seconds": sorted(secs)[int(len(secs) * .9)],
        "powershell_startup_median": statistics.median(base),
        "mean_accuracy": statistics.mean(r["acc"] for r in rows),
        "by_lang_size_blur": {f"{lang}|{s}|{b}": statistics.mean(
            r["acc"] for r in rows if (r["lang"], r["size"], r["blur"]) == (lang, s, b))
            for lang in SETS for s in SIZES for b in BLURS},
        "rows": rows,
    }
    (Path(__file__).with_name("results.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "by_lang_size_blur")}, indent=1))


if __name__ == "__main__":
    main()
