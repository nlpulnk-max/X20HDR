# X20HDR — Go2HDR 2.1.2 X20 비공식 포크

## GitHub 배포본

GitHub 배포용 EXE는 이 ZIP의 C# 소스로 새로 빌드했습니다. Windows 11 24H2 이상 x64용이며 설치 시 관리자 권한을 요청합니다. .NET 10.0.15가 포함되어 있습니다. VC++ 런타임이 필요한 PC에서는 [Microsoft 공식 x64 설치 파일](https://aka.ms/vs/17/release/VC_redist.x64.exe)을 사용하세요. 설치 파일은 미서명입니다. 자동 업데이트 확인은 비활성화되어 있습니다. Screenshots는 Go2HDR 원본 화면입니다.

Windows에서 .NET SDK 10.0.404 및 Inno Setup 7.1.1을 준비하고 PowerShell에서 build-installer.ps1을 실행하면 됩니다. 설치 화면의 Microsoft 약관은 Windows SDK 구성요소에 적용됩니다. [제3자 라이선스 고지](THIRD-PARTY-NOTICES.md)

75/59 및 89/100은 사용자 실측점, 나머지는 이전 계산·보간값입니다. 90 이상은 콘텐츠 밝기 100 제한으로 PQ 추종을 보장하지 않습니다. Windows API의 SDR white level이 실제 HDR 콘텐츠에 미치는 효과는 실측으로 확인해야 합니다.

## X20 luminance calibration
The 11 supplied Windows screen brightness measurements are retained exactly in `profiles/X20-luminance.csv`; intermediate values use piecewise linear interpolation. Dashboard, table, and read-only graphs use screen brightness, independent of HDR content brightness. The integer UI rounds to the nearest nit. Graph is linear 0–650 nits. DisplayConfig encoding and PQ correction remain unchanged. At 75% screen brightness the luminance estimate is 329 nits, at 89% it is 482.3 nits, and at 100% it is 634 nits. The HDR curve table remains editable; the luminance graph represents screen brightness rather than the editable HDR compensation profile.
