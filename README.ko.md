<p align="center"><img src="assets/hero.ko.png" alt="윈도우에는 이미 OCR이 있어요. 영어 글자 100% 인식, 이미지당 0.54초, 직접 측정" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/platform-Windows_%28tested_on_11%29-338ced?style=flat-square" alt="Windows">
  <img src="https://img.shields.io/badge/python-3.10%2B-e76624?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-13_passed-00a888?style=flat-square" alt="테스트 13개 통과">
</p>

<h1 align="center">🔤 윈도우에 이미 들어 있는 OCR로<br>영어 글자를 100% 읽었어요.</h1>

<h3 align="center">이미지를 넣으면 글자와 단어 상자가 JSON으로 나와요. 오프라인이고, OCR 설치 없이 Pillow 하나만 있으면 돼요.<br>정답을 미리 심어 둔 합성 이미지 120장으로 직접 쟀어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🔤 100%</h2><b>영어 글자 인식률</b><br><sub>또렷한 글자, 16px 이상 (12장 중 12장)</sub></td>
<td align="center" width="33%"><h2>⏱️ 0.54초</h2><b>이미지당 중앙값</b><br><sub>그중 0.29초는 PowerShell 켜는 시간이에요</sub></td>
<td align="center" width="33%"><h2>🧱 0%</h2><b>12px는 흐림과 관계없이</b><br><sub>엔진이 읽기엔 너무 작아서 빈 결과가 나와요</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#-ocr-언어-추가">🌍 언어 추가</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="글자 크기와 흐림 정도별 글자 정확도, 영어와 한국어" width="100%"></p>

## 🌱 처음이라면

OCR은 그림 속 글자를 읽어 내는 일이에요. 간판 사진을 복사할 수 있는 글자로 바꾸는 것과 같아요. Windows 10과 11에는 이미 이런 읽기 기능이 들어 있지만, 파이썬에서 쓰기가 어려워요. 이 작은 패키지가 그 문을 열어 줘서, 큰 프로그램을 설치하거나 사진을 인터넷으로 보내지 않고도 명령 하나로 글자와 단어 위치를 얻을 수 있어요. 스크린샷이나 사진 속 글자를 읽고 싶은 Windows 사용자에게 맞아요. 맨 위의 "100%"는 시험 결과예요. 문장을 미리 아는 시험용 그림을 만들었더니, 16픽셀 이상의 또렷한 영어 글자는 모든 글자를 정확히 읽었어요. "0%" 칸은 반대쪽이에요. 높이 12픽셀 글자는 너무 작아서, 먼 곳에서 간판을 읽으려는 것처럼 읽지 못해요.

<p align="center"><img src="assets/demo.ko.gif" alt="이미지 위에 단어 상자가 나타나고 JSON 결과가 채워져요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="적용 전과 후 비교" width="100%"></p>

왼쪽은 라벨 글씨를 그린 가상 이미지, 오른쪽은 그 이미지에 `python -m win_ocr`를 돌린 실제 결과(단어 상자와 인식된 줄)예요. `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤔 왜 만들었나요

윈도우 10·11에는 OCR 엔진(`Windows.Media.Ocr`)이 들어 있지만 WinRT로만 부를 수 있어요(저는 11에서만 확인했어요). 이 패키지는 PC에 이미 있는 PowerShell로 그 엔진을 불러서, Tesseract·모델 내려받기·API 키·인터넷 없이 글자와 단어 상자를 돌려줘요. 이미지는 컴퓨터 밖으로 나가지 않아요.

잘못된 입력에도 예외를 던지지 않아요. 언어 팩이 없거나, 시간이 초과되거나, 파일을 못 열면 `{"ok": false, "lines": [], "note": "..."}`로 돌아와요.

| 하고 싶은 일 | 방법 |
|---|---|
| 파일에서 글자와 단어 상자 얻기 | `win-ocr photo.png` → JSON |
| 줄 글자만 보기 | `win-ocr photo.png --text` |
| 상자를 그린 그림 얻기 | `win-ocr photo.png --annotate boxes.png` |
| 다른 언어 | `win-ocr photo.png --lang ko` |
| 파이썬에서 | `win_ocr.read("photo.png", lang="en-US")` |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="pip install 뒤 영어·한국어 이미지에 win-ocr를 돌린 실제 출력" width="88%"></p>

```sh
pip install git+https://github.com/Cray5TP/win-ocr-local
win-ocr photo.png --annotate boxes.png
```

```python
from win_ocr import read, annotate

r = read("photo.png", lang="en-US")   # {"ok": True, "lines": [...], "note": None}
for line in r["lines"]:
    print(line["text"], line["box"])  # box = [x, y, w, h], 원본 이미지 픽셀 기준
annotate("photo.png", r, "boxes.png")
```

큰 사진은 긴 변을 2,400px로 줄여서 읽고, 상자는 원본 크기로 되돌려 줘요.

## 📊 결과

시험 이미지는 윈도우에 들어 있는 Arial(영어)과 맑은 고딕(한국어)으로 Pillow에서 그렸어요(글꼴 파일은 이 저장소에 없어요). 문장 3개 × 글자 크기 5개 × 흐림 4단계 × 언어 2개 = **120장**이에요. 점수는 1 − (편집 거리 / 심어 둔 글자 길이)이고 공백은 무시했어요. Windows 11(10.0.26300), PowerShell 5.1, Python 3.12.8, PC 한 대, 2026-12-14에 쟀어요. 원본 값은 [analysis/results.json](analysis/results.json), 스크립트는 [analysis/bench.py](analysis/bench.py)예요.

- **영어, 또렷한 글자, 16px 이상은 100%.** 24px에 흐림 1, 36px에 흐림 2까지도 100%였어요.
- **한국어는 좋지만 완벽하진 않아요.** 또렷한 16px 이상이 평균 **85%**예요. 틀리는 건 글자 하나씩이에요. `12g`가 `129`로, `오늘은`이 `오늘으`로 읽혔어요.
- **분명한 하한선이 있어요.** 12px는 24장 모두 비었거나 틀렸고(0%), 영어 16px는 흐림 1에서 24%로 떨어져요.
- **속도.** 이미지당 중앙값 0.54초, 90번째 백분위 0.70초이고, 매번 새 PowerShell을 켜는 시간이 들어 있어요(켜는 시간만 0.29초). 120번 중 120번 성공했어요.

**숫자를 읽는 방법**

- **글자 정확도(%).** 맞게 읽은 글자의 비율이에요. 100%는 완벽하고, 85% 안팎(여기서는 한국어)은 쓸 만하지만 작은 실수를 확인해야 해요. 0%에 가까우면 쓸모 있는 결과가 없는 거예요.
- **글자 크기(px).** 글자 높이를 픽셀로 잰 값이에요. 16 px 이상이면 잘 읽히고, 12 px은 너무 작아서 읽기 전에 그림을 확대해야 해요.
- **흐림.** 그림이 얼마나 번졌는지예요. 또렷할수록 좋고, 흐릴수록 작은 글자를 못 읽어요.
- **그림당 시간.** 중앙값 0.54초가 보통 기다리는 시간이에요. 절반쯤은 PowerShell을 켜는 시간이라서, 수천 장을 하나씩 읽으면 느리게 느껴져요.
- **"120번 중 120번 성공".** 멈추거나 죽지 않았다는 뜻이에요. 나쁜 입력에도 무엇이 문제인지 알려 주는 답이 와요.

<table><tr>
<td width="50%"><img src="assets/annotated_en.png" alt="그림 1 영어 상자"><br><sub><b>그림 1</b> 영어 예시, <code>--annotate</code>의 실제 출력이에요. 단어 14개를 모두 찾았어요.</sub></td>
<td width="50%"><img src="assets/annotated_ko.png" alt="그림 2 한국어 상자"><br><sub><b>그림 2</b> 한국어 예시, <code>--lang ko</code>. 두 글자를 잘못 읽었어요(<code>12g</code>, <code>오늘은</code>).</sub></td>
</tr><tr>
<td><img src="assets/sizes.ko.png" alt="그림 3 크기별 정확도"><br><sub><b>그림 3</b> 글자 크기별 정확도(흐림 4단계 평균). 12px는 전혀 읽지 못해요.</sub></td>
<td><img src="assets/time.ko.png" alt="그림 4 이미지당 시간"><br><sub><b>그림 4</b> 이미지당 시간. 중앙값 0.54초 중 PowerShell 시작이 0.29초예요.</sub></td>
</tr></table>

다시 재려면 `python analysis/bench.py`를 실행하세요(윈도우, Pillow, `en-US`·`ko` OCR 언어가 필요해요).

## ⚙️ 동작 방식

- `win_ocr/ocr.ps1`이 WinRT로 `Windows.Media.Ocr`을 불러 `OcrEngine.RecognizeAsync`를 돌리고, 줄과 단어 사각형을 JSON으로 출력해요.
- `win_ocr/__init__.py`가 이미지를 평범한 RGB PNG로 바꾸고(CMYK·팔레트 JPEG도 돼요), 시간 제한을 두고 `powershell`을 부른 뒤, JSON을 읽어 줄마다 합친 상자와 함께 돌려줘요.
- PowerShell 7이 아니라 Windows PowerShell 5.1(`powershell`)을 불러요. 7에는 WinRT가 기본으로 없어요.
- 스크립트가 종료 코드 3을 내면 요청한 언어가 설치되지 않았다는 뜻이에요.

## 🌍 OCR 언어 추가

언어 팩이 설치된 언어만 읽을 수 있어요. PowerShell에서 내 PC의 목록을 볼 수 있어요.

```powershell
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | % LanguageTag
```

**설정 → 시간 및 언어 → 언어 및 지역 → 언어 추가**로 넣거나, 관리자 PowerShell에서 아래처럼 넣어요.

```powershell
Add-WindowsCapability -Online -Name Language.OCR~~~ja-JP~0.0.1.0
```

그다음 `win-ocr photo.png --lang ja-JP`로 읽어요. 팩이 없으면 결과의 `note`에 그렇게 적히고 명령도 알려 줘요.

## ⚠️ 한계

- **윈도우 전용이에요.** 리눅스·맥에서는 `read()`가 아무것도 실행하지 않고 note가 달린 빈 결과를 돌려줘요.
- **깨끗한 합성 이미지, 언어마다 글꼴 하나예요.** 휘어진 종이, 빛 반사, 손글씨 같은 실제 사진은 재지 않았어요.
- **Tesseract나 클라우드 OCR과는 비교하지 않았어요.** 돌려 보지 않아서 어느 쪽이 더 정확한지 말하지 않아요.
- **"설치 없음"은 이 PC(윈도우 11)에서만 확인했어요.** 추가한 패키지는 Pillow뿐이었어요. 새 윈도우 10이나 파이썬이 없는 PC는 시험하지 않았어요.
- 호출마다 PowerShell 프로세스를 새로 켜서(약 0.3초) 수천 장을 돌리면 이 고정 시간이 대부분이 돼요. 묶음 처리는 없어요.
- 약 16px보다 작은 글자는 전혀 인식하지 못해요. 작은 스크린샷은 먼저 키우세요.

## 📖 용어 풀이

- **OCR.** 그림 속 글자를 읽어 내는 소프트웨어예요.
- **단어 상자(바운딩 박스).** 단어가 그림 어디에 있는지 보여 주려고 단어 둘레에 그린 사각형이에요. `[x, y, 너비, 높이]`를 픽셀로 나타내요.
- **px(픽셀).** 그림을 이루는 작은 점 하나예요. "높이 16 px" 글자는 점 16개 높이예요.
- **JSON.** 프로그램이 쉽게 읽을 수 있는 텍스트 형식이에요. 결과가 이 형식으로 나와요.
- **Windows.Media.Ocr / WinRT.** Windows에 들어 있는 글자 읽기 기능과, 그 기능을 내주는 Windows 시스템 계층이에요.
- **PowerShell.** Windows에 들어 있는 명령 입력 프로그램이에요. 이 패키지가 내장 읽기 기능과 대화할 때 써요.
- **Pillow.** 이미지를 열고 고치는 무료 파이썬 도구예요.
- **CLI / `pip install`.** CLI는 명령을 입력해서 쓰는 프로그램이에요. `pip install`은 파이썬 패키지를 내려받아 설치해요.
- **언어 팩.** Windows가 언어 하나를 더 읽게 해 주는 내려받는 추가 기능이에요.
- **정답 데이터 / 합성 이미지.** 문장을 미리 알고 코드로 만든 시험 그림이에요. 그래서 정답과 비교할 수 있어요.
- **편집 거리.** 읽은 글을 정답으로 바꾸려면 글자를 몇 번 고쳐야 하는지예요. 적을수록 잘 읽은 거예요.
- **중앙값 / 90번째 백분위.** 가운데 결과, 그리고 100번 중 90번이 그보다 빠른 값이에요.
- **흐림(blur).** 그림 가장자리가 번져 보이게 하는 효과예요. 더 어려운 경우를 시험하려고 썼어요.
- **글리프.** 글자 하나예요.
- **Tesseract.** 유명한 무료 OCR 프로그램이에요. 비교용으로만 언급했고 시험하지는 않았어요.
- **타임아웃.** 기다리다 포기하는 제한 시간이에요.
- **MIT 라이선스.** 코드를 공짜로 쓰고 고쳐도 되는 라이선스예요.
- **테스트(pytest).** 코드가 아직 잘 돌아가는지 확인하는 작은 프로그램이에요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주세요. 윈도우 OCR이 잘못 읽은 사례가 있으면 이슈로 알려 주세요.

## 📄 라이선스

[MIT](LICENSE). 시험 이미지는 코드가 그린 글자뿐이고, 외부 이미지나 글꼴은 넣지 않았어요.
