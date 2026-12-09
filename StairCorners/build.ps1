param([string]$GamePath,[string]$LibsPath,[string]$ProfilePath)
$ErrorActionPreference='Stop'
$buildArgs=@('build',"$PSScriptRoot\StairCorners.csproj",'-c','Release')
foreach($entry in @{GamePath=$GamePath;LibsPath=$LibsPath;ProfilePath=$ProfilePath}.GetEnumerator()) {
 if($entry.Value){$buildArgs+=('-p:'+$entry.Key+'='+$entry.Value)}
}
& dotnet @buildArgs
if($LASTEXITCODE -ne 0){throw 'Build failed.'}
Write-Output "Built: $PSScriptRoot\bin\Release\net48\StairCorners.dll"
