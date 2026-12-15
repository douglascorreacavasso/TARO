$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Set-Location (Join-Path $PSScriptRoot '..')
$compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
if (!(Test-Path $compiler)) { choco install innosetup -y --no-progress; if ($LASTEXITCODE -ne 0) { throw 'Inno Setup unavailable' } }
$env:TARO_PACKAGE_VERSION='2.0.0'
python installers/build.py
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
$root=(Get-Location).Path
$out=Join-Path $root 'installers\out'
$old=Join-Path $out 'TARO-baseline-fixture.exe'
Move-Item (Join-Path $out 'TARO-windows-x64-setup.exe') $old
& $compiler '/DAppVersion=2.0.1' (Join-Path $root 'installers\windows.iss') | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Second build failed' }
$new=Join-Path $out 'TARO-windows-x64-setup.exe'
$target=Join-Path $env:RUNNER_TEMP 'TARO teste instalado'
$env:TARO_HOME=Join-Path $env:RUNNER_TEMP 'TARO dados isolados'
$env:TARO_PORTA='47875'
New-Item -ItemType Directory -Force $env:TARO_HOME | Out-Null
$fixture=Join-Path $env:TARO_HOME 'ptsa-fixture.txt'
Set-Content $fixture 'PTSA fixture'
$evidence=Join-Path $root 'evidencias-installer'
New-Item -ItemType Directory -Force $evidence | Out-Null
function Install([string]$exe,[string]$log,[string[]]$extra=@()) {
  $p=Start-Process $exe -ArgumentList (@('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',('/LOG="'+(Join-Path $evidence $log)+'"'))+$extra) -Wait -PassThru
  if ($p.ExitCode -ne 0) { throw "Installer failed: $log ($($p.ExitCode))" }
}
function Check-Version([string]$version) {
  $reg=Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\TARO.Douglas.Cavasso_is1'
  if ($reg.DisplayVersion -ne $version) { throw 'Version mismatch' }
  if (!(Test-Path (Join-Path $target 'TARO.exe'))) { throw 'Missing application' }
  if ((Get-Content -Raw $fixture).Trim() -ne 'PTSA fixture') { throw 'Data lost' }
}
function Smoke {
  $p=Start-Process (Join-Path $target 'TARO.exe') -ArgumentList '--sem-janela' -PassThru
  try {
    $ok=$false
    for($i=0;$i -lt 80;$i++) {
      try {
        $r=Invoke-RestMethod 'http://127.0.0.1:47875/__taro_health' -TimeoutSec 2
        if ($r.programa -eq 'tarot') { $ok=$true; break }
      } catch { }
      if ($p.HasExited) { throw "App exited $($p.ExitCode)" }
      Start-Sleep -Milliseconds 500
    }
    if (!$ok) { throw 'Installed app health timeout' }
    $html=Invoke-WebRequest 'http://127.0.0.1:47875/' -TimeoutSec 5
    if ($html.StatusCode -ne 200 -or $html.Content.Length -lt 500) { throw 'Installed interface missing' }
  } finally {
    if (!$p.HasExited) { taskkill /PID $p.Id /T /F | Out-Host }
  }
}
Install $old '01-install.log' @(('/DIR="'+$target+'"'))
Check-Version '2.0.0'
Smoke
Install $new '02-update.log'
Check-Version '2.0.1'
Smoke
Remove-Item (Join-Path $target 'TARO.exe')
Install $new '03-repair.log'
Check-Version '2.0.1'
Smoke
Install (Join-Path $target 'unins000.exe') '04-uninstall.log'
if (Test-Path (Join-Path $target 'TARO.exe')) { throw 'Uninstall failed' }
if ((Get-Content -Raw $fixture).Trim() -ne 'PTSA fixture') { throw 'Uninstall removed data' }
$hash=Get-FileHash $new -Algorithm SHA256
$hash | Format-List | Out-File (Join-Path $evidence 'SHA256.txt')
'PASS: install; update; repair; HTTP health and HTML from installed EXE; uninstall; isolated fixture retained. GUI and real mobile not tested.' | Set-Content (Join-Path $evidence 'resultado.txt')
