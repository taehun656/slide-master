# Slide Master Studio 2.0.0 배포 고지

Studio 소스는 저장소 [MIT 라이선스](../LICENSE)를 따릅니다. Hugo He의 ppt-master와 이 저장소의 공개 제작 엔진, 차트·배치 좌표, 글꼴 및 갤러리 목록을 활용합니다. 원본 저작권 고지가 설치 파일에 포함됩니다. 스타일 이름은 공개 카탈로그의 식별자입니다. 회사 파일, 유료 글꼴 파일, Office 프로그램, 사용자 계정과 인증 자료, Codex나 Claude Code 실행 파일은 배포하지 않습니다. 샘플은 가상 자료입니다.

설치 후 프로그램 폴더의 `_internal/licenses`에서 소프트웨어별 저작권 및 라이선스 원문을 확인할 수 있습니다. [고정 의존성](src/requirements.txt)에는 빌드 도구도 포함됩니다.

- [CPython 3.11.9](https://www.python.org/downloads/release/python-3119/)과 Windows 런타임 구성 요소, Tcl/Tk, libffi, OpenSSL 3.0.13은 Python 배포판에 포함된 파일을 사용합니다. [Python 라이선스](https://docs.python.org/3.11/license.html)와 [OpenSSL Apache 2.0 고지](https://github.com/openssl/openssl/blob/openssl-3.0.13/LICENSE.txt)를 참조하세요.
- PyInstaller는 [실행 파일 배포 예외](https://pyinstaller.org/en/stable/license.html)를 적용합니다. NSIS는 zlib 압축을 사용합니다. 별도 도구의 라이선스는 Studio의 MIT 고지로 대체되지 않습니다.
- python-pptx, openpyxl, XlsxWriter, lxml, Pillow, defusedxml 및 그 구성 요소에는 각각의 MIT, BSD, HPND 등 고지가 적용됩니다. python-pptx 기본 문서의 마지막 저장자 표기를 Studio로 바꿨습니다.
- certifi의 공개 CA 인증서 묶음은 Mozilla Public License 2.0 대상입니다. [해당 버전 소스](https://pypi.org/project/certifi/2026.11.20/#files)와 [라이선스](https://www.mozilla.org/MPL/2.0/)를 제공합니다. 사용자 인증서나 개인 키와 무관합니다.
- 사용자가 별도 설치하는 글꼴과 공식 AI 도구에는 각 제공자의 약관이 적용됩니다. 산출물을 외부에 배포할 때 사용한 글꼴과 입력 자료의 권한을 확인하세요.

2.0의 새 구성 요소
- Microsoft.Web.WebView2 SDK 1.0.2903.40의 WinForms·Core 및 로더에는 Microsoft의 BSD 고지가 적용됩니다. 설치본의 _internal/licenses/WebView2.txt에서 확인할 수 있습니다. Edge WebView2 Runtime은 시스템 사전 설치본을 사용합니다.
- pypdfium2 5.7.0, PDFium 및 포함 구성 요소의 라이선스와 고지는 _internal/licenses/pdfium 아래에 포함합니다. PDF 페이지 읽기와 스캔 렌더링에 사용합니다.
- Windows OCR, .NET Framework, PowerShell과 선택 사항인 PowerPoint는 사용자 시스템의 구성 요소를 호출합니다. Office와 Windows OCR 언어 팩은 설치 패키지에 포함하지 않습니다.
