from pathlib import Path
import shutil,zipfile,hashlib,json,os
root=Path(__file__).resolve().parent;dest=root/'web'
with zipfile.ZipFile(dest/'motor-python.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in [root/'main.py',root/'nucleo_portatil.py',*(root/'taro').glob('*.py')]:z.write(p,p.relative_to(root))
# Optional local pinned runtime (CI downloads verified upstream release with operator-supplied checksum).
runtime=os.environ.get('TARO_PYODIDE_DIR')
if runtime:
 r=Path(runtime);required=['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json']
 if any(not (r/p).is_file() for p in required):raise RuntimeError('Runtime Pyodide incompleto')
 shutil.copytree(r,dest/'runtime',dirs_exist_ok=True)
 p=dest/'motor_web.js';p.write_text(p.read_text().replace('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/','./runtime/'))
files=sorted(p for p in dest.rglob('*') if p.is_file() and p.name not in ('sw-manifest.js','.nojekyll'))
version=hashlib.sha256(b''.join(hashlib.sha256(p.read_bytes()).digest() for p in files)).hexdigest()[:16]
(dest/'sw-manifest.js').write_text('self.TARO_CACHE_VERSION='+json.dumps(version)+';\nself.TARO_ASSETS='+json.dumps([p.relative_to(dest).as_posix() for p in files])+';\n')
(dest/'.nojekyll').touch()
