"""Agrupa fotos de manual em PDF, mantendo os originais e a transcrição."""
from pathlib import Path
import hashlib
from . import baralhos as B

def compilar(BI,origem,destino,arquivos,saida):
    from PIL import Image, ImageOps
    if not isinstance(arquivos,list) or not 1<=len(arquivos)<=200: raise ValueError('Selecione de 1 a 200 páginas')
    B.abrir(destino,{})
    import math
    # Limite proporcional ao número de páginas: 115 fotos não ultrapassam o orçamento. OCR usa o original.
    escala=min(1,math.sqrt(95_000_000/(len(arquivos)*1200*1600)))
    limite=(max(1,int(1200*escala)),max(1,int(1600*escala)))
    paginas=[]; pixels=0
    for arq in arquivos:
        cam,_=B.caminho_imagem(origem,arq)
        with Image.open(cam) as im:
            im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail(limite); pixels+=im.width*im.height
            if pixels>100_000_000:raise ValueError('Manual muito grande; divida em volumes de até 100 milhões de pixels.')
            paginas.append(im.copy())
    out=Path(saida);out.mkdir(parents=True,exist_ok=True)
    nome='manual_'+hashlib.sha256((origem+'|'+destino+'|'+str(arquivos)).encode()).hexdigest()[:16]+'.pdf'
    arquivo=out/nome
    paginas[0].save(arquivo,save_all=True,append_images=paginas[1:],resolution=150)
    import shutil
    shutil.copy2(arquivo,Path(BI._pasta_fotos(destino))/nome)
    if destino!=origem:shutil.copy2(arquivo,Path(BI._pasta_fotos(origem))/nome)
    BI.guardar_volume(origem,nome,len(paginas),origem)
    if destino!=origem:BI.guardar_volume(destino,nome,len(paginas),origem)
    return {'ok':True,'arquivo':nome,'paginas':len(paginas)}

def ler_pagina(BI,origem,destino,arquivo):
    import subprocess, os
    from .biblioteca import TESSERACT, IDIOMAS_OCR,TEMPO_OCR_S
    if not os.path.isfile(TESSERACT): raise RuntimeError('OCR local indisponível; o PDF foi preservado')
    cam,_=B.caminho_imagem(origem,arquivo)
    r=subprocess.run([TESSERACT,cam,'stdout','-l',IDIOMAS_OCR,'--psm','3'],capture_output=True,timeout=TEMPO_OCR_S,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if r.returncode: raise RuntimeError('OCR falhou nesta página')
    texto=r.stdout.decode('utf-8','replace').strip()
    if not texto: return {'ok':True,'texto':'','sugestoes':[]}
    r=BI.salvar_texto_manual(origem,origem+'/'+arquivo,texto,'manual_foto')
    if destino!=origem:return BI.salvar_texto_manual(destino,origem+'/'+arquivo,texto,'manual_foto')
    return r
