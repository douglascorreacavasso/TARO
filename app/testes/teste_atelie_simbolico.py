import tempfile,os,sys,base64,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from taro.simbolos import catalogo
import main
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp
 p=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 def api(ac,perfil='doug',**kw):return p.api('/api/taro',dict(acao=ac,perfil=perfil,sessao='atelie',**kw))
 cat=api('bib_simbolos_catalogo')['categorias'];assert len(cat)==19 and sum(len(g['itens']) for g in cat)==467
 b=io.BytesIO();Image.new('RGB',(30,50),'purple').save(b,'PNG');data=base64.b64encode(b.getvalue()).decode()
 # Determine a card using original algorithm, without changing the draw.
 base=api('tirar',dados={'tiragem':'tres','semente':'4021','invertidas':False,'acervo':''});cid=base['cartas'][0]['id']
 for deck in ('Meu Tarot','Outro Tarot'):
  a=api('bib_importar',baralho=deck,arquivo='foto.png',base64=data)['arquivo'];api('bib_modelo',baralho=deck,modelo='tarot78');api('bib_ligar',baralho=deck,arquivo=a,carta=cid)
  api('bib_significado',baralho=deck,carta=cid,texto='Manual de '+deck,fonte='página 7')
  reg={'x':.1,'y':.2,'w':.2,'h':.3,'nome':'pedra','identidade':'Ametista','descricao':'Pedra roxa','etiquetas':['roxa','cristal'],'tradicao':'manual autoral','fonte':'p. 7'}
  regs=[reg,dict(reg,nome='sefira',identidade='Tiferet'),dict(reg,nome='caminho da sefira',identidade='',descricao='Não reconhecido'),dict(reg,nome='planta',identidade='Rosa'),dict(reg,nome='objeto',identidade='Chave')]
  saved=api('bib_regioes_salvar',baralho=deck,carta=cid,regioes=regs)['regioes'];assert len(saved)==5 and saved[2]['identidade']=='' and saved[2]['categoria']=='caminho_sefirotico';assert 'violeta' in saved[0]['associacoes']
 assert len(api('bib_simbolos_buscar',termo='ametista')['resultados'])==2
 assert len(api('bib_simbolos_buscar',termo='roxa')['resultados'])>=2
 pid=api('salvar_pessoa',dados={'nome':'Teste'})['pessoa'];assert isinstance(pid,str)
 assert not api('bib_simbolos_buscar',perfil=pid,termo='ametista')['resultados']
 api('bib_padrao_salvar',baralho='Meu Tarot');assert api('bib_lista')['padrao']=='Meu Tarot';assert api('bib_lista',perfil=pid)['padrao']==''
 m=api('mesa');assert m['imagens'][cid].startswith('/baralho/Meu Tarot/')
 l=api('ler_mesa',dados={'cartas':[{'id':cid,'ordem':1}]});assert len(l['cartas'][0]['regioes_simbolicas'])==5 and 'Ametista' in l['sintese']
 v=api('tirar',dados={'tiragem':'tres','semente':'4021','invertidas':False});assert [x['id'] for x in v['cartas']]==[x['id'] for x in base['cartas']];assert v['cartas'][0]['foto_acervo'].startswith('/baralho/Meu Tarot/');assert len(v['cartas'][0]['regioes_simbolicas'])==5;assert v['cartas'][0]['manual']=='Manual de Meu Tarot';assert v['cartas'][1]['foto_acervo']==''
 api('bib_padrao_salvar',baralho='Outro Tarot');assert api('ver',id=v['id'])['cartas'][0]['manual']=='Manual de Meu Tarot'
 api('bib_padrao_salvar',baralho='');assert api('bib_lista')['padrao']==''
 for bad in (dict(reg,w=2),dict(reg,nome='')):
  try:api('bib_regioes_salvar',baralho='Meu Tarot',carta=cid,regioes=[bad]);raise AssertionError('Inválido aceito')
  except ValueError:pass
 assert len(api('bib_regioes',baralho='Meu Tarot',carta=cid)['regioes'])==5
 p2=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 assert len(p2.biblioteca.regioes('Meu Tarot',cid)['regioes'])==5
 print('PASS: catálogo, 5 regiões por carta, identidade vazia, busca cruzada, isolamento, padrão por perfil, mesa, tiragem, snapshot, fallback, persistência e validação')
