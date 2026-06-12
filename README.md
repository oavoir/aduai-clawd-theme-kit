# 🐩 Clawd 커스텀 테마 키트 — 내 캐릭터를 바탕화면 마스코트로

Clawd(데스크탑에 사는 AI 마스코트)의 캐릭터를 **내가 만든 캐릭터로 바꾸고, 움직이게**
만드는 키트예요. 직접 코딩 안 해도 됩니다 — **클로드 코드나 코덱스한테 이 폴더를 던지면** 알아서 해줘요.

> Clawd 원본: https://github.com/rullerzhou-afk/clawd-on-desk

---

## 제일 쉬운 방법 (추천)

1. **캐릭터 이미지를 만든다.** GPT/DALL·E에 8가지 표정을 한 장에 그려달라고 하면 됨.
   (idle / 생각 / 작업 / 당황 / 신남 / 알림 / 잠 / 기지개 — 단색 배경, 글자 없이)
   - 픽셀 스타일로 뽑는 프롬프트 예시는 맨 아래 참고.
2. **클로드 코드(또는 코덱스)를 열고**, 이 폴더와 내 이미지를 주면서 이렇게 말한다:

   ```
   이 폴더의 AGENT.md대로, 첨부한 캐릭터 시트로 Clawd 데스크탑 마스코트
   커스텀 테마를 만들고 움직이게 한 다음 내 컴퓨터에 적용해줘.
   ```

3. 끝. 에이전트가 자르기 → 투명 처리 → 움직임 → 적용 → 재시작까지 다 한다.

---

## 폴더 안에 뭐가 있나

```
AGENT.md                      ← 에이전트(클코/코덱스)에게 주는 지시서 (핵심)
README.md                     ← 지금 이 파일
scripts/
  build_assets.py             ← 시트 8컷 자르기 + 투명 + 정렬
  build_anim.py               ← 정지 이미지 → 움직이는 APNG
examples/
  poodle/                     ← 움직이는 실전 예시 (크림 푸들, 그대로 따라하면 됨)
    theme.json
    assets/*.apng
  clawd-original/theme.json   ← 원본 Clawd 테마 (풀옵션 SVG 참고용)
  template-official/theme.json← 공식 템플릿 (각 설정 주석 설명)
```

에이전트한테는 **AGENT.md만 따르라고** 하면 되고, 나머지 examples는 에이전트가 참고한다.

---

## 직접 하고 싶은 사람용 (요약)

1. 테마 폴더: `~/Library/Application Support/clawd-on-desk/themes/<이름>/` (Win은 `%APPDATA%`)
2. `scripts/build_assets.py` 의 경로/매핑 수정 후 실행 → assets 생성
3. `examples/poodle/theme.json` 베껴서 파일명만 교체 (래스터는 `eyeTracking.enabled:false`)
4. `scripts/build_anim.py` 실행 → 움직이는 APNG, theme.json 참조를 `.apng`로
5. `clawd-prefs.json` 에서 `"theme":"<이름>"`, 크기 `"size":"P:3"`
6. 강제 종료 후 재시작 → 우클릭 Theme에서 선택

자세한 함정·옵션은 `AGENT.md` 참고. (특히 **reactions 안 넣으면 끌 때 깨짐** 주의)

---

## 캐릭터 뽑는 프롬프트 (GPT — 32px 일반화 버전)

`[ ]` 세 칸만 갈아끼우면 어떤 캐릭터든 됩니다.

```
Pixel art mascot sprite sheet drawn on a strict LOW-RESOLUTION grid: each
character fits inside a 32x32 pixel grid, where every pixel is a LARGE visible
square block. True retro 8-bit sprite look — hard square edges, NO anti-aliasing,
NO gradients, NO blur, NO 3D shading. Limited flat palette of about 6 colors.
Nearest-neighbor style, like a real NES/SNES sprite.

Character: an extremely simplified cute [캐릭터 — 예: cream-beige toy poodle],
minimal emoji-icon style, [핵심 특징 1~2개 — 예: short rounded ears, a small
purple ribbon bow on top].

Face rules (keep IDENTICAL in every pose): eyes are two single black pixels,
nose is one pixel, mouth is one or two pixels. NEVER big round shocked eyes,
NEVER a jagged zigzag mouth.

Show the SAME character in 8 poses in a 4x2 grid on a flat solid [배경색 — 예:
mint-green] background:
1) idle, 2) thinking with "?", 3) typing on a keyboard, 4) worried with one
blue sweat-drop pixel, 5) happy with sparkles, 6) surprised with "!",
7) sleeping with Zzz, 8) stretching awake.

Same size and style across all 8. NO text, NO labels, NO words.
The pixels must be big and clearly countable — if you zoom in you should see
distinct square blocks, not smooth curves.
```

### 갈아끼우는 칸 3개

| 칸            | 예시                                                            |
| :------------ | :-------------------------------------------------------------- |
| `[캐릭터]`    | cream-beige toy poodle / white cat / yellow chick / round robot |
| `[핵심 특징]` | short ears + purple ribbon / big round glasses / tiny antenna   |
| `[배경색]`    | mint-green / sky-blue / cream                                   |

### 블록감 조절

- 더 **네모네모** → `32x32` 를 **`16x16`** 으로 (거칠고 단순)
- 더 **디테일** → **`48x48`** (곱슬털 등; 푸들은 32가 딱 맞았음)
