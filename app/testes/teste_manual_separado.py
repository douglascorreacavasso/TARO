import os,sys,tempfile,base64,io,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
import main
from taro import baralhos as B
with tempfile.TemporaryDirectory() as t:
 os.environ['TARO_HOME']=t
 p=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 def api(ac,**kw):return p.api('/api/taro',dict(acao=ac,perfil='doug',sessao='test',**kw))
 buf=io.BytesIO();Image.new('RGB',(20,30),'purple').save(buf,'PNG');raw=base64.b64encode(buf.getvalue()).decode()
 def add():return api('bib_importar',baralho='Cabalistico',arquivo='p.png',base64=raw)['arquivo']
 pages=[add() for _ in range(3)]
 # simulate metadata from old build without page partition
 d=p.biblioteca._ler();d['baralhos']['Cabalistico']={'classe':'manual','modelo':'tarot78','manual':[{'origem':'baralho','arquivo':pages[0],'texto':'A Lua\nExemplo de texto.'}]};p.biblioteca._gravar(d)
 def read():return api('bib_abrir',baralho='Cabalistico')
 b=read();assert not b['arquivos'] and set(b['manual_paginas'])==set(pages) and len(b['cartas'])==78 and not any(c['foto'] for c in b['cartas'])
 assert api('bib_manual_texto_integral',baralho='Cabalistico')['texto'].endswith('Exemplo de texto.')
 carta=add();b=read();assert [x['arquivo'] for x in b['arquivos']]==[carta]
 try:api('bib_ligar',baralho='Cabalistico',arquivo=pages[0],carta='m18');raise AssertionError('página virou carta')
 except ValueError:pass
 api('bib_ligar',baralho='Cabalistico',arquivo=carta,carta='m18');assert next(c for c in read()['cartas'] if c['id']=='m18')['foto']==carta
 r=api('bib_manual_compilar',baralho='Cabalistico',arquivos=pages,destino='Cabalistico');assert r['paginas']==3
 b=read();assert b['manual_volumes'][0]['arquivo']==r['arquivo'];assert any(a['arquivo']==r['arquivo'] for a in b['manual_anexos'])
 dl=api('bib_manual_baixar',baralho='Cabalistico',arquivo=r['arquivo']);assert base64.b64decode(dl['base64']).startswith(b'%PDF')
 for bad in ['../biblioteca.json','/etc/passwd','..\\biblioteca.json']:
  try:api('bib_manual_baixar',baralho='Cabalistico',arquivo=bad);raise AssertionError('download indevido')
  except ValueError:pass
 api('bib_arquivar',baralho='Cabalistico',arquivo=carta);assert not read()['arquivos'];assert Path(B.IMPORTADOS,'Cabalistico',carta).exists()
 api('bib_restaurar',baralho='Cabalistico',arquivo=carta);assert len(read()['arquivos'])==1
 api('bib_pagina_classificar',baralho='Cabalistico',arquivo=pages[0],manual=False);assert len(read()['arquivos'])==2
 api('bib_pagina_classificar',baralho='Cabalistico',arquivo=pages[0],manual=True);assert len(read()['arquivos'])==1
 api('bib_ordem',baralho='Cabalistico');assert all(c['foto'] not in pages for c in read()['cartas'])
 print('PASS migração manual legado, separação, nova carta, ligação, PDF, texto, download seguro, arquivar/restaurar, reclassificar e ligar em ordem')
