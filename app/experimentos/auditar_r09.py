"""Banco sintético offline, executado pelo fluxo nativo dos blocos."""
import json
import random
from taro import treino
from taro.auditoria_confianca_r09 import extrair, ajustar, auditar
TIPO,NOVO='naipe','dado'

def gerar(seed,tipo,novo):
    rng=random.Random(seed)
    b=treino.novo_bloco('fixture-sintetica',tipo,40,'normal')
    testar_aberto(b)
    for i in range(1,41):
        treino.selar_palpite(b,i,rng.choice(treino.TIPOS[tipo]['opcoes']),
                           rng.choice((1,2,3,4,5) if novo else (1,2,3,4)),'',0,0,[])
    native=treino.fechar_bloco(b,'normal')
    dados=extrair(b)
    assert all(dados[3][k]==native[k] for k in dados[3])
    return dados, None

def testar_aberto(bloco):
    try:
        extrair(bloco)
    except ValueError:
        return
    raise AssertionError('bloco aberto aceito')


def comparar(blocos,modelo):
    fs,raw=[],[]
    for dados,erros in blocos:
        result=auditar(dados,modelo)
        elegiveis={f['faixa'] for f in result['faixas'] if not f['abstencao']}
        fs.extend(result['faixas'])
        if erros is not None:
            raw.extend(x for (f,_),x in zip(dados[2],erros) if f in elegiveis)
    aceita=[f for f in fs if not f['abstencao']]
    n=sum(f['n'] for f in aceita)
    assert not raw or len(raw)==n
    return dict(blocos=len(blocos),aceitas=n,abstencoes=sum(f['n'] for f in fs if f['abstencao']),
                brier_candidato=sum(f['erro_estudo'] for f in aceita)/n if n else None,
                brier_nulo_nativo=sum(f['erro_acaso'] for f in aceita)/n if n else None,
                brier_declarado_nas_mesmas_linhas=sum(raw)/len(raw) if raw else None)


if __name__=='__main__':
    train=[gerar(s,TIPO,False)[0] for s in range(9300,9340)]
    valid=[gerar(s,TIPO,True) for s in range(9400,9460)]
    unknown=[gerar(s,NOVO,True) for s in range(9500,9515)]
    modelo=ajustar(train)
    r,u=comparar(valid,modelo),comparar(unknown,modelo)
    assert 0<r['aceitas']<2400 and u['aceitas']==0 and u['abstencoes']==600
    print(json.dumps(dict(blocos_treino=40,reserva=r,modalidade_nova=u),indent=2))
