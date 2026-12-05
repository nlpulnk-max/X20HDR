[CmdletBinding()]
param(
    [ValidateSet("Debug", "Release")]
    [string]$Configuration = "Release"
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$projectRoot = $PSScriptRoot
$projectFile = Join-Path $projectRoot "X20HDR.csproj"
$publishDir = Join-Path $projectRoot "obj\InstallerPublish"
$artifactsDir = Join-Path $projectRoot "obj\InstallerArtifacts"
$installerDir = Join-Path $projectRoot "Installer"
$installerScript = Join-Path $installerDir "X20HDR.iss"
$appVersion = "1.0"

$resolvedRoot = [System.IO.Path]::GetFullPath($projectRoot) + [System.IO.Path]::DirectorySeparatorChar
$resolvedPublish = [System.IO.Path]::GetFullPath($publishDir)
$resolvedArtifacts = [System.IO.Path]::GetFullPath($artifactsDir)
if (-not $resolvedPublish.StartsWith($resolvedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Refusing to clean a publish directory outside the project: $resolvedPublish"
}
if (-not $resolvedArtifacts.StartsWith($resolvedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Refusing to clean an artifacts directory outside the project: $resolvedArtifacts"
}

Write-Host "Publishing X20HDR ($Configuration)..."
if (Test-Path -LiteralPath $resolvedPublish) {
    Remove-Item -LiteralPath $resolvedPublish -Recurse -Force
}
if (Test-Path -LiteralPath $resolvedArtifacts) {
    Remove-Item -LiteralPath $resolvedArtifacts -Recurse -Force
}
dotnet publish $projectFile `
    --configuration $Configuration `
    --runtime win-x64 `
    --self-contained true `
    --artifacts-path $resolvedArtifacts `
    --output $publishDir
if ($LASTEXITCODE -ne 0) {
    throw "dotnet publish failed with exit code $LASTEXITCODE."
}

$iscc = Get-Command "ISCC.exe" -ErrorAction SilentlyContinue
if ($null -eq $iscc) {
    $knownPaths = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 7\ISCC.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 7\ISCC.exe"),
        (Join-Path $env:ProgramFiles "Inno Setup 7\ISCC.exe")
    )
    $isccPath = $knownPaths | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
} else {
    $isccPath = $iscc.Source
}

if ([string]::IsNullOrWhiteSpace($isccPath)) {
    throw "Inno Setup 7 was not found. Install it and run this script again."
}
Write-Host "Building the installer..."
$outputPath = Join-Path $installerDir "Output\X20HDR-Setup-$appVersion.exe"
Remove-Item -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue
& $isccPath "/DAppVersion=$appVersion" "/DSourceDir=$publishDir" $installerScript
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup failed with exit code $LASTEXITCODE."
}

if (-not (Test-Path -LiteralPath $outputPath)) {
    throw "The expected installer was not created: $outputPath"
}

Write-Host "Installer ready: $outputPath"
