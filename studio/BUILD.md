# Windows x64 소스 빌드

검증한 환경은 Windows x64, python.org의 CPython 3.11.9 x64(Tcl/Tk 포함), PyInstaller 6.22.3, NSIS 3.0.4.1, .NET Framework 4.8과 WebView2 Runtime입니다. 아래 작업은 개발자용입니다. 공개 릴리스의 소스 압축을 풀거나 해당 태그를 새 폴더에 체크아웃하세요. 루트의 숨김 폴더 `.claude`도 필요합니다. 기존 작업 폴더를 덮어쓰지 마세요.

## 준비

저장소 루트에서 PowerShell로 실행합니다. 7-Zip을 설치한 경우 아래 예제를 사용할 수 있습니다.

```powershell
Set-Location studio
Invoke-WebRequest -Uri 'https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.2903.40/microsoft.web.webview2.1.0.2903.40.nupkg' -OutFile w.zip
if ((Get-FileHash w.zip -Algorithm SHA256).Hash -ne 'EF128016DD1E51C59178C827ED5B8AA3322C57AFA8675D930F8109505542AD74') { throw 'WebView2 SDK SHA256 mismatch' }
py -3.11 -m venv env
.\env\Scripts\python.exe -m pip install -r src\requirements.txt
Invoke-WebRequest -Uri 'https://github.com/electron-userland/electron-builder-binaries/releases/download/nsis-3.0.4.1/nsis-3.0.4.1.7z' -OutFile nsis.7z
if ((Get-FileHash nsis.7z -Algorithm SHA256).Hash -ne '9877DF902530F96357D13A7A31AE2B9DF67F48B11FFC9A1700A7C961574EC5FA') { throw 'NSIS SHA256 mismatch' }
& "$env:ProgramFiles\7-Zip\7z.exe" x nsis.7z -onsis
if (!(Test-Path nsis\makensis.exe)) { throw 'NSIS missing' }
.\env\Scripts\python.exe src\build.py
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
Get-FileHash Setup.exe -Algorithm SHA256
```

빌드는 상위 저장소의 공개 템플릿·글꼴 목록과 엔진을 사용합니다. 2.0.0 소스는 studio-v2.0.0 태그를 사용하세요. 기반 커밋은 f6c49b87073e42b7057093e7e0d0f71dfbcadff5입니다. src/build.py가 styles.json과 geometry.json을 다시 만들고 의존성 고지를 수집한 후 dist/SlideMasterStudio와 Setup.exe를 생성합니다. 공개 폴더 구조에 맞게 빌드 입력 경로만 조정했습니다. 실행 소스는 검증본과 같습니다. 환경·시간·압축에 따라 바이너리 해시가 달라질 수 있습니다. NSIS는 Setup.exe 이름에 대해 Windows 호환성 관련 경고 9000을 냅니다. 신뢰할 수 있는 전용 폴더에서 실행하세요.

src/hostbuild.py는 w.zip에서 Microsoft WebView2 컨트롤과 로더 및 고지를 추출하고 .NET Framework의 64비트 csc.exe로 Host.cs를 컴파일합니다. WebView2 Runtime은 시스템에 별도로 설치되어야 합니다. PowerPoint 미리보기와 OCR은 로컬 PowerShell 스크립트를 사용합니다.

## 격리 설치 확인

가상 자료만 있는 별도 Windows 시험 계정에서 실행하세요. 사용자 시작 메뉴와 설치 목록 등록을 생략하고 시험 폴더에만 바로가기를 만듭니다. 새 창을 닫기 전에 우측에서 **로컬 작업**을 선택하고 [가상 자료](https://github.com/taehun656/slide-master/releases/download/studio-v2.0.0/Inputs.zip)를 풀어 세 파일을 함께 넣으세요. 3장 요약을 선택해 워터폴을 만들고 첫 장 제목을 수정한 뒤 새 이름으로 저장해 확인하세요.

```powershell
if (Test-Path qa) { throw 'Use a fresh build directory' }
New-Item -ItemType Directory qa | Out-Null
New-Item -ItemType File qa\isolated-test.flag | Out-Null
$dest = Join-Path $PWD 'qa\Studio'
$original = $env:LOCALAPPDATA
try {
    $env:LOCALAPPDATA = Join-Path $PWD 'qa'
    Start-Process .\Setup.exe -ArgumentList "/S /D=$dest" -Wait
    if (!(Test-Path "$dest\Studio.lnk")) { throw 'Isolation check failed' }
    Start-Process "$dest\SlideMasterStudio.exe" -Wait
    Start-Process "$dest\Uninstall.exe" -ArgumentList '/S' -Wait
} finally {
    $env:LOCALAPPDATA = $original
}
```

1.4에서 유지한 개발용 색상 시험 스크립트는 별도 12장 Strategy.pptx로 실행합니다. Windows PowerPoint와 pywin32가 필요한 선택 시험입니다. 새 results 폴더에 해당 사본을 두고 python src/office14.py results Strategy를 실행하면 Aspect와 Red Violet을 적용한 사본과 렌더가 생성됩니다. 기존 파일이 있는 폴더에서는 실행하지 마세요.
