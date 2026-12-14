"""Generates results.html, time.html, sizes.html from analysis/results.json. Then: python render.py"""
import json, pathlib, statistics as st
HERE = pathlib.Path(__file__).parent
D = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text(encoding="utf-8"))
SIZES, BLURS = [12, 16, 24, 36, 56], [0, 1.0, 2.0, 3.0]
R = D["rows"]
HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>%s</style></head><body>'

def col(a):  # accuracy -> colour (red -> amber -> green)
    return "#00a888" if a >= .95 else "#7aa63a" if a >= .8 else "#d28e05" if a >= .5 else "#e76624" if a > .05 else "#5a2a2a"

def heat(lang, title, acc):
    rows = ""
    for s in SIZES:
        cells = "".join(f'<td style="background:{col(D["by_lang_size_blur"][f"{lang}|{s}|{b}"])}">{D["by_lang_size_blur"][f"{lang}|{s}|{b}"]*100:.0f}%</td>' for b in BLURS)
        rows += f"<tr><th>{s} px</th>{cells}</tr>"
    hdr = "".join(f"<th>{'sharp' if b == 0 else 'blur ' + str(b)}</th>" for b in BLURS)
    return f'<div class="card h"><div class="eyebrow">{title}</div><table><tr><th></th>{hdr}</tr>{rows}</table></div>'

CSS = """.frame{width:1280px;height:%dpx;padding:40px 56px}h2{font:800 34px/1.1 Inter;letter-spacing:-.02em;margin:10px 0 24px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:28px}.h{padding:22px 24px}.h .eyebrow{margin-bottom:14px}
table{border-collapse:separate;border-spacing:6px;width:100%%}th{font:500 14px 'JetBrains Mono';color:var(--text-secondary);text-align:center;padding:4px}
td{font:700 20px 'JetBrains Mono';color:#0b0c0e;text-align:center;padding:14px 4px;border-radius:8px}.foot{margin-top:18px}"""
html = HEAD % (CSS % 640) + '<div class="frame"><div class="eyebrow">character accuracy · 120 synthetic images · planted ground truth</div><h2>Sharp text reads perfectly. Small or blurred text falls off a cliff.</h2><div class="grid">' \
    + heat("en-US", "English (Arial)", 0) + heat("ko", "Korean (Malgun Gothic)", 0) \
    + '</div><div class="foot">3 phrases per cell · Windows 11 built-in OCR · measured on this PC, nothing simulated · reproduce: python analysis/bench.py</div></div></body></html>'
(HERE / "results.html").write_text(html, encoding="utf-8")

def med(f):
    return st.median(r["seconds"] for r in R if f(r))
bars = [("PowerShell start-up alone (no OCR)", D["powershell_startup_median"], "#6f6f6f"),
        ("one image, median", D["median_seconds"], "#338ced"),
        ("one image, 90th percentile", D["p90_seconds"], "#e76624")]
mx = max(b[1] for b in bars)
brs = "".join(f'<div class="r"><span>{n}</span><b>{v:.2f} s</b></div><div class="b" style="width:{v/mx*100:.0f}%;background:{c}"></div>' for n, v, c in bars)
html = HEAD % ".frame{width:640px;height:360px;padding:32px 36px}h2{font:800 26px/1.15 Inter;letter-spacing:-.02em;margin:10px 0 22px}.r{display:flex;justify-content:space-between;font:500 14px 'JetBrains Mono';color:var(--text-secondary);margin:14px 0 6px}.r b{color:var(--text-primary)}.b{height:16px;border-radius:4px}.foot{margin-top:22px}" \
    + f'<div class="frame"><div class="eyebrow">time per image · n = {D["n_images"]} calls</div><h2>About half a second, more than half of it process start-up</h2>{brs}<div class="foot">each call = one new powershell process · measured</div></div></body></html>'
(HERE / "time.html").write_text(html, encoding="utf-8")

# accuracy vs font size, averaged over the 4 blur levels (SVG lines)
W, H, L, T = 640, 360, 70, 150
def pt(i, a):
    return L + i * (W - L - 70) / 4, T + (1 - a) * (H - T - 60)
svg = ""
for lang, c, name in (("en-US", "#338ced", "English"), ("ko", "#e76624", "Korean")):
    ys = [st.mean(D["by_lang_size_blur"][f"{lang}|{s}|{b}"] for b in BLURS) for s in SIZES]
    pts = [pt(i, a) for i, a in enumerate(ys)]
    svg += f'<polyline fill="none" stroke="{c}" stroke-width="3" points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}"/>'
    svg += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="{c}"/>' for x, y in pts)
    svg += f'<circle cx="{L+10}" cy="{T-42+(0 if lang=="en-US" else 22)}" r="5" fill="{c}"/><text x="{L+24}" y="{T-37+(0 if lang=="en-US" else 22)}" fill="{c}" font-size="14" font-family="JetBrains Mono">{name}</text>'
for i, s in enumerate(SIZES):
    svg += f'<text x="{pt(i,0)[0]:.0f}" y="{H-36}" fill="#9c9c9c" font-size="13" text-anchor="middle" font-family="JetBrains Mono">{s} px</text>'
for a in (0, .5, 1):
    x, y = pt(0, a)
    svg += f'<line x1="{L-10}" x2="{W-50}" y1="{y:.0f}" y2="{y:.0f}" stroke="#2c2c2c"/><text x="{L-16}" y="{y+4:.0f}" fill="#9c9c9c" font-size="13" text-anchor="end" font-family="JetBrains Mono">{a*100:.0f}%</text>'
html = HEAD % ".frame{width:640px;height:360px;padding:0}.t{position:absolute;left:36px;top:30px}h2{font:800 22px/1.15 Inter;letter-spacing:-.02em;margin-top:8px}" \
    + f'<div class="frame"><div class="t"><div class="eyebrow">accuracy vs font size · mean of 4 blur levels</div><h2>12 px is below what the engine reads at all</h2></div><svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{svg}</svg></div></body></html>'
(HERE / "sizes.html").write_text(html, encoding="utf-8")
print("ok")
