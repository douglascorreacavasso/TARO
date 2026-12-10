import tempfile,os,sys,base64,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
import main
from taro import baralhos as B
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp
 p=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 def api(ac,perfil='doug',**kw):return p.api('/api/taro',dict(acao=ac,perfil=perfil,sessao='nav',**kw))
 b=io.BytesIO();Image.new('RGB',(60,90),'purple').save(b,'PNG');data=base64.b64encode(b.getvalue()).decode()
 # known legacy records, without scanning the entire external library
 raiz=Path(B.PASTA)/'Legado';raiz.mkdir();(raiz/'carta.png').write_bytes(b.getvalue())
 (Path(B.PASTA)/'Nao registrado').mkdir()
 api('ligar_carta',baralho='Legado',arquivo='carta.png',carta='m18')
 l=api('bib_lista')['baralhos'];assert [x['nome'] for x in l]==['Legado'] and l[0]['legado']
 api('bib_legado_importar',baralho='Legado');assert (raiz/'carta.png').exists();assert api('bib_abrir',baralho='Legado')['cartas'][18]['foto']=='carta.png'
 # Sequential crop without mandatory id, then archive source.
 for i in range(2):
  q=api('bib_separar',baralho='Legado',arquivo='carta.png',recortes=[{'carta':'','base64':data}],arquivar=i==1)
  assert len(q['arquivos'])==1
 a=api('bib_abrir',baralho='Legado');assert len(a['arquivos'])==2 and 'carta.png' in a['arquivadas'];assert (raiz/'carta.png').exists()
 api('bib_catalogo',baralho='Legado',titulo='Meu baralho',total=78,classe='baralho');assert api('bib_abrir',baralho='Legado')['titulo']=='Meu baralho'
 for deck in ['Manual','Destino']:
  f=api('bib_importar',baralho=deck,arquivo='p.png',base64=data)['arquivo']
  if deck=='Manual': man=f
 api('bib_catalogo',baralho='Manual',classe='manual',manual_de='Destino',total=1)
 assert api('bib_abrir',baralho='Manual')['classe']=='manual'
 pdf=api('bib_manual_compilar',baralho='Manual',destino='Destino',arquivos=[man]);assert (Path(p.saida)/pdf['arquivo']).read_bytes().startswith(b'%PDF')
 api('bib_modelo',baralho='Destino',modelo='tarot78');res=api('bib_texto_manual',baralho='Destino',texto='The Moon\nMeaning of dreams and symbols.\nThe Sun\nMeaning of light and joy.');assert any(x['carta']=='m18' for x in res['sugestoes'])
 api('agenda_nota_salvar',dados={'dia':'2026-12-15','hora':'15:30','texto':'Leitura'});notas=api('agenda_notas')['notas'];assert notas[0]['hora']=='15:30'
 pid=api('salvar_pessoa',dados={'nome':'Outro'})['pessoa'];assert not api('agenda_notas',perfil=pid)['notas']
 api('agenda_nota_apagar',dados={'id':notas[0]['id']});assert not api('agenda_notas')['notas']
 assert api('mesa_fala',dados={'texto':'a lua e o sol'})['itens'][0]['id']=='m18'
 print('PASS legado registrado, cópia explícita, recorte sequencial sem nome, originais preservados, catálogo, manual PDF, nomes ingleses, agenda isolada, fala em texto')
