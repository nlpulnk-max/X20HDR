# X20HDR (Go2HDR 2.1.2 X20 fork)

## GitHub release package

The GitHub release installer is compiled from this C# source with .NET SDK 10.0.404 and includes .NET 10.0.15. Build on Windows with Inno Setup 7.1.1 and build-installer.ps1. It requires Windows 11 24H2+ x64 and administrator rights. If required, install the [official Microsoft x64 VC++ runtime](https://aka.ms/vs/17/release/VC_redist.x64.exe). The setup is unsigned. Screenshots illustrate upstream Go2HDR. See [third-party terms](THIRD-PARTY-NOTICES.md). The Microsoft terms shown during setup apply to its SDK components.

## Calibration
61 profile values (40–100), exact user measured anchors 75/59 and 89/100, other values derived/estimated. Values below 40 use upstream zero behavior. Above 89 the slider is capped at 100; PQ tracking is not guaranteed. The Windows API controls SDR white level in HDR mode; verify the effect on actual HDR games and PQ using a meter.

## Historical binary-patched installer
Supply the original Go2HDR-Setup-2.1.2.exe whose SHA-256 is pinned in tools/binary-patch/run.py. Run `python tools/binary-patch/run.py ORIGINAL.exe X20HDR-Offline-Setup.exe` using Python 3.10+. This extracts the existing Inno Setup package, validates original file hashes, modifies IL and identity strings, repacks and validates the installer structure. No SDK required. The historical binary is unsigned and has been structurally checked, but installation and runtime have not been tested on Windows.

Original MIT copyright is retained in LICENSE and embedded LICENSE.md. The binary patch helper includes the license for its adapted Inno executable decoding algorithm.


## X20 luminance calibration
The 11 supplied Windows screen brightness measurements are retained exactly in `profiles/X20-luminance.csv`; intermediate values use piecewise linear interpolation. Dashboard, table, and read-only graphs use screen brightness, independent of HDR content brightness. The integer UI rounds to the nearest nit. Graph is linear 0–650 nits. DisplayConfig encoding and PQ correction remain unchanged. At 75% screen brightness the luminance estimate is 329 nits, at 89% it is 482.3 nits, and at 100% it is 634 nits. The HDR curve table remains editable; the luminance graph represents screen brightness rather than the editable HDR compensation profile.

## X20HDR v1.0 UI revision
Settings no longer displays update controls. About displays v1.0. In the historical binary the already-disabled update service remains; upstream assembly and installer version metadata remain 2.1.2 for compatibility. The original Go2HDR 2.1.2 installer is still required to reproduce the offline patch.
