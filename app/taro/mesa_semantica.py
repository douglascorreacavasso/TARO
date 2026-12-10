"""Convenções pessoais da mesa física; não altera sorteios históricos."""
from . import cartas as C

def estado(c):
    ang=(float(c.get('giro',0))+ (180 if c.get('invertida') else 0))%360
    pos='lateral' if 45<=ang<135 or 225<=ang<315 else ('invertida' if 135<=ang<225 else 'normal')
    pulso=c.get('pulso')
    inv = pulso=='escuro' or (pulso!='claro' and pos=='invertida')
    voto = {'escuro':'nao','claro':'sim'}.get(pulso)
    if voto is None: voto='talvez' if pos=='lateral' else C.resposta_sim_nao(C.POR_ID[c['id']],inv)
    return {'orientacao_fisica':pos,'giro_fisico':float(c.get('giro',0))%360,'invertida_visual':bool(c.get('invertida')),'invertida':inv,'sim_nao':voto,'escopo':'geral' if C.POR_ID[c['id']]['naipe']=='maiores' else 'especifico'}

def resposta(cartas):
    votos=[c['sim_nao'] for c in cartas]
    s,n=votos.count('sim'),votos.count('nao')
    final='sim' if s>n else 'nao' if n>s else 'talvez'
    return {'votos':votos,'resposta':final,'conta':f'{s} sim, {n} não, {votos.count("talvez")} talvez → maioria dos votos definidos (empate = talvez)'}
