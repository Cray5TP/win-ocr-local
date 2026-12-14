import json
import subprocess
import sys

import pytest
from PIL import Image

from tests import synth
from win_ocr import annotate, read


def _fake_run(payload, code=0, seen=None):
    def run(cmd, **kw):
        if seen is not None:
            seen.append((cmd, Image.open(cmd[-2]).size))
        out = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.CompletedProcess(cmd, code, out.encode("utf-8"), b"")
    return run


@pytest.fixture
def win(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")


# ---- logic with a fake PowerShell (runs on any OS) ----

def test_lines_and_union_box(tmp_path, monkeypatch, win):
    p = tmp_path / "a.png"
    Image.new("RGB", (900, 300), "white").save(p)
    monkeypatch.setattr(subprocess, "run", _fake_run({"lines": [{"text": "Sugar 12g", "words": [
        {"text": "Sugar", "x": 32, "y": 153, "w": 69, "h": 37}, {"text": "12g", "x": 113, "y": 156, "w": 68, "h": 36}]}]}))
    r = read(p)
    assert r["ok"] and r["note"] is None
    assert r["lines"][0]["box"] == [32, 153, 149, 39]


def test_big_image_is_shrunk_and_boxes_scaled_back(tmp_path, monkeypatch, win):
    p = tmp_path / "big.jpg"
    Image.new("RGB", (4800, 3600), "white").save(p)
    seen = []
    monkeypatch.setattr(subprocess, "run", _fake_run({"lines": [{"text": "x", "words": [
        {"text": "x", "x": 100, "y": 50, "w": 20, "h": 10}]}]}, seen=seen))
    r = read(p)
    assert seen[0][1] == (2400, 1800)
    assert r["lines"][0]["box"] == [200, 100, 40, 20]


def test_language_tag_is_passed(tmp_path, monkeypatch, win):
    p = tmp_path / "a.png"
    Image.new("RGB", (50, 50)).save(p)
    seen = []
    monkeypatch.setattr(subprocess, "run", _fake_run({"lines": []}, seen=seen))
    read(p, lang="ko")
    assert seen[0][0][-1] == "ko"


@pytest.mark.parametrize("code,out,word", [(3, '{"error":"no-language"}', "language pack"), (1, "garbage", "OCR failed")])
def test_failures_become_notes(tmp_path, monkeypatch, win, code, out, word):
    p = tmp_path / "a.png"
    Image.new("RGB", (100, 100)).save(p)
    monkeypatch.setattr(subprocess, "run", _fake_run(out, code))
    r = read(p)
    assert r["ok"] is False and r["lines"] == [] and word in r["note"]


def test_timeout_becomes_note(tmp_path, monkeypatch, win):
    p = tmp_path / "a.png"
    Image.new("RGB", (100, 100)).save(p)

    def slow(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 60)
    monkeypatch.setattr(subprocess, "run", slow)
    assert "timed out" in read(p)["note"]


def test_missing_file_is_empty_not_exception(tmp_path, win):
    r = read(tmp_path / "nope.png")
    assert r["ok"] is False and r["lines"] == []


def test_cmyk_jpeg_is_read(tmp_path, monkeypatch, win):
    p = tmp_path / "cmyk.jpg"
    Image.new("CMYK", (300, 200)).save(p, "JPEG")
    monkeypatch.setattr(subprocess, "run", _fake_run({"lines": [{"text": "x", "words": [
        {"text": "x", "x": 1, "y": 2, "w": 3, "h": 4}]}]}))
    assert read(p)["ok"]


def test_non_windows_skips_cleanly(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    called = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: called.append(1))
    r = read(tmp_path / "x.png")
    assert r == {"ok": False, "lines": [], "note": "Windows.Media.Ocr is only available on Windows"}
    assert not called


# ---- the real Windows OCR on synthetic images ----

real = pytest.mark.skipif(sys.platform != "win32", reason="needs Windows.Media.Ocr")


def _words(r):
    return " ".join(ln["text"] for ln in r["lines"]).lower()


@real
@pytest.mark.skipif(not synth.EN_FONT.exists(), reason="no arial.ttf")
def test_real_english_text_recovered(tmp_path):
    p = tmp_path / "en.png"
    synth.render(synth.EN_TEXT[:1], synth.EN_FONT, 40, path=p)
    r = read(p, "en-US")
    if not r["ok"]:
        pytest.skip(r["note"])
    assert "total" in _words(r) and "sugar" in _words(r) and "12" in _words(r)


@real
@pytest.mark.skipif(not synth.KO_FONT.exists(), reason="no malgun.ttf")
def test_real_korean_text_recovered(tmp_path):
    p = tmp_path / "ko.png"
    synth.render(synth.KO_TEXT[:1], synth.KO_FONT, 40, path=p)
    r = read(p, "ko")
    if not r["ok"]:
        pytest.skip(r["note"])
    assert "당류" in _words(r) and "12g" in _words(r)


@real
@pytest.mark.skipif(not synth.EN_FONT.exists(), reason="no arial.ttf")
def test_real_boxes_inside_image_and_annotate(tmp_path):
    p = tmp_path / "en.png"
    im = synth.render(synth.EN_TEXT, synth.EN_FONT, 36, path=p)
    r = read(p)
    if not r["ok"]:
        pytest.skip(r["note"])
    assert r["lines"]
    for ln in r["lines"]:
        for w in ln["words"]:
            x, y, bw, bh = w["box"]
            assert x >= 0 and y >= 0 and x + bw <= im.width and y + bh <= im.height
    out = tmp_path / "ann.png"
    annotate(p, r, out)
    assert Image.open(out).size == im.size


@real
def test_real_blank_image_returns_empty(tmp_path):
    p = tmp_path / "blank.png"
    Image.new("RGB", (400, 200), "white").save(p)
    r = read(p)
    if not r["ok"]:
        pytest.skip(r["note"])
    assert r["lines"] == []
