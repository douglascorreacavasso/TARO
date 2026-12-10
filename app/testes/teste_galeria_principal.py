"""Regressão API: cada formato, inclusive ids com dígitos e tiragens próprias, persiste sem sorteio."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.motor import Taro,TIRAGENS,TIRAGENS_BARALHO
with tempfile.TemporaryDirectory() as tmp:
 t=Taro(tmp)
 custom=t.tp_salvar('doug',{'nome':'Teste próprio','posicoes':['Primeira','Segunda']})['chave']
 modelos=set(TIRAGENS)|set(TIRAGENS_BARALHO)|{custom};modelos.discard('do_dia')
 for k in modelos:
  m=t.mesa('doug');m['tiragem']=k;m['pergunta']='Questão de teste'
  t.salvar_mesa('doug',m);r=t.mesa('doug')
  assert r['tiragem']==k,(k,r['tiragem']);assert not r['cartas'];assert r['pergunta']==m['pergunta'];assert not t.historico()
 print(f'PASS {len(modelos)} formatos persistidos sem sortear, incluindo personalizado')
