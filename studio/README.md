# Slide Master Studio 1.4.0

[Windows x64 설치 파일](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Setup.exe) · [릴리스와 SHA256SUMS](https://github.com/taehun656/slide-master/releases/tag/studio-v1.4.0) · [한국어 사용안내](src/Guide.txt) · [빌드](BUILD.md) · [배포 고지](NOTICE.md)

## 처음 실행하기

1. **Setup.exe는 미서명**입니다. Windows에서 게시자 확인 경고가 나타날 수 있습니다. 신뢰할 수 있는 위치에 단독 저장하고 PowerShell에서 `Get-FileHash .\Setup.exe -Algorithm SHA256` 결과를 릴리스의 SHA256SUMS와 비교하세요. 조직의 실행 정책을 따르세요.
2. 설치하면 현재 사용자 계정의 `%LOCALAPPDATA%\Programs\Slide Master Studio 1.4`에 프로그램이 생깁니다. 시작 메뉴에서 실행하세요. 바탕 화면 바로가기는 선택 사항입니다. 로컬 작업에는 Python, Git, 터미널, AI 계정이 필요 없습니다.
3. **전략 차트 · 열 연결**에서 예제 12장을 불러오거나 [가상 Excel](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Strategy.xlsx)을 **Excel 표 → 차트**로 엽니다. 첫 행은 머리글, 첫 열은 범주, 다음 열은 매출(억원)처럼 단위를 붙입니다. 시트당 A1에서 시작하는 표 하나를 사용합니다.
4. 미리보기에서 페이지별 배치와 차트를 선택하고 PPTX로 저장하세요. [결과 PPTX](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Strategy.pptx)와 [PowerPoint 렌더 모음](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Strategy.png)은 모두 가상 사례입니다.
5. Windows 설정의 설치된 앱에서 제거합니다. 이전 버전과 공유하는 `%LOCALAPPDATA%\SlideMasterStudio`의 작업·계정 정보, 별도로 설치한 글꼴, 저장한 결과는 남습니다. 이 폴더를 타인과 공유하지 마세요.

## PowerPoint에서 색 바꾸기

1. Studio에서 디자인을 고르면 대표색과 보조색이 표시됩니다. 공개 목록의 대표색을 강조색 1로 두고 나머지 다섯 색은 색상환을 이용해 생성합니다. 브랜드의 공식 보조색과 다를 수 있습니다.
2. 저장한 PPTX를 Windows PowerPoint에서 열고 **디자인 → 변형 → 더 보기 → 색**에서 색상 세트를 선택하세요. 전체 디자인을 바꾸면 글꼴이나 배치도 달라질 수 있습니다. 원본을 유지하려면 다른 이름으로 저장하세요.
3. [대표 5장 비교](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Overview.png)와 [기본 차트 비교](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/excel-compare.png)는 왼쪽부터 Studio, Aspect, Red Violet입니다. [전략 전체 렌더](https://github.com/taehun656/slide-master/releases/download/studio-v1.4.0/Strategy.png)와 같은 자료를 사용했습니다.
4. 일반 비교에서 고유하게 인식한 실적·계획·전년은 강조색 1·2·3, 나머지는 입력 순서를 따릅니다. 워터폴의 증가·감소·합계도 1·2·3입니다. 색을 바꾼 뒤 부호와 범례를 확인하세요. 사용자가 색을 직접 지정한 요소와 그림은 자동 변경 대상에서 제외됩니다.

## 입력과 구독

- 기본 연결은 기존 ChatGPT 구독입니다. [공식 Codex CLI](https://developers.openai.com/codex/cli/)가 별도로 필요합니다. 앱에서 도구를 확인한 뒤 공식 브라우저 로그인과 연결 검사를 진행하세요. 지원되는 계정·모델과 남은 한도는 제공자 정책에 따릅니다. Codex는 앱 전용 작업 폴더에 인증을 저장합니다.
- 구독 초안 생성에 동의하면 주제와 왼쪽 자료가 OpenAI로 전송됩니다. 표 가져오기는 표시 시트의 숨겨진 행·열도 포함합니다. 문서 텍스트 추출은 숨김 시트도 포함할 수 있습니다. 보내기 전에 반드시 확인하세요.
- Claude Code는 사용자가 [공식 도구](https://code.claude.com/docs/en/setup)에서 안내문을 실행하고 응답 JSON을 붙여 넣습니다. 앱에서 Claude 인증을 대행하거나 별도 API 키로 자동 전환하지 않습니다.
- 글꼴 22개 조합의 누락 여부를 확인하고 동의한 경우에만 별도 설치합니다. 카탈로그 10+56개에 6개 구조 계열과 8개 기본 배치를 적용합니다. 원본 66개 양식 복제와 기존 문서의 원형 유지 갱신은 지원하지 않습니다.

## 결과와 검증 범위

- 워터폴, 금액·이익률 혼합, 버블, 사분면, 산점, 파레토, 100% 누적, 슬로프, 토네이도는 내장 Excel이 있는 차트입니다. 불릿과 덤벨은 편집 가능한 도형, 히트맵은 표입니다. 워터폴은 ChartEx를 지원하는 최신 PowerPoint를 권장합니다.
- 미리보기와 저장은 배치·줄바꿈 로직을 공유합니다. 축과 범례, 가까운 점, 대체 글꼴과 행간은 Office에서 다시 확인하세요. 미리보기는 저장 시점의 색을 보여 줍니다. 외부 변경은 다시 읽지 않습니다. 사용자 지정 테마에서 강조색이 비슷하면 다른 세트를 선택하세요.
- PowerPoint에서 숫자를 수정해도 해설·수치 보조표·워터폴 검산행·파레토 누적 비중·기준선 등은 자동 갱신되지 않습니다. 원자료를 수정한 뒤 다시 생성하세요.
- 격리 설치·실행·제거를 시험했습니다. Windows PowerPoint 16에서 같은 파일에 Aspect와 Red Violet을 차례로 적용하고 저장·재열기했습니다. 5개 예제 31장의 세 가지 색상 렌더 93개와 내장 통합문서 19개를 검사했습니다. 다른 Office 환경, 임의 테마 대비, 실제 시작 메뉴·레지스트리 등록과 구독 신규 호출은 검증하지 않았습니다.
- 전략 차트 9종은 각각 별도 사본에서 Office 데이터 편집과 저장·재열기, 내장 워크북 대사를 확인했습니다. 워터폴 캐시는 ChartEx XML을 검사했습니다. 1.2에서 COM 연결이 끊겼던 동일 문서 내 9종 연속 편집은 해결 여부를 검증하지 않았습니다.
