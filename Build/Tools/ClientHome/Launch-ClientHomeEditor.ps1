$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$projectFile = Join-Path $projectRoot 'Multimodal.uproject'
$engineRoot = 'D:\Epic Games\UE_5.8'
$editor = Join-Path $engineRoot 'Engine/Binaries/Win64/UnrealEditor.exe'
$versionFile = Join-Path $engineRoot 'Engine/Build/Build.version'
if (!(Test-Path -LiteralPath $editor) -or !(Test-Path -LiteralPath $versionFile)) {
    throw 'UE 5.8 installation must finish before launching.'
}
$version = Get-Content -LiteralPath $versionFile -Raw | ConvertFrom-Json
if ($version.MajorVersion -ne 5 -or $version.MinorVersion -ne 8) {
    throw 'Refusing to launch a different Unreal Engine version.'
}
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) {
    throw 'An Unreal Editor is already running. Inspect that session before starting another.'
}
$mapFile = Join-Path $projectRoot 'Content/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Harmony.umap'
if (!(Test-Path -LiteralPath $mapFile)) {
    throw 'Client home map is missing. Restore the saved project assets before launching.'
}
$map = '/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Harmony'
# Command-line overrides leave all shared project settings unchanged.
$editorArgs = @(('"' + $projectFile + '"'), $map, '-ModelContextProtocolStartServer', '-EnablePlugins=PythonScriptPlugin', '-NoSplash')
$editorProcess = Start-Process -FilePath $editor -ArgumentList $editorArgs -WorkingDirectory $projectRoot -PassThru
Write-Output ('Started UE 5.8 editor, PID ' + $editorProcess.Id + ', map ' + $map)
