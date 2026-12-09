"""Bateria rápida de 10 milhões de validações determinísticas.
50 perfis × 200.000 ciclos. Não substitui testes visuais ou navegação real.
"""
import sys, time, json, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.biblioteca import separar_paginas
from taro.evolucao import wilson, holm, integrar_marcacoes
from taro.simbolos import associar
from taro import cartas as C

parser=argparse.ArgumentParser()
parser.add_argument('--ciclos',type=int,default=200000)
parser.add_argument('--relatorio')
args=parser.parse_args()
assert 0 < args.ciclos <= 500000

manual_cases=[
    (['a.png','b.png','c.png'],{'manual_paginas':['a.png'],'arquivadas':[]}),
    (['a.png','b.png','c.png','d.png'],{'manual_paginas':['b.png','d.png'],'arquivadas':[]}),
    (['a.png','b.png','c.png'],{'manual_paginas':['c.png'],'arquivadas':['b.png']}),
    (['p1.png','p2.png'],{'manual_paginas':[],'arquivadas':[]}),
]
holm_cases=[
    [0.01,0.02,0.03,0.9],
    [0.2,0.21,0.4,0.7,0.8],
    [0.001,0.1,0.2],
]
mark_cases=[
    ([{'nome':'Carta','pulso':'claro','ordem':1,'tags':['pedra']}],[{'id':'dourado','teste':True}]),
    ([{'nome':'Carta','pulso':'escuro','ordem':1,'tags':['sefira']}],[{'id':'dourado','teste':True}]),
    ([{'nome':'Carta','pulso':'','ordem':1,'tags':['cristal']}],[{'id':'dourado','teste':True}]),
]
symbol_cases=[('pedra','Ametista'),('sefira','Keter'),('planta',''),('cristal','Quartzo')]
ids=tuple(C.POR_ID)
assert len(ids)==78
names=['partição','importação','arquivamento','reclassificação','ordem','wilson','holm','marcas','símbolos','arcanos']
report=[]
start=time.monotonic()
for agente in range(50):
    tipo=agente % len(names)
    if tipo < 5:
        cases=manual_cases
        for i in range(args.ciclos):
            arqs,info=cases[i & 3]
            a,b=separar_paginas(arqs,info)
            assert not set(a)&set(b)
            assert set(a+b)==set(arqs)-set(info.get('arquivadas',[]))
            if tipo==1:
                a2,b2=separar_paginas(arqs+['nova.png'],info)
                assert a2[-1]=='nova.png' and b2==b
            elif tipo==2 and a:
                alvo=a[0]
                x,y=separar_paginas(arqs,{'manual_paginas':info.get('manual_paginas',[]),'arquivadas':info.get('arquivadas',[])+[alvo]})
                assert alvo not in x+y
            elif tipo==3 and a:
                alvo=a[0]
                x,y=separar_paginas(arqs,{'manual_paginas':info.get('manual_paginas',[])+[alvo],'arquivadas':info.get('arquivadas',[])})
                assert alvo in y and alvo not in x
            elif tipo==4:
                assert a==[x for x in arqs if x in set(a)] and b==[x for x in arqs if x in set(b)]
    elif tipo==5:
        for i in range(args.ciclos):
            n=(i%999)+1; k=i%(n+1)
            l,h=wilson(k,n)
            assert 0<=l<=h<=1 and l-1e-12<=k/n<=h+1e-12
    elif tipo==6:
        for i in range(args.ciclos):
            p=holm_cases[i%len(holm_cases)]
            v=holm(p)
            assert len(v)==len(p) and all(x<=y<=1 for x,y in zip(p,v))
    elif tipo==7:
        for i in range(args.ciclos):
            marc,extra=mark_cases[i%len(mark_cases)]
            r=integrar_marcacoes(marc,extra)
            pulso=marc[0]['pulso']
            assert r['a_favor']==int(pulso=='claro') and r['contra']==int(pulso=='escuro')
            assert marc[0]['tags'][0] in r['texto']
    elif tipo==8:
        for i in range(args.ciclos):
            k,v=symbol_cases[i%len(symbol_cases)]
            r=associar(k,v)
            assert r['categoria']!='livre' and r['origem']
    else:
        for i in range(args.ciclos):
            cid=ids[i%len(ids)]
            assert C.POR_ID[cid]['id']==cid and C.POR_ID[cid]['nome']
    report.append({'perfil':agente+1,'cenario':names[tipo],'casos':args.ciclos,'falhas':0})

r={'perfis':50,'casos':50*args.ciclos,'falhas':0,'segundos':round(time.monotonic()-start,3),
   'escopo':'Validações determinísticas rápidas de funções internas. Não são agentes autônomos nem testes visuais.',
   'detalhes':report}
if args.relatorio:
    Path(args.relatorio).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in r.items() if k!='detalhes'},ensure_ascii=False))
