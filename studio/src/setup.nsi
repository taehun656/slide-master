Unicode true
Name "Slide Master Studio 1.2"
OutFile "..\Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Slide Master Studio 1.2"
RequestExecutionLevel user
SetCompressor zlib
VIProductVersion 1.2.0.0
VIAddVersionKey ProductName "Slide Master Studio 1.2"
VIAddVersionKey FileDescription "Slide Master Studio 1.2 Setup"
VIAddVersionKey FileVersion "1.2.0"
VIAddVersionKey LegalCopyright "Slide Master Studio 1.2 contributors"
Page components
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
LoadLanguageFile "${NSISDIR}\Contrib\Language files\Korean.nlf"
Section "Slide Master Studio 1.2 1.2.0 (필수)"
SectionIn RO
SetOutPath "$INSTDIR"
File /r "..\dist\SlideMasterStudio\*"
WriteUninstaller "$INSTDIR\Uninstall.exe"
IfSilent qa normal
qa:
IfFileExists "$INSTDIR\..\isolated-test.flag" isolated normal
isolated:
CreateShortcut "$INSTDIR\Studio.lnk" "$INSTDIR\SlideMasterStudio.exe"
Goto done
normal:
CreateShortcut "$SMPROGRAMS\Slide Master Studio 1.2.lnk" "$INSTDIR\SlideMasterStudio.exe"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SlideMasterStudio120" "DisplayName" "Slide Master Studio 1.2"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SlideMasterStudio120" "DisplayVersion" "1.2.0"
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SlideMasterStudio120" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
done:
SectionEnd
Section "바탕 화면 바로가기"
IfFileExists "$INSTDIR\Studio.lnk" +4
CreateShortcut "$DESKTOP\Slide Master Studio 1.2.lnk" "$INSTDIR\SlideMasterStudio.exe"
FileOpen $0 "$INSTDIR\desktop.flag" w
FileClose $0
SectionEnd
Section "Uninstall"
IfFileExists "$INSTDIR\Studio.lnk" isolated
Delete "$SMPROGRAMS\Slide Master Studio 1.2.lnk"
IfFileExists "$INSTDIR\desktop.flag" 0 +2
Delete "$DESKTOP\Slide Master Studio 1.2.lnk"
DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SlideMasterStudio120"
isolated:
Delete "$INSTDIR\Studio.lnk"
Delete "$INSTDIR\desktop.flag"
!include "remove.nsh"
Delete "$INSTDIR\Uninstall.exe"
RMDir "$INSTDIR"
SectionEnd
