# X20HDR v1.0 distribution notices

X20HDR is an independent modification of [Go2HDR 2.1.2](https://github.com/Rayekkk/Go2HDR/releases/tag/2.1.2), copyright 2025 Go2HDR Contributors. The full MIT terms are in LICENSE. Changes include the X20 brightness profiles, UI labels, artwork and update behavior. ASUS, Microsoft and the upstream developers do not publish this fork. Device names identify compatible hardware.

The following versions are from the source-built v1.0 application dependency manifest. License texts and component notices obtained from the versioned NuGet packages are under third-party/. The three Microsoft 10.0.15 packages declare MIT in their manifests. Their MIT text comes from the corresponding [runtime source revision](https://github.com/dotnet/dotnet/blob/8e0f8ed2312954727f8919d7d1c2f78b483b4ee7/src/runtime/LICENSE.TXT).

- [Microsoft.NETCore.App.Runtime.win-x64 10.0.15](https://www.nuget.org/packages/Microsoft.NETCore.App.Runtime.win-x64/10.0.15)
- [Microsoft.WindowsDesktop.App.Runtime.win-x64 10.0.15](https://www.nuget.org/packages/Microsoft.WindowsDesktop.App.Runtime.win-x64/10.0.15)
- [Microsoft.Windows.SDK.NET.Ref 10.0.26100.57](https://www.nuget.org/packages/Microsoft.Windows.SDK.NET.Ref/10.0.26100.57)
- [CommunityToolkit.Mvvm 8.4.2](https://www.nuget.org/packages/CommunityToolkit.Mvvm/8.4.2)
- [Microsoft.Extensions.DependencyInjection 10.0.15](https://www.nuget.org/packages/Microsoft.Extensions.DependencyInjection/10.0.15)
- [Microsoft.Extensions.DependencyInjection.Abstractions 10.0.15](https://www.nuget.org/packages/Microsoft.Extensions.DependencyInjection.Abstractions/10.0.15)
- [System.Management 10.0.15](https://www.nuget.org/packages/System.Management/10.0.15)
- [WPF-UI 4.3.0](https://www.nuget.org/packages/WPF-UI/4.3.0)
- [WPF-UI.Abstractions 4.3.0](https://www.nuget.org/packages/WPF-UI.Abstractions/4.3.0)
- [WPF-UI.DependencyInjection 4.3.0](https://www.nuget.org/packages/WPF-UI.DependencyInjection/4.3.0)
- [WPF-UI.Tray 4.3.0](https://www.nuget.org/packages/WPF-UI.Tray/4.3.0)

The Windows SDK .NET projection is governed by the [Microsoft Windows SDK terms](https://aka.ms/WinSDKLicenseURL). WPF UI includes additional notices covering its icons and fonts. Those terms apply separately to the relevant components. Font files may not be extracted and relicensed under this project's MIT notice.

The release installer was compiled with Inno Setup 7.1.1 by Jordan Russell and Martijn Laan. The compiler license is included under third-party/. The source-only Python decoder adapts innoextract code by Daniel Scharrer, with its zlib notice in tools/binary-patch/LICENSE-innoextract.txt. The Screenshots folder contains inherited Go2HDR UI examples.
