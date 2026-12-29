# Slide Master Studio 2.0.1

[Windows x64 설치 파일](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.1/Setup.exe) · [릴리스와 해시](https://github.com/taehun656/slide-master/releases/tag/studio-v2.0.1) · [한국어 사용안내](src/Guide.txt) · [소스 빌드](BUILD.md) · [배포 고지](NOTICE.md)

## 설치와 첫 작업

1. Windows 10/11 x64, .NET Framework 4.7.2 이상과 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)이 필요합니다. 로컬 작성에는 별도의 Python, Git, AI 계정이 필요 없습니다.
2. **Setup.exe는 미서명**입니다. 전용 폴더에 저장해 PowerShell에서 `Get-FileHash .\Setup.exe -Algorithm SHA256`으로 SHA256SUMS와 대조하고 조직의 정책에 따라 실행하세요. Windows에서 게시자 경고가 표시될 수 있습니다.
3. 현재 사용자 계정의 `%LOCALAPPDATA%\Programs\Slide Master Studio 2.0`에 설치됩니다. 1.4와 따로 설치되며 인증 정보는 이전하지 않습니다. 제거할 때는 설정의 설치된 앱에서 2.0을 선택하세요. 저장한 파일, 글꼴과 `%LOCALAPPDATA%\SlideMasterStudio2` 아래 작업·로그인 정보는 유지됩니다. 이 폴더를 공유하지 마세요.
4. [가상 자료 ZIP](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.0/Inputs.zip)을 풀어 생산성과.xlsx, 생산팀.docx, 운송.pdf를 한꺼번에 추가하세요. 파일별로 추출한 내용과 경고를 확인하고 “영업이익 워터폴과 운영 과제를 보여줘”를 입력해 3장 요약과 디자인을 고릅니다.
5. 좌측에서 장을 고르고 중앙의 **근거 확인**에서 숫자를 누르면 해당 셀이나 문단·페이지를 확인할 수 있습니다. 오른쪽에서 수정 범위를 선택해 요청하고, 변경안을 확인한 후 적용하세요. 실행 취소·다시 실행과 버전 이동은 현재 세션 안에서 사용할 수 있습니다. 닫기 전에 새 이름으로 저장하세요.

## 작성 방식과 자료 전송

- 기본 ChatGPT 구독은 [공식 Codex CLI](https://developers.openai.com/codex/cli/)를 별도로 설치하고 연결을 눌러 브라우저에서 직접 승인하세요. 2.0 전용 로그인입니다. 작성 및 수정 전에 전송 창에 요청, 파일명, 원문 위치와 추출 내용, 디자인 및 수정 대상이 표시됩니다. 동의하면 해당 내용이 OpenAI에 전달되고 구독 한도를 사용합니다. 민감한 정보는 먼저 제거하세요. 이미 전송한 자료는 취소해도 회수되지 않습니다.
- Claude Code는 [공식 클라이언트](https://code.claude.com/docs/en/setup)에 요청을 직접 전달하고 응답을 붙여 넣습니다. Studio가 Claude 인증을 대행하거나 API 키로 자동 전환하지 않습니다.
- 로컬 작업은 원문과 표를 규칙에 따라 배치합니다. ‘제목: 새 제목’, ‘가로막대’, ‘윤문’처럼 지원되는 요청을 사용하세요. 이전 입력 방식은 설정의 상세 편집기에서, 글꼴 설치는 설정의 글꼴 확인에서 쓸 수 있습니다. 추천 조합은 직접 고른 22종이며 이름과 쓰는 곳이 함께 나옵니다.
- PowerPoint **디자인 → 변형 → 색**으로 차트와 표·도형의 색을 함께 바꿀 수 있습니다. 66개 스타일은 공개 목록의 대표색과 6개 구조를 사용합니다. 사용자 지정 테마는 대비를 확인하세요.

## 결과와 검증 범위

[실제 구독 생성본](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.0/Before.pptx) · [첫 장 수정본](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.0/After.pptx) · [PowerPoint 전후 비교](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.0/Comparison.png)

- 위 세 가상 파일로 ChatGPT 구독 생성 1회와 첫 장 대화 수정 1회를 시험했습니다. 3장 중 워터폴 제목·해설을 다듬고 내장 Excel 5행, 나머지 두 장의 XML과 렌더 일치, 실행 취소·다시 실행을 확인했습니다. 전체 장 실구독 수정, 장기 연속 사용과 Claude 실제 호출은 미검증입니다.
- 로컬 시험에서는 두 사례와 전략 12종을 확인했습니다. 9종은 내장 Excel 차트, 불릿과 덤벨은 도형, 히트맵은 표입니다. ChartEx 워터폴에는 최신 Windows PowerPoint를 권장합니다. 데이터 편집 후 해설과 검산행은 자동 갱신되지 않습니다.
- 새 화면은 파일당 20MB, 최대 12개, 위치 포함 24,000자까지 읽습니다. XLSX는 표시된 행·열·시트의 저장값을 사용합니다. 기존 상세 편집기는 숨김 자료가 포함될 수 있습니다. 서술 간 모순이나 숫자의 의미까지 자동으로 검증하지 못합니다.
- PDF는 30쪽까지 텍스트를 읽으며 표의 셀 구조는 복구하지 않습니다. 이미지와 텍스트가 없는 PDF 페이지는 Windows OCR을 사용합니다. 언어 팩과 화질에 따라 오독할 수 있습니다. 로컬 PowerShell 스크립트 실행이 제한되면 OCR이 실패할 수 있습니다. 설치된 PowerPoint로 미리보기가 불가능하면 엔진 미리보기를 표시합니다.
