param(
    [string]$LibsPath,
    [string]$Configuration = 'Release',
    [switch]$Package
)
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'JotunnsBellows.csproj'
$buildArgs = @('build', $project, '--configuration', $Configuration)
if ($LibsPath) { $buildArgs += "-p:LibsPath=$LibsPath" }
& dotnet @buildArgs
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed; see the errors above.' }
$dll = Join-Path $PSScriptRoot "bin\$Configuration\netstandard2.1\JotunnsBellows.dll"
Write-Host "DLL: $dll"
if ($Package) {
    $version = (Get-Content (Join-Path $PSScriptRoot 'package\manifest.json') -Raw | ConvertFrom-Json).version_number
    $dist = Join-Path $PSScriptRoot 'dist'
    $stage = Join-Path $dist ('package-' + [guid]::NewGuid().ToString('N'))
    $plugin = Join-Path $stage 'plugins\JotunnsBellows'
    New-Item -ItemType Directory -Path $plugin -Force | Out-Null
    Copy-Item -LiteralPath $dll -Destination $plugin
    foreach ($name in @('manifest.json','README.md','CHANGELOG.md','icon.png')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "package\$name") -Destination $stage
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'LICENSE') -Destination $stage
    $archive = Join-Path $dist "JotunnsBellows-$version.zip"
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $archive -Force
    Remove-Item -LiteralPath $stage -Recurse -Force
    Write-Host "Package: $archive"
}