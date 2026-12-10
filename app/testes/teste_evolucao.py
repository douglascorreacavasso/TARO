import sys,os,tempfile,math,json,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import main
from taro.evolucao import wilson,holm,escolas,comparar,diagnostico,exportar_grafo
from taro import treino as TR
assert wilson(0,0) is None
for n in [1,5,30,100,1000]:
 for k in range(n+1):
  l,h=wilson(k,n);assert 0<=l<=k/n+1e-12 and k/n-1e-12<=h<=1
assert holm([.01,.04,.03])==[.03,.06,.06]
assert abs(TR.p_valor_binomial(5,10,.5)-.623046875)<1e-10
assert 0<=TR.p_valor_binomial(5200,10000,.5)<=1
print('PASS estatística: 1136 intervalos, Holm, binomial grande')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp
 p=main.ProgramaTaro('tarot','T',str(Path(main.__file__).parent),0)
 def api(ac,**kw):return p.api('/api/taro',{'acao':ac,'perfil':'doug','sessao':'test',**kw})
 a=api('tirar',dados={'tiragem':'tres','semente':'42','tema':'amor','pergunta':'Teste'});b=api('tirar',dados={'tiragem':'tres','semente':'42','tema':'amor','pergunta':'Teste 2'})
 assert len(a['contexto_relacional']['cartas'])==3;assert len(api('comparar_historico',ids=[a['id'],b['id']])['recorrentes'])==3
 assert len(api('comparar_escolas',carta='m08')['escolas'])==3
 assert api('diagnostico')['cartas']==78
 g=api('grafo_intercambio');assert g['nos'];assert all(re.fullmatch(r'tarot:[a-z0-9_.-]{1,120}',n['id']) for n in g['nos'])
 Path(p.dados,'quebrado.json').write_text('{');assert 'quebrado.json' in api('diagnostico')['json_invalidos']
 print('PASS API contexto, comparação, escolas, diagnóstico, exportação intermediária GEP')
