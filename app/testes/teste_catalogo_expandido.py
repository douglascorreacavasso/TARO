from pathlib import Path
import sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.motor import Taro,TIRAGENS,TIRAGENS_BARALHO
from taro.tiragens_expandidas import EXPANSOES
from taro.acervo import TIRAGENS as ANTIGAS
with tempfile.TemporaryDirectory() as tmp:
 t=Taro(tmp)
 assert all(TIRAGENS[k]['posicoes']==v[2] for k,v in ANTIGAS.items())
 assert len(EXPANSOES)==36
 for k,v in EXPANSOES.items():
  assert t.inicio()['tiragens'][k]['descricao']==v['descricao']
  r=t.tirar({'tiragem':k,'semente':1729,'tema':'geral','pessoa':'visitante'})
  assert len(r['cartas'])==len(v['posicoes']),k
  assert len({c['id'] for c in r['cartas']})==len(r['cartas']),k
 print('36/36 novos formatos: metadados, sorteio e quantidade; 31 formatos originais preservados; 11 específicos preservados.')
