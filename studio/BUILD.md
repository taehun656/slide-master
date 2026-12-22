# Windows x64 소스 빌드

검증한 환경은 Windows x64, python.org의 CPython 3.11.9 x64(Tcl/Tk 포함), PyInstaller 6.22.3, NSIS 3.0.4.1입니다. 아래 작업은 개발자용입니다. 공개 릴리스의 소스 압축을 풀거나 해당 태그를 새 폴더에 체크아웃하세요. 루트의 숨김 폴더 `.claude`도 필요합니다. 기존 작업 폴더를 덮어쓰지 마세요.

## 준비

저장소 루트에서 PowerShell로 실행합니다. 7-Zip을 설치한 경우 아래 예제를 사용할 수 있습니다.

```powershell
Set-Location studio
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

빌드는 상위 저장소의 공개 템플릿·글꼴 목록과 엔진을 사용합니다. 1.3.0 소스는 studio-v1.3.0 태그를 사용하세요. 기반 커밋은 3bc41546eccf02508bb83e0a6d0f3f87bca38b84입니다. src/build.py가 styles.json과 geometry.json을 다시 만들고 의존성 고지를 수집한 후 dist/SlideMasterStudio와 Setup.exe를 생성합니다. 공개 폴더 구조에 맞게 빌드 입력 경로만 조정했습니다. 실행 소스는 검증본과 같습니다. 환경·시간·압축에 따라 바이너리 해시가 달라질 수 있습니다. NSIS는 Setup.exe 이름에 대해 Windows 호환성 관련 경고 9000을 냅니다. 신뢰할 수 있는 전용 폴더에서 실행하세요.

## 계정 없는 격리 확인

새 빌드 폴더에서만 실행하세요. 아래 무인 시험은 실제 시작 메뉴와 사용자 제거 레지스트리 쓰기를 생략합니다. 일반 설치는 현재 사용자에게 등록합니다.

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
    Start-Process "$dest\SlideMasterStudio.exe" -ArgumentList '--strategy' -Wait
    Get-ChildItem qa\SlideMasterStudio\work\Strategy-*\Strategy.*
    Start-Process "$dest\Uninstall.exe" -ArgumentList '/S' -Wait
} finally {
    $env:LOCALAPPDATA = $original
}
```

예제 미리보기를 확인하고 창을 닫으면 다음 단계가 실행됩니다. 생성한 Strategy.xlsx와 Strategy.pptx를 열어 12장, 차트 9개, 도형 2장과 표 1장을 확인하세요. 예제 생성은 src/demo12.py와 src/cases12.py를 사용하며 src/check12.py에서 내장 데이터 대사를 수행합니다. 설치 폴더는 제거 후 잠시 뒤 사라져야 합니다.

전략 예제 대신 --sample 또는 --boundary 옵션을 사용하면 기본 예제 세 묶음 또는 긴 한국어 해설·결측·음수를 포함한 예제를 만들 수 있습니다. 각 실행 결과는 격리한 작업 폴더 아래 Sample- 또는 Boundary-로 시작하는 별도 폴더에 생성됩니다.
