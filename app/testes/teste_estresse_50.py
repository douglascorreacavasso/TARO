"""50 perfis determinísticos. Executa testes de propriedades em lote, inclusive 200.000 casos por perfil (10 milhões no total) quando solicitado. Não são agentes de IA nem sessões visuais completas."""
import sys,random,time,json,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.biblioteca import separar_paginas
from taro.evolucao import wilson,holm,integrar_marcacoes
from taro.simbolos import associar
from taro import cartas as C
parser=argparse.ArgumentParser();parser.add_argument('--ciclos',type=int,default=20000);parser.add_argument('--relatorio');args=parser.parse_args()
assert 0<args.ciclos<=200000
names=['partição de páginas','importação após manual','arquivar e restaurar','reclassificação','ordem e isolamento','Wilson','Holm','marcas da mesa','catálogo simbólico','identidades dos arcanos']
ids=tuple(C.POR_ID);assert len(ids)==78
report=[];start=time.monotonic()
for agente in range(50):
 rng=random.Random(20261208+agente);tipo=agente%len(names)
 for i in range(args.ciclos):
  if tipo<5:
   arqs=[f'p{j}.png' for j in range(rng.randrange(0,24))];manual=[a for a in arqs if rng.randrange(3)==0];arquivadas=[a for a in arqs if rng.randrange(5)==0];info={'manual_paginas':manual,'arquivadas':arquivadas};a,b=separar_paginas(arqs,info)
   assert not set(a)&set(b) and set(a+b)==set(arqs)-set(arquivadas)
   assert all(x in manual for x in b) and all(x not in manual for x in a)
   if tipo==1:
    novo='nova.png';a2,b2=separar_paginas(arqs+[novo],info);assert a2==a+[novo] and b2==b
   if tipo==2 and a:
    alvo=rng.choice(a);x,y=separar_paginas(arqs,dict(info,arquivadas=arquivadas+[alvo]));assert alvo not in x+y and y==b;assert separar_paginas(arqs,info)==(a,b)
   if tipo==3 and a:
    alvo=rng.choice(a);x,y=separar_paginas(arqs,dict(info,manual_paginas=manual+[alvo]));assert alvo in y and alvo not in x
   if tipo==4:
    assert a==[x for x in arqs if x in set(a)] and b==[x for x in arqs if x in set(b)]
  elif tipo==5:
   n=rng.randrange(1,100000);k=rng.randrange(n+1);l,h=wilson(k,n);assert 0<=l<=h<=1 and l-1e-12<=k/n<=h+1e-12
  elif tipo==6:
   p=[rng.random() for _ in range(rng.randrange(1,13))];v=holm(p);assert len(v)==len(p) and all(x<=y<=1 for x,y in zip(p,v));order=sorted(range(len(p)),key=p.__getitem__);assert all(v[a]<=v[b] for a,b in zip(order,order[1:]))
  elif tipo==7:
   pulso=rng.choice(['claro','escuro','dourado','']);r=integrar_marcacoes([{'nome':'Carta','pulso':pulso,'ordem':1,'tags':['pedra']}],[{'id':'dourado','teste':True}]);assert r['a_favor']==int(pulso=='claro') and r['contra']==int(pulso=='escuro') and 'pedra' in r['texto']
  elif tipo==8:
   k=rng.choice(['pedra','planta','sefira','cristal','caminho','desconhecido']);r=associar(k,rng.choice(['','Ametista','Keter']));assert r['categoria']!='livre' and r['origem']
  else:
   cid=rng.choice(ids);assert C.POR_ID[cid]['id']==cid and C.POR_ID[cid]['nome']
 report.append({'perfil':agente+1,'cenario':names[tipo],'casos':args.ciclos,'falhas':0})
r={'perfis':50,'casos':50*args.ciclos,'falhas':0,'segundos':round(time.monotonic()-start,3),'escopo':'Propriedades de funções Python. Não são agentes autônomos, testes de navegador ou ciclos de autocorreção.','detalhes':report}
if args.relatorio:Path(args.relatorio).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in r.items() if k!='detalhes'},ensure_ascii=False))
