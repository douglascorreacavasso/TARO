"""Auditoria retrospectiva da confiança ordinal, sem previsão de alvos."""
from .treino import TIPOS, resultado_bloco

def extrair(bloco):
    if bloco.get('estado') != 'completo':
        raise ValueError('Bloco não encerrado ou incompleto')
    s=resultado_bloco(bloco)
    if s['feitas'] != s['tamanho'] or s['acaso'] != TIPOS[s['tipo']]['acaso']:
        raise ValueError('Contrato incompatível')
    linhas=tuple((x['confianca'],x['acertou']) for x in s['tentativas'])
    if any(type(f) is not int or not 1<=f<=5 or type(y) is not bool for f,y in linhas):
        raise ValueError('Confiança ordinal ou acerto inválido')
    return s['tipo'],s['acaso'],linhas,{k:s[k] for k in ('feitas','acertos','p_valor','faixa95')}

import math

def ajustar(blocos):
    modelo={}
    for serie,p0,linhas,_ in blocos:
        for f in {faixa for faixa,_ in linhas}:
            ys=[int(y) for faixa,y in linhas if faixa==f]
            k,n,b,p=modelo.get((serie,f),(0,0,0,p0))
            if p != p0:
                raise ValueError('contratos incompatíveis')
            modelo[serie,f]=(k+sum(ys),n+len(ys),b+1,p0)
    return modelo


def auditar(bloco, modelo):
    serie,p0,linhas,nativo=bloco
    saida=[]
    for f in sorted({faixa for faixa,_ in linhas}):
        ys=[int(y) for faixa,y in linhas if faixa==f]
        k,n,b,p=modelo.get((serie,f),(0,0,0,p0))
        q=(k+100*p0)/(n+100) if n>=60 and b>=6 and p==p0 else None
        saida.append(dict(faixa=f,n=len(ys),abstencao=q is None,referencia_estudo=q,
                          erro_acaso=math.fsum((y-p0)**2 for y in ys),
                          erro_estudo=math.fsum((y-q)**2 for y in ys) if q is not None else None))
    return dict(nativo=nativo,faixas=saida)
