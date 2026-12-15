"""Verificações de artefatos e configurações; não executa o instalador do Windows."""
from pathlib import Path
import json,zipfile,hashlib
from PIL import Image
root=Path(__file__).resolve().parents[2];w=root/'app/web'
assert Image.open(w/'icone.png').size==(512,512)
assert Image.open(w/'icone-192.png').size==(192,192)
assert {(16,16),(32,32),(48,48),(256,256)} <= Image.open(w/'icone.ico').ico.sizes()
m=json.loads((w/'manifest.json').read_text(encoding='utf-8-sig'));assert all((w/x['src']).exists() for x in m['icons'])
assert 'AppUserModelID: "TARO.Douglas.Cavasso"' in (root/'installers/windows.iss').read_text(encoding='utf-8-sig')
assert 'IconFilename:' in (root/'installers/windows.iss').read_text(encoding='utf-8-sig')
assert '$link.IconLocation = "$icon,0"' in (root/'installers/bootstrap.ps1').read_text(encoding='utf-8-sig')
assert 'WM_SETICON' in (root/'app/nucleo_portatil.py').read_text(encoding='utf-8-sig')
with zipfile.ZipFile(w/'motor-python.zip') as z:
 for n in z.namelist():assert z.read(n)==(root/'app'/n).read_bytes(),n
assert 'icone-192.png' in (w/'sw-manifest.js').read_text(encoding='utf-8-sig')
print('PASS formatos do ícone, atalhos configurados, manifesto e sincronização do motor web')
