import sys,os,tempfile,json,base64,urllib.request,urllib.error,subprocess,time,pathlib,threading
sys.path.insert(0,os.getcwd());import main
from taro import treino as tr
from taro.relacoes import relacoes
from taro import baralhos as B
from PIL import Image
from io import BytesIO
with tempfile.TemporaryDirectory() as t:
 os.environ['TARO_HOME']=t
 p=main.ProgramaTaro('tarot','Tarô',os.getcwd(),0); p2=main.ProgramaTaro('tarot','Tarô',os.getcwd(),0);assert p.pin!=p2.pin;print('PASS PIN muda a cada instância')
 def api(a,s='a',**kw):return p.api('/api/taro',dict(acao=a,perfil='doug',sessao=s,**kw))
 assert len(api('cartas')['cartas'])==78;print('PASS 78 cartas')
 assert api('inicio')['grafo_local'];assert api('celular_info')['ligado']==False;print('PASS início independente')
 r=api('tirar',dados={'tiragem':'tres','pergunta':'teste','semente':42});assert len(r['cartas'])==3;assert len(api('historico')['leituras'])==1;assert api('aprendizado')['grafos'][0]['episodios']>=1;print('PASS tiragem, histórico e grafo')
 assert api('mesa')['trava']['minha'];assert not api('mesa','b')['trava']['minha'];
 try:api('embaralhei','b');raise AssertionError('trava falhou')
 except ValueError:pass
 assert api('mesa','b',assumir=True)['trava']['minha'];print('PASS trava de concorrência e retomada explícita')
 assert len(tr.TIPOS['zener_multi_total']['opcoes'])==15625;assert tr.TIPOS['zener_multi_dupla']['acaso']==1/25
 for k in [k for k in tr.TIPOS if k.startswith('zener_multi_')]:
  b=tr.novo_bloco('doug',k,5,'normal');v=tr.vista_bloco(b);assert 'alvo' not in v['tentativas'][0];x=tr.selar_palpite(b,1,b['tentativas'][0]['alvo'],5,'',1,0,[]);assert x['acertou']
 print('PASS 8 modalidades Zener multissimbólicas, compromisso e revelação')
 img=BytesIO();Image.new('RGB',(120,240),'purple').save(img,'PNG');raw=base64.b64encode(img.getvalue()).decode();r=api('bib_importar',baralho='Tarot Teste',arquivo='imagem.png',base64=raw);assert r['ok'];api('bib_modelo',baralho='Tarot Teste',modelo='tarot78');api('bib_ligar',baralho='Tarot Teste',arquivo=r['arquivo'],carta='m00');b=api('bib_abrir',baralho='Tarot Teste');assert len(b['cartas'])==78 and sum(bool(c['foto']) for c in b['cartas'])==1;print('PASS importação e conferência 77 faltantes')
 reg={'x':.1,'y':.2,'w':.3,'h':.4,'nome':'Símbolo','nota':'Teste','fonte':'pessoal'};api('bib_regioes_salvar',baralho='Tarot Teste',carta='m00',regioes=[reg]);assert api('bib_regioes',baralho='Tarot Teste',carta='m00')['regioes'][0]['nome']=='Símbolo';
 try:api('bib_regioes_salvar',baralho='Tarot Teste',carta='m00',regioes=[dict(reg,w=2)]);raise AssertionError('região inválida aceita')
 except ValueError:pass
 print('PASS marcação de regiões persistente e validação')
 a=relacoes([{'nome':'A','naipe':'copas','numero':1,'invertida':False},{'nome':'B','naipe':'copas','numero':2,'invertida':True}]);assert len(a)==1 and len(a[0]['motivos'])==2;print('PASS relações simbólicas')
 print('PASS todos os cenários da revisão API')
