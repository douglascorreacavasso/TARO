"""Diagnóstico local sem downloads ou alterações no ambiente."""
from taro.oficina_motores import dependencias
import json,subprocess,shutil,os
from pathlib import Path
r=dependencias();r['ocr_idiomas']=[];t=os.environ.get('TARO_TESSERACT') or shutil.which('tesseract')
if t:
    try:
        p=subprocess.run([t,'--list-langs'],capture_output=True,text=True,timeout=15,check=True)
        r['ocr_idiomas']=p.stdout.splitlines()[1:];r['ocr_pt_en']=all(x in r['ocr_idiomas'] for x in ('por','eng'))
    except (OSError,subprocess.SubprocessError) as e:r['ocr_erro']=str(e)
r['modelos_voz_configurados']={k:bool(os.environ.get('TARO_MODELO_VOZ_'+k) and Path(os.environ['TARO_MODELO_VOZ_'+k]).is_dir()) for k in ('BASE','MEDIUM')}
print(json.dumps(r,ensure_ascii=False,indent=2))
