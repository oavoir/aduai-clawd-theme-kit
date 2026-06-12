# AGENT.md — Clawd 데스크탑 마스코트 커스텀 테마 만들기 (클로드 코드 / 코덱스용 지시서)

> 너(클로드 코드 또는 코덱스)에게 주는 지시서다. 사용자가 만든 캐릭터 이미지를
> Clawd(clawd-on-desk) 데스크탑 펫의 **커스텀 테마**로 만들고, 움직이게 하고,
> 실제로 적용해서 바탕화면에 띄우는 것이 목표다. 아래 순서와 함정을 그대로 따르면 된다.

---

## 전제 / 경로

- Clawd 레포는 보통 `~/clawd-on-desk` 에 clone 되어 있다. 없으면:
  `git clone https://github.com/rullerzhou-afk/clawd-on-desk.git ~/clawd-on-desk && cd ~/clawd-on-desk && npm install`
- 커스텀 테마는 **userData 폴더**에 둔다 (레포 안 아님):
  - macOS: `~/Library/Application Support/clawd-on-desk/themes/<테마id>/`
  - Windows: `%APPDATA%/clawd-on-desk/themes/<테마id>/`
  - Linux: `~/.config/clawd-on-desk/themes/<테마id>/`
- 테마 폴더 구조: `<테마id>/theme.json` + `<테마id>/assets/<이미지파일들>`
- `<테마id>` = 폴더명. 이게 prefs의 `theme` 값과 같아야 한다.

## 사용자에게 받을 것

1. 캐릭터 **스프라이트 시트 1장** (8포즈가 한 장에 격자로 든 PNG). 권장 포즈 순서:
   idle / thinking / working / error / happy / notification / sleeping / waking
   - 없으면: GPT/DALL·E로 뽑게 안내. 배경은 **단색**(예: 민트), 글자/라벨 없이.
2. 또는 상태별 개별 이미지 8장.

---

## 작업 순서

### 1) 시트를 8컷으로 자르고 투명·정렬 처리

- `scripts/build_assets.py` 를 쓴다. **반드시 위쪽 경로/매핑을 사용자 것에 맞게 수정**:
  - `SRC` = 자른 셀 또는 원본 이미지 폴더
  - `OUT` = `<userData>/themes/<테마id>/assets`
  - 시트가 4x2 격자면 ffmpeg `crop=W:H:X:Y` 로 먼저 8칸으로 자른 뒤 넣는다.
- 이 스크립트가 하는 일: **단색 배경 제거(투명) → 캐릭터 bbox crop → 512 정사각 캔버스에
  바닥 고정·중앙 정렬 → webp 저장.** 픽셀 유지를 위해 리사이즈는 `Image.NEAREST`.
- 배경색이 민트가 아니면 `is_bg()` 함수의 색 판정을 그 배경색에 맞게 바꿔라.

### 2) theme.json 작성

- `examples/poodle/theme.json` 을 **그대로 베끼고 파일명만** 바꾸는 게 가장 안전하다
  (움직이는 래스터 테마의 검증된 실전 예시다).
- 핵심 필드:
  - `viewBox`: `{0,0,512,512}` (assets가 512 정사각이면 그대로)
  - `layout.contentBox` + `centerX`/`baselineY`/`visibleHeightRatio` → 래스터는 이 값으로
    크기·위치가 정해진다. build_assets.py 기본값(HTARGET 430, BASELINE 496)을 쓰면
    poodle 예시의 layout 값을 그대로 쓰면 된다.
  - `eyeTracking: { "enabled": false }` ← **래스터(PNG/APNG)는 반드시 끈다.**
    (눈동자 커서추적은 idle이 SVG일 때만 가능)
  - `states`: 8개 상태 → 각자 파일명.
- 전체 옵션의 의미는 `examples/template-official/theme.json`(주석 달림),
  풀옵션 SVG 버전은 `examples/clawd-original/theme.json` 참고.

### 3) ⚠️ 함정 — reactions 꼭 넣어라

- `reactions` 블록이 없으면 사용자가 **마우스로 끌 때 깨진 이미지 아이콘**이 뜬다.
  (기본값이 존재하지 않는 `clawd-react-drag.svg`를 찾기 때문)
- 반드시 존재하는 파일로 매핑해라. 최소:
  ```json
  "reactions": {
    "drag":       { "file": "<happy류>.apng" },
    "clickLeft":  { "file": "<happy류>.apng", "duration": 1800 },
    "clickRight": { "file": "<notification류>.apng", "duration": 1800 }
  }
  ```

### 4) 움직임(애니메이션) 입히기 — 선택이지만 강추

- 정지 이미지면 표정만 바뀌고 안 움직인다. 살아있게 하려면 `scripts/build_anim.py` 실행.
- 이 스크립트: 정지 webp → 동작별로 통통/숨쉬기/폴짝/떨림/깜빡 프레임 생성 →
  **APNG**(투명 유지) 저장. 픽셀 유지(NEAREST), 바닥 고정.
- 그 다음 theme.json의 `.webp` 참조를 전부 `.apng` 로 바꾼다.
- 속도=`dur`(ms), 폭=각 동작 함수의 amplitude 숫자로 조절.

### 5) 적용 + 재시작

- prefs에서 테마 선택:
  - 파일: `<userData>/clawd-prefs.json`
  - `"theme": "<테마id>"` 로 변경.
  - 크기 조절: `"size": "P:<숫자>"` (긴 변의 %; 작게=숫자↓. 예 P:3).
- 재시작 (graceful quit 말고 강제 종료 후 재실행 — 그래야 prefs 안 덮어씀):
  ```bash
  pkill -f "clawd-on-desk/launch.js"; pkill -f "clawd-on-desk/node_modules/electron"
  sleep 2; cd ~/clawd-on-desk && npm start &
  ```
- 또는 사용자가 직접: 마스코트 **우클릭 → Theme → <테마이름>** 선택.

### 6) 검증

- `<userData>/session-debug.log` 에 theme 관련 error 없는지 확인.
- 사용자에게 "푸들 떴는지 / 끌면 깨짐 없는지 / 크기 적당한지" 물어 확정.

---

## 요약 체크리스트

- [ ] 8컷 = idle, thinking, working, error, happy(attention), notification, sleeping, waking
- [ ] 배경 투명, 512 정사각, 바닥 정렬, NEAREST(픽셀 유지)
- [ ] eyeTracking.enabled = false (래스터)
- [ ] reactions 블록 채움 (드래그 깨짐 방지)
- [ ] (선택) APNG로 움직임, theme.json 참조 .apng 로 교체
- [ ] clawd-prefs.json theme = 테마id, size 조절
- [ ] 강제 종료 후 재시작, 로그 확인
