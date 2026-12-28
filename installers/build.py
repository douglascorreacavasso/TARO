"""Empacotamento nativo. Executar no SO de destino; não é compilação cruzada."""
import os,sys,platform,subprocess,shutil,tarfile,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'app';HERE=ROOT/'installers';OUT=HERE/'out';OUT.mkdir(exist_ok=True)
arch='arm64' if platform.machine().lower() in ('arm64','aarch64') else 'x64'
# Reaproveita o desenho do ícone original: mesma paleta e geometria.
icon=P/'web/icone.ico'
subprocess.run([sys.executable,'-m','PyInstaller' ,'--noconfirm','--clean','--onefile','--name','TARO',*(['--windowed','--icon',str(icon),'--collect-submodules','webview'] if sys.platform=='win32' else []),'--add-data','web:web','--add-data','taro/cain_r24:taro/cain_r24','--add-data','taro/cain_estudo_graph.cjs:taro','--collect-submodules','qrcode','--collect-submodules','taro','main.py'],cwd=P,check=True)
if '--executavel' in sys.argv:
 print('Executável criado em',P/'dist');sys.exit(0)
if sys.platform=='win32':
 if arch!='x64':raise SystemExit('Windows ARM64 ainda não suportado pelo pipeline')
 iscc=shutil.which('ISCC.exe') or str(Path(os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)'))/'Inno Setup 6'/'ISCC.exe')
 versao=os.environ.get('TARO_PACKAGE_VERSION',os.environ.get('GITHUB_REF_NAME','2.0.0-dev')).removeprefix('v')
 import re
 if not re.fullmatch(r'[0-9A-Za-z.-]{1,40}',versao):versao='2.0.0-dev'
 subprocess.run([iscc,'/DAppVersion='+versao,str(HERE/'windows.iss')],check=True)
elif sys.platform=='darwin':
 stage=HERE/'stage-mac';shutil.rmtree(stage,ignore_errors=True);app=stage/'Applications'/'TARO.app'/'Contents';(app/'MacOS').mkdir(parents=True);(app/'Resources').mkdir()
 shutil.copy2(P/'dist/TARO',app/'MacOS/TARO');from PIL import Image
 Image.open(P/'web/icone.png').save(app/'Resources/icone.icns')
 import plistlib
 (app/'Info.plist').write_bytes(plistlib.dumps({'CFBundleIconFile':'icone.icns','CFBundleName':'TARÔ','CFBundleDisplayName':'TARÔ','CFBundleIdentifier':'br.douglas.taro','CFBundleExecutable':'TARO','CFBundlePackageType':'APPL','CFBundleVersion':'2.0.0','CFBundleShortVersionString':'2.0.0'}))
 subprocess.run(['pkgbuild','--root',str(stage),'--identifier','br.douglas.taro','--version','2.0.0','--install-location','/',str(OUT/f'TARO-macos-{arch}.pkg')],check=True)
else:
 payload=HERE/'payload.tar.gz'
 with tarfile.open(payload,'w:gz') as z:z.add(P/'dist/TARO',arcname='TARO');z.add(P/'web/icone.svg',arcname='icone.svg')
 dest=OUT/f'TARO-linux-{arch}-setup.sh';dest.write_bytes((HERE/'linux_instalar.sh').read_bytes()+payload.read_bytes());dest.chmod(0o755);payload.unlink()
print('Instalador criado em',OUT)
