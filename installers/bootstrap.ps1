$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$install = Join-Path $env:LOCALAPPDATA 'Programs\TARO'
$venv = Join-Path $env:LOCALAPPDATA 'TARO\venv'
$python = Join-Path $venv 'Scripts\python.exe'
$exe = Join-Path $install 'TARO.exe'
$stamp = Join-Path $install 'source-build.sha256'
$manifest = Join-Path $root 'VERSAO.sha256'
try {
  $version = (Get-Content -LiteralPath $manifest -Raw).Trim()
  $current = if (Test-Path $stamp) { (Get-Content $stamp -Raw).Trim() } else { '' }
  if (!(Test-Path $exe) -or $current -ne $version) {
    if (Get-Process -Name TARO -ErrorAction SilentlyContinue) { throw 'Feche o TARÔ aberto antes de atualizar.' }
    Write-Host 'Preparando instalação/atualização do TARÔ...'
    if (!(Test-Path $python)) {
      $py = Get-Command py -ErrorAction SilentlyContinue
      if ($py) { & py -3.12 -m venv $venv }
      if (!(Test-Path $python)) {
        $candidate = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
        if (!(Test-Path $candidate)) {
          if (!(Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Use o instalador nativo publicado ou instale Python 3.12.' }
          winget install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
          if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar Python.' }
        }
        & $candidate -m venv $venv
      }
      if (!(Test-Path $python)) { throw 'Não foi possível criar o ambiente Python.' }
    }
    & $python -m pip install -r (Join-Path $root 'app\requirements-opcionais.txt') -r (Join-Path $root 'app\requirements-desktop.txt') 'pyinstaller>=6,<7'
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao preparar dependências.' }
    # WebView2 é o renderizador incorporado. Não abre uma aba comum como substituto.
    $wv = Get-ChildItem -Path "${env:ProgramFiles(x86)}\Microsoft\EdgeWebView\Application", "$env:LOCALAPPDATA\Microsoft\EdgeWebView\Application", "$env:ProgramFiles\Microsoft\EdgeWebView\Application" -Filter msedgewebview2.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$wv) {
      if (!(Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Instale Microsoft Edge WebView2 Runtime e execute novamente.' }
      winget install --id Microsoft.EdgeWebView2Runtime --exact --accept-package-agreements --accept-source-agreements
      if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar WebView2 Runtime.' }
    }
    & $python (Join-Path $root 'installers\build.py') --executavel
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar TARO.exe.' }
    $novo = Join-Path $root 'app\dist\TARO.exe'
    if (!(Test-Path $novo)) { throw 'TARO.exe não foi gerado.' }
    New-Item -ItemType Directory -Force -Path $install | Out-Null
    Copy-Item -LiteralPath $novo -Destination "$exe.new" -Force
    Move-Item -LiteralPath "$exe.new" -Destination $exe -Force
    Set-Content -LiteralPath $stamp -Value $version -Encoding ascii
  }
  # Ícone independente, com caminho versionado, para evitar reutilização do cache do EXE.
  $icon = Join-Path $install ("TARO-" + $version.Substring(0,16) + ".ico")
  Copy-Item -LiteralPath (Join-Path $root 'app\web\icone.ico') -Destination $icon -Force
  $shell = New-Object -ComObject WScript.Shell
  foreach ($folder in @([Environment]::GetFolderPath('DesktopDirectory'), [Environment]::GetFolderPath('Programs'))) {
    if (!$folder -or !(Test-Path $folder)) { continue }
    $link = $shell.CreateShortcut((Join-Path $folder 'TARÔ.lnk'))
    $link.TargetPath = $exe; $link.IconLocation = "$icon,0"; $link.WorkingDirectory = $install; $link.Save()
  }
  # Notifica o Explorer das mudanças dos atalhos; não apaga o cache global.
  if (-not ('TaroShellRefresh' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class TaroShellRefresh {
 [DllImport("shell32.dll")] public static extern void SHChangeNotify(int e, uint f, IntPtr a, IntPtr b);
}
'@
  }
  [TaroShellRefresh]::SHChangeNotify(0x08000000,0,[IntPtr]::Zero,[IntPtr]::Zero)
  if ($args.Count -gt 0) { Start-Process -FilePath $exe -ArgumentList $args } else { Start-Process -FilePath $exe }
} catch {
  Write-Host $_ -ForegroundColor Red
  exit 1
}
