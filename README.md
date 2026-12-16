<p align="center"><img src="assets/hero.png" alt="Windows already has an OCR engine. 100% of English characters recovered at 16 px and up, 0.54 s per image, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/platform-Windows_%28tested_on_11%29-338ced?style=flat-square" alt="Windows, tested on 11">
  <img src="https://img.shields.io/badge/python-3.10%2B-e76624?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-13_passed-00a888?style=flat-square" alt="13 tests passed">
</p>

<h1 align="center">🔤 100% of English characters read<br>by the OCR that is already in Windows.</h1>

<h3 align="center">Image in, text and word boxes out as JSON. Offline, no OCR install, one dependency (Pillow).<br>Measured on 120 synthetic images with planted ground truth.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🔤 100%</h2><b>English characters recovered</b><br><sub>sharp text, 16 px and up (12 of 12 images)</sub></td>
<td align="center" width="33%"><h2>⏱️ 0.54 s</h2><b>median per image</b><br><sub>0.29 s of it is starting PowerShell</sub></td>
<td align="center" width="33%"><h2>🧱 0%</h2><b>at 12 px, any blur</b><br><sub>too small for the engine, so it returns nothing</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#-add-an-ocr-language">🌍 Add a language</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Character accuracy by font size and blur, English and Korean" width="100%"></p>

## 🌱 New here?

OCR means "reading the text inside a picture", like turning a photo of a sign into words you can copy. Windows 10 and 11 already have a built-in reader for this, but it is hard to reach from Python. This tiny package opens that door, so you can get the text and the position of every word with one command, without installing anything big or sending your picture to the internet. It is for anyone who wants to read text from screenshots or photos on a Windows PC. The headline "100%" means that when we made test pictures with a known sentence in sharp English text of 16 pixels or larger, every letter was read correctly. The "0%" box is the other side: text 12 pixels tall is too tiny for the reader, like trying to read a sign from too far away.

<p align="center"><img src="assets/demo.gif" alt="Word boxes appear on an image as the JSON result fills in" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: a synthetic image of label text. Right: real `python -m win_ocr` output on it, with word boxes and the recognized lines. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Windows 10 and 11 ship an OCR engine (I tested on 11 only) (`Windows.Media.Ocr`), but it is only reachable from WinRT. This package calls it through the PowerShell that is already on the machine, so you get text and word boxes without Tesseract, a model download, an API key or any network access. The image never leaves the computer.

It never raises on bad input: a missing language pack, a timeout or an unreadable file comes back as `{"ok": false, "lines": [], "note": "..."}`.

| You want | Use |
|---|---|
| text + word boxes from a file | `win-ocr photo.png` → JSON |
| just the lines | `win-ocr photo.png --text` |
| a picture with the boxes drawn | `win-ocr photo.png --annotate boxes.png` |
| another language | `win-ocr photo.png --lang ko` |
| from Python | `win_ocr.read("photo.png", lang="en-US")` |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="pip install, then win-ocr on an English and a Korean image with real output" width="88%"></p>

```sh
pip install git+https://github.com/Cray5TP/win-ocr-local
win-ocr photo.png --annotate boxes.png
```

```python
from win_ocr import read, annotate

r = read("photo.png", lang="en-US")   # {"ok": True, "lines": [...], "note": None}
for line in r["lines"]:
    print(line["text"], line["box"])  # box = [x, y, w, h] in pixels of the original image
annotate("photo.png", r, "boxes.png")
```

Large photos are shrunk to 2,400 px on the long side before OCR and the boxes are scaled back to the original size.

## 📊 Results

Test images are rendered with Pillow in Arial (English) and Malgun Gothic (Korean), both of which ship with Windows (the fonts are not in this repo). 3 phrases × 5 font sizes × 4 blur levels × 2 languages = **120 images**. Score = 1 − edit distance / length of the planted text, spaces ignored. Windows 11 (10.0.26300), PowerShell 5.1, Python 3.12.8, one PC, 2026-12-14. Raw rows: [analysis/results.json](analysis/results.json), script: [analysis/bench.py](analysis/bench.py).

- **English, sharp, 16 px and up: 100%.** It also holds for 24 px with blur 1 and 36 px with blur 2.
- **Korean is good but not perfect.** Sharp text at 16 px and up averages **85%**. Typical misses are single glyphs: `12g` read as `129`, `오늘은` as `오늘으`.
- **There is a hard floor.** At 12 px every one of 24 images came back empty or wrong (0%), and 16 px English falls to 24% at blur 1.
- **Speed.** Median 0.54 s, 90th percentile 0.70 s per image, including a fresh PowerShell process each time (start-up alone is 0.29 s). 120 of 120 calls succeeded.

**How to read these numbers**

- **Character accuracy (%).** The share of letters read correctly. 100 % is perfect; around 85 % (Korean here) is usable but expect small mistakes you should check; near 0 % means it read nothing useful.
- **Font size in px.** How tall the text is in pixels. 16 px and up works well; 12 px is too small, so zoom the image in before reading.
- **Blur.** How smeared the picture is. Sharp is good; as blur grows, small text stops being read.
- **Time per image.** Median 0.54 s is the typical wait. About half of it is just starting PowerShell, so reading thousands of images one by one will feel slow.
- **"120 of 120 calls succeeded."** No crashes: even bad input returns an answer saying what went wrong.

<table><tr>
<td width="50%"><img src="assets/annotated_en.png" alt="Fig. 1 English boxes"><br><sub><b>Fig. 1</b> English example, the exact output of <code>--annotate</code>. All 14 words found.</sub></td>
<td width="50%"><img src="assets/annotated_ko.png" alt="Fig. 2 Korean boxes"><br><sub><b>Fig. 2</b> Korean example, <code>--lang ko</code>. Two glyphs misread (<code>12g</code>, <code>오늘은</code>).</sub></td>
</tr><tr>
<td><img src="assets/sizes.png" alt="Fig. 3 accuracy vs size"><br><sub><b>Fig. 3</b> Accuracy against font size, mean of four blur levels. Nothing at 12 px.</sub></td>
<td><img src="assets/time.png" alt="Fig. 4 time per image"><br><sub><b>Fig. 4</b> Time per image: median 0.54 s, of which PowerShell start-up is 0.29 s.</sub></td>
</tr></table>

Reproduce: `python analysis/bench.py` (needs Windows, Pillow, and the `en-US` and `ko` OCR languages).

## ⚙️ How it works

- `win_ocr/ocr.ps1` loads `Windows.Media.Ocr` through WinRT, runs `OcrEngine.RecognizeAsync` on the image and prints lines and word rectangles as JSON.
- `win_ocr/__init__.py` converts the image to a plain RGB PNG (CMYK and palette JPEGs work), calls `powershell` with a timeout, parses the JSON and returns `lines` with a union box per line.
- It calls Windows PowerShell 5.1 (`powershell`), not PowerShell 7, because 7 has no built-in WinRT access.
- Exit code 3 from the script means the requested language is not installed.

## 🌍 Add an OCR language

The engine only knows the languages whose OCR pack is installed. List yours in PowerShell:

```powershell
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | % LanguageTag
```

Add one either through **Settings → Time & language → Language & region → Add a language**, or as administrator:

```powershell
Add-WindowsCapability -Online -Name Language.OCR~~~ja-JP~0.0.1.0
```

Then `win-ocr photo.png --lang ja-JP`. If the pack is missing, the result's `note` says so and tells you the command.

## ⚠️ Limits

- **Windows only.** On Linux and macOS `read()` returns an empty result with a note and does not try to run anything.
- **Synthetic, clean test images, one font per language.** Real photos (curved paper, glare, handwriting) are not measured here.
- **Not compared with Tesseract or a cloud OCR.** I did not run them, so I make no claim about which is more accurate.
- **"No install" is checked only against Windows 11 here.** On this PC the only package added was Pillow. I did not test a fresh Windows 10 machine or one without Python.
- Each call starts a new PowerShell process (about 0.3 s). For thousands of images that fixed cost dominates; batching is not implemented.
- Text smaller than about 16 px is not recognized at all, so upscale tiny screenshots first.

## 📖 Words used here

- **OCR.** Software that reads the text inside a picture.
- **Word box / bounding box.** A rectangle drawn around a word to show where it sits in the picture, given as `[x, y, width, height]` in pixels.
- **px (pixel).** One tiny dot of a picture. Text "16 px tall" is 16 dots high.
- **JSON.** A plain text format that programs can read easily. The result comes back in it.
- **Windows.Media.Ocr / WinRT.** The reader that is built into Windows, and the Windows system layer that offers it.
- **PowerShell.** The command-line program that comes with Windows. This package uses it to talk to the built-in reader.
- **Pillow.** A free Python tool for opening and editing images.
- **CLI / `pip install`.** A CLI is a program you run by typing commands. `pip install` downloads and sets up a Python package.
- **Language pack.** A downloadable add-on that teaches Windows to read one more language.
- **Ground truth / synthetic image.** Test pictures made by code with a sentence that is known in advance, so the answer can be checked.
- **Edit distance.** The number of letter changes needed to turn what was read into the correct text. Fewer changes means a better read.
- **Median / 90th percentile.** The middle result, and the value that 90 out of 100 results are faster than.
- **Blur.** Softening a picture so edges look smeared, used to test harder cases.
- **Glyph.** A single written character.
- **Tesseract.** A well-known free OCR program, mentioned only for comparison; it was not tested.
- **Timeout.** A time limit after which the program gives up waiting.
- **MIT license.** You may use and change the code for free.
- **Tests (pytest).** Small programs that check the code still works.

## ⭐ If this helped

Star the repo, and open an issue with a case where Windows OCR misreads something.

## 📄 License

[MIT](LICENSE). Test images contain only text rendered by the code; no third-party images or fonts are bundled.
