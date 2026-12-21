---
deck_id: halifax_mmr
kind: deck
native_structure_mode: structured
category: brand
summary: Halifax Holdings 월간 경영보고(MMR) — 국문 재무 리포팅 팩, 9pt 고밀도 재무 그리드, 네이비/틸 밴드 테이블, 문자 배지 코멘터리
keywords: [halifax, mmr, monthly-report, finance, korean]
primary_color: "#004165"
canvas_format: ppt43
canvas_width: 1024
canvas_height: 768
canvas_viewbox: "0 0 1024 768"
source_canvas_width: 960
source_canvas_height: 720
source_viewbox: "0 0 960 720"
replication_mode: fidelity
page_count: 8
placeholders:
  01_cover: ["{{TITLE}}", "{{SUBTITLE}}", "{{PAGE_NUM}}"]
  03a_content_issue_log: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03b_content_financial_table: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03c_content_two_col_table: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03d_content_chart_commentary: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03e_content_stacked_tables: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03f_content_quadrant: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
  03g_content_diagram: ["{{PAGE_TITLE}}", "{{PAGE_NUM}}"]
---

# Halifax MMR Monthly Pack — Design Specification

> Public example. All data and entities in slide bodies are illustrative.

---

## I. Template Overview

| Property | Description |
| --- | --- |
| **Template Name** | halifax_mmr |
| **Display Name** | Halifax MMR Monthly Pack |
| **Use Cases** | 월간 경영보고(MMR), 이사회·투자자 월간 팩, PE 포트폴리오 운영 보고, 국문 재무 리포팅 |
| **Design Tone** | 운영자의 메모 — 팔지 않고 서술한다. 모든 형용사 뒤에 숫자가 붙고, 여백이 남은 페이지는 항목이 빠진 페이지다 |
| **Theme Mode** | Light — 순백 지면, 배경 이미지·블리드·헤더 밴드 없음 |

한 눈에 이 템플릿을 식별하는 것: **네이비 `#004165` 15pt 볼드 타이틀이 하단 정렬로 y≈96에 앉고**, 그 아래 전면이 9pt 재무 그리드로 채워진다. 구조는 괘선이 아니라 **색 밴드와 0.75px 흰 거터**가 만든다. 장식은 없다.

**Anti-mood** (설계 시점에 거부): "마케팅 키노트", "아이콘 그리드 인포그래픽", "라운드 카드 대시보드", "그라디언트 SaaS 리포트".

**Litmus test**: 흑백으로 인쇄해도 위계가 남고, 모든 수치에 단위·기간·증감 방향이 붙어 있으며, 아이콘이 하나도 없으면 통과.

---

## II. Color Scheme — LOCKED

생성 SVG에 등장할 수 있는 유일한 HEX 집합.

| Role | HEX | Pantone | Purpose |
| --- | --- | --- | --- |
| Primary navy | `#004165` | 302 | 모든 타이틀, 1차 그룹 밴드, 섹션 룰, 운영사 노드. 이 시스템의 유일한 지배색 |
| Slate teal | `#3F859E` | 7458 | 2차 그룹 밴드(YTD), 콜아웃 채움, 자기주식 노드, 배지 `B` |
| Band pale | `#D1E6EF` | — | 컬럼 헤더·소계 밴드. Pantone이 아니라 저자 틴트 — 소스에서 340회, 검정 다음으로 많다 |
| Band grey | `#EBEBEB` | — | 2단계 소계 밴드(재무상태표 1./2., 월별 추이), 차트 내부 옅은 괘선 |
| Cool grey | `#9A9B9C` | CG 7 | 괘선·구분선·2차 차트 시리즈. 소스 최다 사용 그레이 |
| Charcoal set | `#6A6B6D` / `#4D4F53` / `#48484A` | — | SPC 노드, 배지 `C`, 어두운 차트 시리즈 |
| Signal blue | `#007AC9` | 3005 | 모든 콤보 차트의 MoM 증감선, 펀드 노드 |
| Chart series | `#7AB800` `#008566` `#3DB7E4` `#C2DEEA` `#57068C` `#D5D6D2` | 376 / 3288 / 298 / 290 / 2597 / CG2 | 차트 전용, 선언된 순서대로 |
| Change flag | `#C00000` / `#C82121` / `#FEFBFB` | — | 이번 달 변동값 / perimeter 파선 / perimeter 채움 |

### Color Rules

- **빨강은 단 하나의 의미** — "이번 달 바뀐 것". 지분구조도는 전월 수치를 검정, 당월 수치를 빨강으로 나란히 놓고 거래 범위를 빨간 파선으로 두른다. 강조·경고·부정 표현에 빨강을 쓰지 않는다
- **한 페이지에 채움색은 최대 2종 + 흰색**
- 밴드 위계는 `#004165` → `#3F859E` → `#D1E6EF` → `#EBEBEB` 순으로만 내려간다. 건너뛰거나 뒤집지 않는다
- **금지**: 그라디언트, 드롭섀도, 이너섀도, 블러, 3D, 반투명 오버레이, 사진, 일러스트, 텍스처

---

## III. Typography

Install-local Pretendard lock. 소스의 Cambria(라틴) + 맑은 고딕(한글) 혼합 스택은 재현하지 않으며, 스택의 `'Malgun Gothic'` 폴백이 한글 질감을 이어받는다.

| Weight | `font-family` 속성 | `font-weight` |
| --- | --- | --- |
| 400 | `Pretendard, 'Malgun Gothic', sans-serif` | (없음) |
| 700 | `Pretendard, 'Malgun Gothic', sans-serif` | `700` |

**소스는 5개 크기만 쓴다**는 규율이 이 덱의 뼈대다. 아래 px는 소스 pt × 64/45 (pt→px 4/3 × 캔버스 16/15):

| Role | 소스 | px | 내보내기 pt | Use |
| --- | --- | --- | --- | --- |
| Cover title | 32pt | 45.5 | 34.1 | 커버 기관명, regular |
| Cover sub | 24pt | 34 | 25.5 | 커버 기간 줄, regular |
| Page title | **15pt B** | **21.5** | 16.1 | 모든 페이지 타이틀, `#004165`, 하단 정렬 |
| Section label | 11pt B | 15.5 | 11.6 | 섹션 헤더 라벨, `#004165` |
| Node / callout | 10pt B | 14 | 10.5 | 조직도 노드, 콜아웃, 범례 키 |
| **Body / every cell** | **9pt** | **12.8** | 9.6 | 모든 테이블 셀, 모든 불릿, 지분율 라벨 |
| Badge / page no. | 8pt | 11.5 | 8.6 | 배지 문자(흰색 볼드), 페이지 번호(검정) |
| Unit / footnote | 7pt | 10 | 7.5 | 섹션 헤더 아래 단위 줄, 각주 |

- **이탤릭은 의미론적**: 재무 테이블에서 *비율*을 표시한다 — `% margin`, `MoM △ %`, `Budget △ %`, `YoY △ %`. 절대값은 정체, 볼드는 소계. 이 외의 이탤릭 용법은 없다
- **밑줄은 단 한 곳**: 빨간 `Transaction perimeter` 라벨
- 행간: 테이블 셀·단일행 라벨 1.05, 코멘터리·불릿 1.25

---

## IV. Signature Design Elements

### 페이지 그리드 (고정)

```
┌────────────────────────────────────────────────────────┐
│                                                        │
│  PAGE TITLE          y=96.5 baseline, 21.5/700 navy    │  ← x=51, 하단 정렬. 절대 옮기지 않는다
│  ─ content top y=117 ───────────────────────────────   │
│                                                        │
│  콘텐츠 컬럼 x 51 → 973 (w 922)                          │
│  2단: 445 + 32 + 445 @ x 51 / 528                       │
│  4분면: 451 + 20 + 451 @ x 51 / 522, 행 y 114 / 434      │
│                                                        │
│  각주 y≈700, 10px                          페이지 번호   │  ← x=959, baseline 745, 11.5px
└────────────────────────────────────────────────────────┘
```

1. 타이틀은 x=51 / baseline 96.5 고정. 가운데 정렬하지 않고, 길이에 관계없이 베이스라인이 움직이지 않는다
2. 하단 25px에는 페이지 번호 외에 아무것도 없다
3. 콘텐츠 폭은 922 또는 그 정수 분할. 재무 그리드 페이지만 908로 좁혀 페이지 번호 자리를 비운다
4. 한 페이지 한 주제, 그리고 그 주제가 페이지를 가득 채운다
5. **코멘터리는 언제나 도해 아래**에 놓인다. 옆이 아니다

### 테이블 문법 — 이 시스템의 핵심

괘선이 아니라 **색 밴드 + 0.75px 흰 거터**가 구조를 만든다.

| 요소 | 규격 |
| --- | --- |
| 그룹 밴드 | `#004165` 흰색 9.6pt 볼드 중앙 — 기간 그룹(`2030.07`) 위에 걸침. YTD 그룹은 `#3F859E` |
| 컬럼 헤더 행 | `#D1E6EF`, 검정 볼드, 우측 정렬, **35.1px** (`Budget △ %` 2줄 라벨 수용) |
| 소계 행 | `#D1E6EF` 재사용 + 볼드 + 위아래 `#9A9B9C` 헤어라인. 2단계 소계는 `#EBEBEB` |
| 본문 행 | 흰색, 9.6pt regular, **17.6px**, 값 우측 정렬·수직 중앙, 라벨 좌측 정렬 |
| 세로 구분 | 컬럼 그룹 사이 **0.75px 흰색** — 밴드가 유색이라 선이 아니라 틈으로 읽힌다 |
| 가로 구분 | 섹션이 바뀌는 자리에만 0.75px `#9A9B9C` |
| 셀 패딩 | 좌우 3.2 |
| 하위 항목 | 라벨 셀에서 17.5px 들여쓰기. 불릿을 쓰지 않는다 |
| 노선·CapEx 테이블 | 섹션명과 단위를 함께 실은 **전폭 네이비 타이틀 밴드**: `고속 (단위: 백만원, %)` |

### 섹션 헤더

도형이 아니라 **투명 2행 테이블**이다: 15.5/700 네이비 라벨 → 패널 전폭에 걸친 **1px `#004165` 룰** → 그 아래 10px 단위 줄. 룰 위 여백 2px. 이 시스템의 유일한 수평 강조선이며, 템플릿에서는 Layout 원자(`data-pptx-layer="layout"`)로 고정된다.

### 코멘터리 배지

도해와 코멘터리를 잇는 **18px 원** — 같은 톤 또는 밝은 톤의 2px 링을 두른 채움 원 안에 8.6pt 볼드 흰 대문자(`A`, `B`, `C`). 배지는 항상 두 번 나타난다: 도해 위에 한 번, 해당 코멘터리 줄머리에 한 번. 코멘터리 본문은 9.6pt 검정, 행간 1.25.

### 조직도

- 노드: `roundRect` r=6, 132.8 × 59.6, 평면 채움, 테두리 없음, 10.5pt 볼드 흰색 중앙
- 노드 색은 의미론적: 네이비=운영사, `#007AC9`=펀드, `#6A6B6D`=SPC, `#3F859E`=자기주식
- 커넥터: 0.75px 검정 직교 엘보(`bentConnector3`), **화살촉 없음**
- Perimeter: `#FEFBFB` 채움 + **1.4px `#C82121` 파선**, 위에 밑줄 친 빨간 `Transaction perimeter` 라벨

### 아이콘 — 없음

**Lucide·Heroicons 등 어떤 아이콘 세트도 이 템플릿에 들여오지 않는다.** 아이코노그래피를 대신하는 것:

| 장치 | 글리프 | 의미 |
| --- | --- | --- |
| 불릿 | `▪` (네이티브 불릿으로 매핑) | 리스트 항목 |
| 범례 배지 | 18px 원 + 흰 대문자 | 코멘터리 ↔ 도해 연결 |
| 증감 | `△` | 비교 기간 대비 변동 |
| 귀결 | `→` | "따라서" |
| 범위 | `↔` | "…에서 …까지" |
| 병렬 | `·` | 대등한 수치를 잇는다 |
| 부연 | `—` | 코멘터리 내 삽입구 |
| 영 / 미정의 | `-` / `n.m.` | 0 / 의미 없는 비율 |

### 표기 규약 (그대로 따를 것)

- **단위는 섹션 타이틀 바로 아래 괄호로 선언**: `(단위: 백만원)`, `(단위: 백만원, %)`, `(대)`
- **금액은 백만 단위 + 천단위 구분**: `1,000`, `12,000`. 큰 반올림 수치는 산문에서 억원으로: `총 10억원`
- **음수는 괄호**, 마이너스 기호를 쓰지 않는다: `(2.0%)`, `(200)`, `(10,000)`
- **0은 `-`**, 의미 없는 비율은 **`n.m.`**
- **기간은 어포스트로피 + 두 자리**: `’30.07`, `’30.07 YTD`
- **주체 태그가 이슈 제목을 이끈다**: `(공통)`, `(가상A)`, `(가상B)`
- **각주는 `Note:` + 괄호 인덱스**: `Note: (1) 운행단가 = 운송수입 / 운행대수`
- 이월 이슈는 이전 팩의 번호를 유지한다

---

## V. Page Roster

모든 페이지는 마스터 `halifax-mmr-master` ("Halifax MMR", 순백 배경)를 공유한다. 콘텐츠 페이지의 도해·테이블은 `object` 슬롯(`binding="proxy"`)에 가상 표본 내용으로 그려져 있어, 각 SVG가 그 자체로 완결된 페이지 미리보기다.

| File | Role | Layout key / picker name | 설명 |
| --- | --- | --- | --- |
| `01_cover.svg` | cover | `01_cover` / Cover | 순백 커버. 네이비 45.5px 기관명 + 34px 기간 두 줄 블록, x=51. 이미지·로고 없음 |
| `03a_content_issue_log.svg` | content | `03a_content_issue_log` / Content · Issue Log | 4열 이월 이슈 그리드 (`#` 41 / `항목` 174 / `내용` 360 / `대응 방안 등` 347), `#D1E6EF` 헤더 밴드, 가변 높이 본문 행 |
| `03b_content_financial_table.svg` | content | `03b_content_financial_table` / Content · Financial Table | 전폭 손익 그리드. 네이비 `2030.07`(7열) + 틸 `2030.07 YTD`(5열) 그룹 밴드, 2줄 컬럼 헤더, 소계 밴드 2단계, 이탤릭 비율. 폭 908로 좁혀 페이지 번호 열 확보 |
| `03c_content_two_col_table.svg` | content | `03c_content_two_col_table` / Content · Two Column | 좌우 445px 패널. 각 패널에 섹션 룰(Layout 원자) + 라벨 + 단위 + 테이블. 가상A/가상B 병렬, 재무상태표·유동성 |
| `03d_content_chart_commentary.svg` | content | `03d_content_chart_commentary` / Content · Chart and Commentary | 전폭 섹션 룰 + 적층 막대 & `#007AC9` MoM 선 도해, 그 **아래** 배지 코멘터리 3줄과 `Note:` 각주 |
| `03e_content_stacked_tables.svg` | content | `03e_content_stacked_tables` / Content · Stacked Tables | 전폭 네이비 타이틀 밴드 2개(Layout 원자)를 얹은 적층 밴드 테이블. 노선별 수입·CapEx |
| `03f_content_quadrant.svg` | content | `03f_content_quadrant` / Content · Quadrant | 2×2 패널, 각 패널이 자기 섹션 룰과 소형 테이블을 갖는다. 차량 대수·자산 분석 |
| `03g_content_diagram.svg` | content | `03g_content_diagram` / Content · Ownership Diagram | 지분구조도 — roundRect 노드 + 직교 엘보 + 빨간 파선 perimeter, 우측 레일에 매입 현황 테이블과 Proposed transaction |

---

## VII. Placeholder Overrides

프론트매터 `placeholders:`는 각 페이지가 노출하는 **텍스트 슬롯만** 선언한다 — `{{TITLE}}` / `{{SUBTITLE}}` (커버), `{{PAGE_TITLE}}`, `{{PAGE_NUM}}`.

콘텐츠 영역은 `{{CONTENT_AREA}}` 마커 대신 `object` 슬롯(`binding="proxy"`)에 **가상 표본 도해·테이블**로 채워져 있다. 이 덱의 콘텐츠는 자유 배치 블록이 아니라 고정된 격자 문법이므로, 빈 마커보다 완성된 격자를 보여주는 편이 재사용에 유리하다. Executor는 슬롯 안의 값·라벨·행 수를 교체하되 **격자 규격(행 높이 17.6 / 헤더 35.1 / 밴드 위계 / 셀 패딩 3.2 / 우측 정렬)은 보존**한다.

---

## VIII. Anti-Pattern Checklist (작성 시점에 거부)

- [ ] §II 표 밖의 HEX
- [ ] 한 페이지에 채움색 3종 이상
- [ ] "이번 달 변동" 외의 용도로 쓰인 빨강
- [ ] 그라디언트·그림자·블러·라운드 카드·사진·텍스처
- [ ] 아이콘, 픽토그램, 이모지
- [ ] 타이틀 위치·정렬 변경, 하단 25px에 페이지 번호 외 요소
- [ ] 단위 선언 없는 재무 테이블
- [ ] 마이너스 기호로 표기한 음수, `0`으로 표기한 영, 비율 자리의 빈 셀
- [ ] 숫자가 붙지 않은 코멘터리 줄
- [ ] 도해 **옆**에 놓인 코멘터리
- [ ] 존댓말 종결(`-습니다`) — 이 팩은 `-음/-임/-함` 명사형 종결이다
- [ ] `EBITDA`·`MoM`·`n.m.` 등 영문 재무 어휘의 한글 번역
