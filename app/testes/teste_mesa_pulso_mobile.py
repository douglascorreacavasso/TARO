"""Regressão de semântica, persistência e pareamento em processo HTTP real."""
import os,sys,tempfile,subprocess,time,urllib.request as u,urllib.error,json,http.cookiejar,socket
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro import cartas as C
from taro.mesa_semantica import estado,resposta
for cid in C.POR_ID:
 for giro in (0,45,90,135,180,270,315):
  for inv in (False,True):
   for pulso,voto in [('claro','sim'),('escuro','nao')]:
    e=estado(dict(id=cid,giro=giro,invertida=inv,pulso=pulso))
    assert e['sim_nao']==voto and e['invertida']==(pulso=='escuro') and resposta([e])['resposta']==voto
    assert e['escopo']==('geral' if C.POR_ID[cid]['naipe']=='maiores' else 'especifico')
print('PASS 2184 combinações de cartas, giro, inversão e pulso')
assert estado(dict(id='m10',giro=90,pulso='vermelho'))['sim_nao']=='talvez'
assert resposta([{'sim_nao':'sim'},{'sim_nao':'nao'}])['resposta']=='talvez'
with tempfile.TemporaryDirectory() as t:
 s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
 p=subprocess.Popen([sys.executable,'main.py','--sem-janela','--celular'],env=dict(os.environ,TARO_HOME=t,TARO_PORTA=str(port)),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 local=f'http://127.0.0.1:{port}/';op=u.build_opener(u.ProxyHandler({}),u.HTTPCookieProcessor(http.cookiejar.CookieJar()));pc=u.build_opener(u.ProxyHandler({}))
 def api(o,base,acao,**kw):
  return json.load(o.open(u.Request(base+'api/taro',data=json.dumps(dict(acao=acao,perfil='doug',sessao='teste',**kw)).encode(),headers={'Content-Type':'application/json'}),timeout=5))
 try:
  for _ in range(60):
   try:info=api(pc,local,'celular_info');break
   except Exception:time.sleep(.1)
  else:raise RuntimeError('servidor não iniciou')
  remoto=info['enderecos'][0]
  with op.open(remoto+'entrar',('pin='+info['pin']).encode()) as r:
   assert 'modo=celular' in r.url and b'celular-vinculado' in r.read()
  m=api(op,remoto,'mesa');m['cartas']=[dict(id='m10',pulso='escuro',invertida=False,ordem=1,giro=0,nota='Minha descrição',tags=['Minha etiqueta'])];m['pergunta']='Teste'
  api(op,remoto,'salvar_mesa',dados=m)
  api(op,remoto,'meu_sentido',carta='m10',invertida=True,texto='Meu sentido invertido')
  l=api(op,remoto,'ler_mesa',dados=m);c=l['cartas'][0]
  assert l['sim_nao']['resposta']=='nao' and c['invertida'] and not c['invertida_visual'] and c['escopo']=='geral' and c['sentido']=='Meu sentido invertido' and c['nota']=='Minha descrição'
  mpc=api(pc,local,'mesa');assert mpc['cartas'][0]['tags']==['Minha etiqueta'] and mpc['cartas'][0]['nota']=='Minha descrição'
  assert next(c for c in api(pc,local,'cartas')['cartas'] if c['id']=='m10')['meu_invertido']=='Meu sentido invertido'
  print('PASS PIN real, modo vinculado, Roda da Fortuna = NÃO, etiqueta, descrição e significado pessoal persistidos no PC')
 finally:p.terminate();p.wait()
