# Slide Master Studio 1.2.0

[Windows x64 설치 파일](https://github.com/taehun656/slide-master/releases/download/studio-v1.2.0/Setup.exe) · [릴리스와 SHA256SUMS](https://github.com/taehun656/slide-master/releases/tag/studio-v1.2.0) · [한국어 사용안내](src/Guide.txt) · [빌드](BUILD.md) · [배포 고지](NOTICE.md)

## 처음 실행하기

1. **Setup.exe는 미서명**입니다. Windows에서 게시자 확인 경고가 나타날 수 있습니다. 신뢰할 수 있는 위치에 단독 저장하고 PowerShell에서 `Get-FileHash .\Setup.exe -Algorithm SHA256` 결과를 릴리스의 SHA256SUMS와 비교하세요. 조직의 실행 정책을 따르세요.
2. 설치하면 현재 사용자 계정의 `%LOCALAPPDATA%\Programs\Slide Master Studio 1.2`에 프로그램이 생깁니다. 시작 메뉴에서 실행하세요. 바탕 화면 바로가기는 선택 사항입니다. 로컬 작업에는 Python, Git, 터미널, AI 계정이 필요 없습니다.
3. **전략 차트 · 열 연결**에서 예제 12장을 불러오거나 [가상 Excel](https://github.com/taehun656/slide-master/releases/download/studio-v1.2.0/Strategy.xlsx)을 **Excel 표 → 차트**로 엽니다. 첫 행은 머리글, 첫 열은 범주, 다음 열은 매출(억원)처럼 단위를 붙입니다. 시트당 A1에서 시작하는 표 하나를 사용합니다.
4. 미리보기에서 페이지별 배치와 차트를 선택하고 PPTX로 저장하세요. [결과 PPTX](https://github.com/taehun656/slide-master/releases/download/studio-v1.2.0/Strategy.pptx)와 [PowerPoint 렌더 모음](https://github.com/taehun656/slide-master/releases/download/studio-v1.2.0/Strategy.png)은 모두 가상 사례입니다.
5. Windows 설정의 설치된 앱에서 제거합니다. 이전 버전과 공유하는 `%LOCALAPPDATA%\SlideMasterStudio`의 작업·계정 정보, 별도로 설치한 글꼴, 저장한 결과는 남습니다. 이 폴더를 타인과 공유하지 마세요.

## 입력과 구독

- 기본 연결은 기존 ChatGPT 구독입니다. [공식 Codex CLI](https://developers.openai.com/codex/cli/)가 별도로 필요합니다. 앱에서 도구를 확인한 뒤 공식 브라우저 로그인과 연결 검사를 진행하세요. 지원되는 계정·모델과 남은 한도는 제공자 정책에 따릅니다. Codex는 앱 전용 작업 폴더에 인증을 저장합니다.
- 구독 초안 생성에 동의하면 주제와 왼쪽 자료가 OpenAI로 전송됩니다. 표 가져오기는 표시 시트의 숨겨진 행·열도 포함합니다. 문서 텍스트 추출은 숨김 시트도 포함할 수 있습니다. 보내기 전에 반드시 확인하세요.
- Claude Code는 사용자가 [공식 도구](https://code.claude.com/docs/en/setup)에서 안내문을 실행하고 응답 JSON을 붙여 넣습니다. 앱에서 Claude 인증을 대행하거나 별도 API 키로 자동 전환하지 않습니다.
- 글꼴 22개 조합의 누락 여부를 확인하고 동의한 경우에만 별도 설치합니다. 카탈로그 10+56개에 6개 구조 계열과 8개 기본 배치를 적용합니다. 원본 66개 양식 복제와 기존 문서의 원형 유지 갱신은 지원하지 않습니다.

## 결과와 검증 범위

- 워터폴, 금액·이익률 혼합, 버블, 사분면, 산점, 파레토, 100% 누적, 슬로프, 토네이도는 내장 Excel이 있는 차트입니다. 불릿과 덤벨은 편집 가능한 도형, 히트맵은 표입니다. 워터폴은 ChartEx를 지원하는 최신 PowerPoint를 권장합니다.
- 미리보기는 배치 도식입니다. 표·수치와 해설을 확인하세요. PowerPoint에서 수치를 바꿔도 해설, 워터폴 검산행, 누적 비중과 기준선은 자동 재계산되지 않습니다. 원자료를 수정한 뒤 다시 생성하세요.
- 격리 설치·실행·Excel 가져오기·저장·제거와 PowerPoint 16에서 전략 12장 및 기본 15장을 확인했습니다. 실제 사용자 시작 메뉴·레지스트리 등록은 격리 시험에서 생략했습니다. 공개 소스 재빌드의 전략 샘플 12장 렌더 모음도 배포본과 일치했습니다. 1.2 시험은 이전 가상 구독 응답을 재사용했고 구독을 새로 호출하지 않았습니다.
- 개발본에서 9개 내장 Excel을 Office로 편집·저장하고 다시 열었습니다. **최종 설치본의 연속 편집 시험은 두 번째 차트에서 PowerPoint COM 연결이 끊겨 완료하지 못했습니다.** 별도 사본에서 9개 내장 워크북과 캐시를 프로그램으로 변경한 후 PowerPoint 저장·재열기와 값 대사를 확인했습니다. 워터폴은 ChartEx XML과 내장 값으로 검증했습니다.
