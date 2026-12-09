param(
    [string]$LibsPath = 'C:\Users\tyler\OneDrive - WorcLab\Desktop\Valheim Modding\Libs',
    [string]$Configuration = 'Release',
    [switch]$Package
)
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'JotunnsBellows.csproj'
& dotnet build $project --configuration $Configuration "-p:LibsPath=$LibsPath"
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed; see the errors above.' }
$dll = Join-Path $PSScriptRoot "bin\$Configuration\netstandard2.1\JotunnsBellows.dll"
Write-Host "DLL: $dll"
if ($Package) {
    $dist = Join-Path $PSScriptRoot 'dist'
    $stage = Join-Path $dist ('package-' + [guid]::NewGuid().ToString('N'))
    $plugin = Join-Path $stage 'plugins\JotunnsBellows'
    New-Item -ItemType Directory -Path $plugin -Force | Out-Null
    Copy-Item -LiteralPath $dll -Destination $plugin
    foreach ($name in @('manifest.json','README.md','CHANGELOG.md','icon.png')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "Thunderstore\$name") -Destination $stage
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'LICENSE') -Destination $stage
    $archive = Join-Path $dist ('JotunnsBellows-0.1.0-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.zip')
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $archive
    Write-Host "Package: $archive"
}
