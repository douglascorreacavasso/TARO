import os,sys,tempfile,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import main
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp;p=main.ProgramaTaro('tarot','T',str(Path(main.__file__).parent),0)
 def api(ac,pf='doug',**kw):return p.api('/api/taro',dict(acao=ac,perfil=pf,**kw))
 def rejeita(f):
  try:f()
  except (ValueError,PermissionError):return
  raise AssertionError('deveria rejeitar')
 d={'nome':'Baralho','cartas':[{'id':'a','nome':'<script>','significado':'Teste','simbolo':'<','cor':'#123456'}]}
 o=api('oficina_salvar',tipo='baralho',objeto=d);assert o['rev']==1
 assert '&lt;script&gt;' in api('oficina_svg',carta=d['cartas'][0])['svg']
 rejeita(lambda:api('oficina_salvar',tipo='baralho',objeto=d,id=o['id'],rev=0))
 d['nome']='Novo';o2=api('oficina_salvar',tipo='baralho',objeto=d,id=o['id'],rev=1);assert o2['rev']==2
 o3=api('oficina_restaurar',id=o['id'],rev=2,anterior=1);assert o3['dados']['nome']=='Baralho'
 assert not api('oficina_lista',pf='outro')['objetos']
 rejeita(lambda:api('oficina_salvar',pf='visitante',tipo='baralho',objeto=d))
 pacote=api('oficina_exportar');assert api('oficina_importar',pf='outro',pacote=pacote)['importados']==[o['id']]
 assert not api('oficina_importar',pf='outro',pacote=pacote)['importados']
 api('oficina_salvar',tipo='baralho',objeto=d,id=o['id'],rev=3)
 assert api('oficina_importar',pf='outro',pacote=api('oficina_exportar'))['conflitos']==[o['id']]
 errado=copy.deepcopy(pacote);errado['objetos'][0]['dados']['nome']='falso';rejeita(lambda:api('oficina_importar',pacote=errado))
 t={'nome':'T','posicoes':[{'nome':'A','x':0,'y':0},{'nome':'B','x':1,'y':1}],'ligacoes':[[0,1]]};assert api('oficina_salvar',tipo='tiragem',objeto=t)['dados']['ligacoes']==[[0,1]]
 t['posicoes'][0]['x']=float('nan');rejeita(lambda:api('oficina_salvar',tipo='tiragem',objeto=t))
 api('oficina_salvar',tipo='simbolo',objeto={'nome':'Água','nota':'Pessoal','carta':'m18','baralho':'Meu'})
 assert len(api('oficina_simbolos',nome='agua')['regioes'])==1
 assert api('oficina_professor')['prioridades'];assert 'modulos' in api('oficina_dependencias')
 print('PASS oficina: versão, conflito, restauração, isolamento, SVG, pacote, geometria, símbolos, professor, dependências')
