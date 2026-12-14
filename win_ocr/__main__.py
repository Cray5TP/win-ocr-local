import argparse
import json
import sys

from . import annotate, read


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="win-ocr", description="Windows built-in OCR: image in, JSON out.")
    ap.add_argument("image")
    ap.add_argument("--lang", default="en-US", help="installed OCR language tag (en-US, ko, ja, ...)")
    ap.add_argument("--annotate", metavar="PNG", help="also save the image with word boxes drawn")
    ap.add_argument("--text", action="store_true", help="print one line per text line instead of JSON")
    ap.add_argument("--timeout", type=int, default=60)
    a = ap.parse_args(argv)
    r = read(a.image, a.lang, a.timeout)
    if a.annotate and r["ok"]:
        annotate(a.image, r, a.annotate)
    if a.text:
        out = "".join(f"{ln['text']}\t{ln['box']}\n" for ln in r["lines"]) or (r["note"] or "") + "\n"
    else:
        out = json.dumps(r, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(out.encode("utf-8"))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
