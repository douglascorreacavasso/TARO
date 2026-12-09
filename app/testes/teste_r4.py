import os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.evolucao import contexto
from taro.motor import Taro
from taro.biblioteca import Biblioteca
from taro import cartas as C
with tempfile.TemporaryDirectory() as d:
    t=Taro(d,None,None)
    t.salvar_meu_sentido('m01',False,'original')
    t.salvar_meu_sentido('m01',False,'outro','p2')
    assert t.meus_sentidos()['m01']['normal']=='original'
    assert t.meus_sentidos('p2')['m01']['normal']=='outro'
    assert t.meus_sentidos('visitante')=={}
    assert next(c for c in t.todas('p2') if c['id']=='m01')['meu_sentido']=='outro'
    b=Biblioteca(d);b.abrir=lambda *a,**k:{'cartas':[{'id':'m01'}]}
    reg={'x':0,'y':0,'w':.5,'h':.5,'nome':'Lua'}
    b.salvar_regioes('teste','m01',[reg],'doug')
    b.salvar_regioes('teste','m01',[dict(reg,nome='Sol')],'p2')
    assert b.regioes('teste','m01')['regioes'][0]['nome']=='Lua'
    assert b.regioes('teste','m01','p2')['regioes'][0]['nome']=='Sol'
    b.salvar_regioes('teste','m01',[],'p2')
    assert len(b.regioes('teste','m01')['regioes'])==1
    assert not b.regioes('teste','m01','p2')['regioes']
    c=t._carta_vista('m01',True)
    assert contexto([c],'geral','Meu emprego')['area']=='trabalho'
    assert contexto([c],'amor','Meu emprego')['area']=='amor'
    assert contexto([c],'geral','Amor e emprego')['ambiguo']
    assert contexto([c],'geral','')['cartas'][0]['sentido_base']==c['sentido']
print('PASS R4: isolamento de sentidos e regiões, preservação de registros, contexto e orientação')
