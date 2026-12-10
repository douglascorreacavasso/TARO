"""Relações composicionais explicáveis. Pesos de convenção, não probabilidades."""
from itertools import combinations
from .cartas import NAIPES

def relacoes(cartas):
    out=[]
    for i,j in combinations(range(len(cartas)),2):
        a,b=cartas[i],cartas[j]; motivos=[];criterios=[]
        def add(tipo,descricao,peso):motivos.append(descricao);criterios.append({'tipo':tipo,'peso':peso})
        na,nb=a.get('naipe'),b.get('naipe')
        if na==nb and na in NAIPES:add('reforco','mesmo naipe: tema simbólico reforçado',2)
        if str(a.get('numero'))==str(b.get('numero')) and a.get('numero') not in (None,''):add('repeticao','numeração recorrente',1)
        if bool(a.get('invertida'))!=bool(b.get('invertida')):add('contraste','contraste de orientação',1)
        if na==nb=='maiores':add('arquetipo','dois arcanos maiores',1)
        if a.get('astro') and a.get('astro')==b.get('astro'):add('correspondencia','mesma correspondência astrológica tradicional',2)
        if na in NAIPES and nb in NAIPES and na!=nb:
            elementos={NAIPES[na][1],NAIPES[nb][1]}
            if elementos in ({'Fogo','Ar'},{'Água','Terra'}):add('complemento','elementos complementares nesta convenção',1)
            elif elementos in ({'Fogo','Água'},{'Ar','Terra'}):add('oposicao','contraste de elementos nesta convenção',1)
        if a.get('id') and a.get('id')==b.get('id'):add('repeticao','mesma carta em posições diferentes',2)
        if motivos:out.append({'de':i+1,'para':j+1,'cartas':[a['nome'],b['nome']],'motivos':motivos,'criterios':criterios,'peso_simbolico':sum(c['peso'] for c in criterios)})
    return out

def composicao(cartas,pares=None):
    from collections import Counter
    pares=relacoes(cartas) if pares is None else pares
    grau=Counter();criterios=Counter()
    for p in pares:
        for i in (p['de'],p['para']):grau[i]+=p['peso_simbolico']
        criterios.update(c['tipo'] for c in p['criterios'])
    return {'naipes':dict(Counter(c.get('naipe','outro') for c in cartas)),'criterios':dict(criterios),'centrais':[{'posicao':i,'nome':cartas[i-1]['nome'],'peso':w} for i,w in grau.most_common(5)],'aviso':'Centralidade é apenas uma medida de conexões simbólicas das regras escolhidas.'}
