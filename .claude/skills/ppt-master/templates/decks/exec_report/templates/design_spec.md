---
deck_id: exec_report
kind: deck
native_structure_mode: structured
category: scenario
summary: 경영 보고서 리포팅 팩 — 차콜/옐로 문서 그리드, 전폭 메시지 밴드, 9pt 재무 표, 결론 선행 페이지 규율
keywords: [executive-report, finance, charcoal-yellow, data-dense, board-pack]
primary_color: "#2E2E38"
canvas_format: ppt43
canvas_width: 1024
canvas_height: 768
canvas_viewbox: "0 0 1024 768"
source_canvas_width: 780
source_canvas_height: 540
source_viewbox: "0 0 780 540"
replication_mode: standard
page_count: 10
placeholders:
  01_cover: ["{{TITLE}}", "{{SUBTITLE}}", "{{AUTHOR}}", "{{DATE}}", "{{CLASSIFICATION}}"]
  02_toc: ["{{PAGE_TITLE}}", "{{TOC_ITEM_1_TITLE}}", "{{TOC_ITEM_1_PAGE}}", "{{TOC_ITEM_2_TITLE}}", "{{TOC_ITEM_2_PAGE}}", "{{TOC_ITEM_3_TITLE}}", "{{TOC_ITEM_3_PAGE}}", "{{TOC_ITEM_4_TITLE}}", "{{TOC_ITEM_4_PAGE}}", "{{TOC_ITEM_5_TITLE}}", "{{TOC_ITEM_5_PAGE}}", "{{TOC_ITEM_6_TITLE}}", "{{TOC_ITEM_6_PAGE}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  02_chapter: ["{{CHAPTER_NUM}}", "{{CHAPTER_TITLE}}", "{{CHAPTER_DESC}}"]
  03_content: ["{{SECTION_NUM}}", "{{SECTION_NAME}}", "{{PAGE_TITLE}}", "{{KEY_MESSAGE}}", "{{WHY_THIS_MATTERS}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03a_content_key_messages: ["{{PAGE_TITLE}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03b_content_chart_commentary: ["{{SECTION_NUM}}", "{{SECTION_NAME}}", "{{PAGE_TITLE}}", "{{KEY_MESSAGE}}", "{{WHY_THIS_MATTERS}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03c_content_dual_chart: ["{{SECTION_NUM}}", "{{SECTION_NAME}}", "{{PAGE_TITLE}}", "{{KEY_MESSAGE}}", "{{WHY_THIS_MATTERS}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03d_content_financial_table: ["{{SECTION_NUM}}", "{{SECTION_NAME}}", "{{PAGE_TITLE}}", "{{KEY_MESSAGE}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03e_content_option_matrix: ["{{SECTION_NUM}}", "{{SECTION_NAME}}", "{{PAGE_TITLE}}", "{{KEY_MESSAGE}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
  03f_content_appendix: ["{{PAGE_TITLE}}", "{{DOC_TITLE}}", "{{CLASSIFICATION}}", "{{PAGE_NUM}}"]
---

# Executive Report Deck — Design Specification

> Public example. All data and entities in slide bodies are illustrative.

---

## I. Template Overview

| Property | Description |
| --- | --- |
| **Template Name** | exec_report |
| **Display Name** | Executive Report Deck |
| **Use Cases** | 반기·분기 경영성과 보고, 이사회 팩, 실사·타당성 검토 리포트, 재무 리뷰 리포트, 옵션 비교 의사결정 문서 |
| **Design Tone** | 발표 자료가 아니라 **읽는 문서**. 3인칭·비인칭·단정형. 열의가 담긴 형용사, 헤지 중첩, 수사 의문문, 1인칭 없음 |
| **Theme Mode** | Mixed — 커버·섹션 divider는 풀블리드 차콜, 본문은 순백 |

한 눈에 이 템플릿을 식별하는 것: **전폭 `#F6F6FA` 메시지 밴드가 y=116.8에 띠로 앉고**,
그 위 좌상단에 숫자 섹션 칩, 아래로 9pt 본문 그리드가 이어지며, 강조는 오직
**옐로 `#FFE600` 짧은 막대** 하나로만 들어간다.

**Anti-mood** (설계 시점에 거부): "마케팅 키노트", "그라디언트 SaaS 대시보드",
"라운드 카드 갤러리", "아이콘 그리드 인포그래픽", "3D·섀도 차트".

**Litmus test**: 페이지 제목만 이어 읽어도 결론이 재구성되고, 모든 표·차트에
`Source:` 줄이 붙어 있으며, 빈 셀이 하나도 없으면 통과.

---

## II. Canvas Specification

| Item | Value |
| --- | --- |
| Canvas | `ppt43` — 1024 × 768, `viewBox="0 0 1024 768"` |
| Source canvas | 780 × 540 pt (13:9, 커스텀 PowerPoint 사이즈) |
| Scale | ×1.31282 균일. 잔여 세로 59px는 콘텐츠 영역에 흡수 |
| Margins | 좌 50 / 우 56 → 콘텐츠 폭 918 (x=50 … 968) |
| Master | `exec-report-master` ("Executive Report") — 순백 배경 사각형 하나. 10페이지 전부 공유 |

---

## III. Color Scheme — LOCKED

생성 SVG에 등장할 수 있는 유일한 HEX 집합. 전부 `[fact]` — 소스
`tokens/report-style.css`의 `--report-*` 역할 토큰.

| Role | HEX | Purpose |
| --- | --- | --- |
| Charcoal | `#2E2E38` | 제목·본문 잉크, 커버/divider 패널, 테이블 헤더 밴드, 기본 차트 시리즈 |
| Accent yellow | `#FFE600` | 섹션 숫자, 블록 헤더 막대, 콜아웃 좌측 룰, 차트에서 **메시지를 지는 단 하나의 시리즈** |
| Grey secondary | `#747480` | 2차 텍스트, 축 라벨, 푸터 |
| Grey rule | `#C4C4CD` | 괘선·헤어라인·차트 기준선 |
| Grey band | `#E1E1E6` | 테이블 행 밴딩 |
| Panel | `#F6F6FA` | 메시지 밴드, 패널, 콜아웃 배경 |
| Paper | `#FFFFFF` | 본문 지면 |
| Data accents | `#009999` `#2C973E` `#0070C0` `#C00000` | 도입 순서 고정, **한 도표에 최대 4색** |

### Color Rules

- **옐로는 텍스트 색이 아니다.** 본문 뒤 대형 배경으로도 쓰지 않는다. 짧은 막대,
  룰, 강조 시리즈 한 개까지가 전부
- **음수는 괄호와 `#C00000`** — `(1,000)`. 앞에 마이너스 기호를 붙이지 않는다
- **한 페이지에 배경 틴트는 최대 2종.** 메시지 밴드·테이블 헤더/합계 밴드·패널만
  틴트를 가진다. 본문 페이지는 그 외 전부 백지
- **금지**: 드롭섀도, 라운드 코너, 그라디언트, 블러, 3D, 반투명 오버레이(사진 위
  스크림 제외), 테이블 세로 괘선, 이중 밑줄

---

## IV. Typography

**A2Z (에이투지체) 락** — 이 덱은 리포지토리 기본값인 Pretendard를 쓰지 않는다.
사용자 지정에 따라 소스 시스템의 리포팅 서체를 재현한다. 9종 웨이트가 설치돼
있으나 소스의 **2컷 규율**을 유지한다: 위계는 굵기가 아니라 **크기**에서 나온다.

| Weight | `font-family` 속성 |
| --- | --- |
| Regular | `'A2Z 4 Regular', A2Z, 'KoPubWorld Dotum', 'Malgun Gothic', sans-serif` |
| SemiBold | `'A2Z 6 SemiBold', A2Z, 'KoPubWorld Dotum', 'Malgun Gothic', sans-serif` |

굵기는 `font-weight`가 아니라 **패밀리명으로 지정**한다 — 합성 볼드를 막고 실제
SemiBold 컷이 나가게 하기 위해서다. A2Z는 Latin + 한글 완성형을 함께 덮되 CJK
한자는 없다(내보내기 시 `latin`/`ea` 슬롯 모두 A2Z로 채워진다).

| Role | 소스 pt | px | Use |
| --- | --- | --- | --- |
| Divider numeral | 88 | 115.5 | 섹션 divider 대형 숫자, 옐로 |
| TOC word | 36 | 47.3 | 목차 표제(예비) |
| Divider title | 32 | 42.0 | 섹션 divider 제목, 흰색 |
| Cover title | 28 | 36.8 | 커버 제목 |
| Headline figure | 20 | 26.3 | KeyFigure 수치 |
| **Page title** | **18** | **23.6** | 모든 본문 페이지 제목, x=98.5 |
| Section numeral | 16 | 21.0 | 좌상단 섹션 칩 숫자 |
| Key message | 14 | 18.4 | 메시지 밴드, 블록 헤더 |
| Lead | 13 | 17.1 | 옵션 칼럼 제목 |
| KPI label | 12 | 15.8 | 목차 행, 핵심 메시지 주장문 |
| Body | 10 | 13.1 | 목차 페이지 번호 |
| **Body small** | **9** | **11.8** | **이 덱의 주력 크기** — 불릿, 코멘터리, 지표 행 |
| Table | 8 | 10.5 | 모든 표 셀 |
| Caption | 7 | 9.2 | 단위 노트, 차트 값 라벨, 탭 스트립 |
| Footnote | 6.4 | 8.4 | 푸터, `Source:` 줄, 각주 |
| Chart label | 6 | 7.9 | 차트 축 라벨 |

- 제목은 **문장형 대소문자**(sentence case). 전부 대문자·끝점 없음
- 볼드는 **수치와 정의어에만**. 강조용 이탤릭 없음, 이모지·느낌표 없음
- 행간: 본문 1.34, 메시지 밴드 1.21, 표 1.25, 커버/divider 1.05

---

## V. Signature Design Elements

### 고정 밴드 (본문 페이지, 절대 옮기지 않는다)

```
┌──────────────────────────────────────────────────────────────┐
│      1 2 3 4              y=56    탭 스트립 x=102.4          │
│  ①                        y=64.1  섹션 칩 숫자 21.0          │
│  Working                  y=86.5  섹션 칩 이름 11.8          │
│         Page title        y=108.1 제목 23.6 SemiBold x=98.5  │
├──────────────────────────────────────────────────────────────┤ y=116.8
│  전폭 #F6F6FA 메시지 밴드, 높이 63, 텍스트 18.4 x=50         │
├──────────────────────────────────────────────────────────────┤ y=179.8
│  Why this matters  …      y=206.4                            │
│                                                              │
│  콘텐츠 영역  y=228 … 716  (x=50, w=918)                     │
│                                                              │
├──────────────────────────────────────────────────────────────┤ y=734 헤어라인
│  doc title        classification            Page X of Y      │ y=747
└──────────────────────────────────────────────────────────────┘
```

커버와 섹션 divider는 **푸터를 달지 않는다**.

### 블록 헤더 (`▌`)

옐로 9.2 × 18.4 막대 + 9.2 간격 + 18.4 SemiBold 표제. 우측 끝에 9.2 회색 단위
노트가 붙는다. **표제는 라벨이 아니라 결론을 적는다** — "Working capital"이 아니라
"Working capital absorbed KRW 4.2bn of cash in 1H26".

### 콜아웃 / KeyFigure

`#F6F6FA` 패널 + **좌측 5.25 룰**. 핵심 수치는 옐로 룰, 주의 항목은 `#C00000` 룰.
내부는 26.3 수치 + 11.8 설명 두 줄.

### 표

가로 헤어라인만, **세로 괘선 없음**. 차콜 헤더 밴드, 합계 위에 1.97 차콜 룰 하나
(이중 밑줄 금지). 행이 8줄을 넘으면 `#E1E1E6` 밴딩을 켠다. 빈 셀은 두지 않는다 —
해당 없음은 `n/a`, 의미 없음은 `n/m`.

### 차트

평면 2D 전용. 막대·기둥은 **0 기준선**, 축을 끊으면 명시한다. 직접 라벨링이 되면
범례를 빼고, 데이터 라벨을 보이면 그리드선을 뺀다 — 둘 다 빼지는 않는다. 모든
시리즈를 차콜/회색으로 두고 **메시지를 지는 하나만 옐로**로 올린다. 표·차트와 그
제목·단위·각주·`Source:` 줄은 **하나의 단위**로 절대 분리하지 않는다.

### 레이아웃

넉넉한 여백, 좌측 정렬 단일 측정선. **한 페이지 한 주장.** 메시지 밴드 아래는 2·3·4
등분 칼럼(거터 21) 또는 전폭 블록 하나이며, 블록 사이는 26.3. 텍스트를 도표 주위로
흘리지 않는다.

### 아이콘

**아이콘 시스템이 없다.** 유니코드 글리프(`▌` `▶` `■` `●` `※` `→`)와 번호 사각형
(17 × 17 차콜 정사각 + 흰 볼드 숫자)만 쓴다. 새 아이콘이 정말 필요하면 Lucide
`stroke-width: 1.5`를 대체재로 쓰되 대체 사실을 명시한다.

---

## VI. Page Roster

모든 페이지는 마스터 `exec-report-master`("Executive Report", 순백 배경)를 공유한다.
구조화 콘텐츠는 `object` 슬롯(`binding="proxy"`)에 가상 표본 내용으로 그려져 있어
각 SVG가 그 자체로 완결된 페이지 미리보기다.

| File | Role | Layout key / picker name | 설명 |
| --- | --- | --- | --- |
| `01_cover.svg` | cover | `01_cover` / Title Page | 풀블리드 차콜. 옐로 84 × 5.25 룰 아래 36.8 제목 → 23.6 부제 → 조직명 → `As of` 일자, 하단에 보안등급. 푸터·페이지번호 없음 |
| `02_toc.svg` | toc | `02_toc` / Contents | 번호 + 섹션명 + 페이지의 6행. 행 높이 55, 행마다 하단 헤어라인. 하위 하위 레벨을 만들지 않는다 |
| `02_chapter.svg` | chapter | `02_chapter` / Section Divider | 풀블리드 차콜. 115.5 옐로 숫자 → 42.0 흰 섹션명 → 15.8 하위 항목. 푸터 없음 |
| `03_content.svg` | content | `03_content` / Content · Base | 본문 기본 셸. 칩·탭 스트립·제목·메시지 밴드·Why 줄까지만 고정하고 y=228 아래는 Executor가 자유 구성 |
| `03a_content_key_messages.svg` | content | `03a_content_key_messages` / Content · Key Messages | 좌측에 번호 붙은 주장 3–5개(주장 한 줄 + 근거 한 줄), 우측 275.7 레일에 KeyFigure 4장. 메시지 밴드·칩 없음 |
| `03b_content_chart_commentary.svg` | content | `03b_content_chart_commentary` / Content · Chart + Commentary | 1.05fr / .95fr 분할(거터 36.8). 좌측 기둥 차트 + `Source:`, 우측 SummaryCard 불릿 + KeyFigure |
| `03c_content_dual_chart.svg` | content | `03c_content_dual_chart` / Content · Dual Chart | 등분 2단 차트. 우측 차트 아래 `#F6F6FA` 콜아웃으로 추정치·권고를 단다 |
| `03d_content_financial_table.svg` | content | `03d_content_financial_table` / Content · Financial Table | 1.4fr 손익 그리드(10행 + 합계행) / 1fr 지표 스택 6행 + KeyFigure + 번호 각주. 분산 열은 우측 정렬, 음수는 괄호·마룬 |
| `03e_content_option_matrix.svg` | content | `03e_content_option_matrix` / Content · Option Matrix | 3등분 옵션 칼럼(거터 31.5). 옵션마다 미니 기둥 차트 → 1.97 룰 → 연말 현금 → 3행 미니 표. 선택안만 옐로 |
| `03f_content_appendix.svg` | content | `03f_content_appendix` / Content · Appendix | 등분 2단. 좌측 작성 기준 불릿 + `Prepared by` 콜아웃, 우측 통계 기준 조정표 + 각주. 메시지 밴드·칩 없음 |

종료(ending) 페이지는 두지 않는다 — 소스 문서 구조가 타이틀 → 목차 → 핵심 메시지 →
본문 → 부록으로 끝나며, 감사 페이지는 이 톤에 없다.

---

## VII. Voice and Number Conventions

이 시스템의 산출물이 시스템처럼 보이게 만드는 규칙. 일반 작성론이 아니라 이
템플릿의 표기 계약이다.

- **결론 선행.** 모든 페이지가 메시지 밴드에서 답을 먼저 말하고, 아래 도표는 그
  근거다. 모든 섹션이 "그래서 무엇"에 답한다
- **본문 진입 전 `Why this matters` 한 줄.** 콘텐츠 페이지의 첫 줄이다
- **출처는 선택이 아니다.** 모든 표·차트에 `Source:` 줄. 추정치는 추정이라고 적고
  전제를 함께 적는다. 권고는 `Recommendation:`으로 라벨링한다
- **수치** — 통화는 문서 내에서 KRW mn 또는 KRW bn으로 통일. 비율·배수는 소수
  한 자리, 헤드라인 통화 수치는 정수. 음수는 괄호 `(1,000)`. 포인트 변화는 `pp`,
  성장률은 `% y/y` 또는 `CAGR FY23–FY26`. 기간은 `FY26` `1H26` `4Q26`, 날짜는
  `22 August 2026`
- **불릿** — 1단계 권장, 최대 2단계. 각 항목은 1–2줄의 완결된 생각. 한 묶음에 5개
  초과 금지

---

## VIII. Anti-Pattern Checklist (작성 시점에 거부)

- [ ] 옐로를 텍스트 색이나 대형 배경으로 쓴 페이지
- [ ] 한 도표에 5색 이상, 또는 강조 시리즈가 둘 이상인 차트
- [ ] 세로 괘선이 있는 표, 이중 밑줄 합계, 빈 셀
- [ ] `Source:` 줄이 없는 표·차트
- [ ] 라벨만 적은 도표 제목("Working capital" 같은 명사구)
- [ ] 커버·divider에 푸터나 페이지 번호를 단 경우
- [ ] 배경 틴트 3종 이상, 라운드 코너, 드롭섀도
- [ ] 기관 로고·워드마크를 넣은 경우
