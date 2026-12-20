# Run tech demo 01 with Blender's bundled Python (no system Python needed).
#   .\run_demo.ps1 -Quality preview -Stills "45,135,160,225,330"
#   .\run_demo.ps1 -Quality preview
param(
    [ValidateSet('preview', 'final')][string]$Quality = 'preview',
    [string]$Stills = '',
    [string]$BlenderDir = (Join-Path (Split-Path $PSScriptRoot -Parent) 'tools\blender-5.2')
)
$ErrorActionPreference = 'Stop'
$python = Get-ChildItem -Path $BlenderDir -Recurse -Filter python.exe |
    Where-Object { $_.FullName -match '\\python\\bin\\python.exe$' } | Select-Object -First 1
if (-not $python) { throw "Blender's bundled python.exe not found under $BlenderDir" }
# Blender keeps its Visual C++ runtime in blender.crt; put it on PATH for this run only.
$env:PATH = "$BlenderDir;$BlenderDir\blender.crt;$env:PATH"
$env:TOMSWHY_BLENDER = Join-Path $BlenderDir 'blender.exe'
$argsList = @("$PSScriptRoot\pipeline\make_demo.py", '--quality', $Quality)
if ($Stills) { $argsList += @('--stills', $Stills) }
& $python.FullName @argsList
exit $LASTEXITCODE
