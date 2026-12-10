"""Regressão real de persistência, ordenação e capa com dados sintéticos."""
import os,sys,tempfile,base64,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
import main
with tempfile.TemporaryDirectory() as t:
 os.environ['TARO_HOME']=t
 p=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 def api(ac,**kw):return p.api('/api/taro',dict(acao=ac,perfil='doug',sessao='test',**kw))
 n='Manual de teste';pages=[]
 for color in ('red','blue','green'):
  buf=io.BytesIO();Image.new('RGB',(120,200),color).save(buf,'PNG');pages.append(api('bib_importar',baralho=n,arquivo='p.png',base64=base64.b64encode(buf.getvalue()).decode())['arquivo'])
 api('bib_catalogo',baralho=n,classe='manual',total=78)
 b=api('bib_abrir',baralho=n);assert set(b['manual_paginas'])==set(pages) and not b['arquivos']
 assert api('bib_manual_ordem',baralho=n,arquivos=pages[::-1])['ok']
 assert api('bib_abrir',baralho=n)['manual_paginas']==pages[::-1]
 for invalid in ([pages[0]]*3,pages[:2],pages+['../x'],None,{'x':1}):
  try:api('bib_manual_ordem',baralho=n,arquivos=invalid);raise AssertionError('ordem inválida aceita')
  except ValueError:pass
 api('bib_capa',baralho=n,arquivo=pages[1]);assert api('bib_abrir',baralho=n)['capa']==pages[1]
 assert next(x for x in api('bib_lista')['baralhos'] if x['nome']==n)['capa']==pages[1]
 api('bib_pagina_classificar',baralho=n,arquivo=pages[0],manual=False)
 assert api('bib_abrir',baralho=n)['manual_paginas']==pages[::-1][:-1]
 print('PASS ordem persistente, rejeição de 5 entradas inválidas, capa, reclassificação e isolamento da galeria')
