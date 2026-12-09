import os, subprocess, tempfile, time, json, urllib.request as u, urllib.error, socket, http.cookiejar
with tempfile.TemporaryDirectory() as t:
 env=dict(os.environ,TARO_HOME=t,TARO_PORTA='48992'); port=48992
 def start():
  p=subprocess.Popen(['python','main.py','--sem-janela','--celular'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(40):
   try:info=local();return p,info
   except Exception:time.sleep(.15)
  p.terminate();raise RuntimeError('server not ready')
 def local():
  return json.load(u.urlopen(u.Request(f'http://127.0.0.1:{port}/api/taro',data=b'{"acao":"celular_info"}',headers={'Content-Type':'application/json'}),timeout=2))
 def req(opener,url,data=None):
  try:
   with opener.open(url,data,timeout=3) as r:return r.status,r.read()
  except urllib.error.HTTPError as e:return e.code,e.read()
 p,info=start()
 try:
  url=info['enderecos'][0];op=u.build_opener(u.ProxyHandler({}),u.HTTPCookieProcessor(http.cookiejar.CookieJar()));assert req(op,url)[0]==401
  assert req(op,url+'entrar',b'pin=abcdef')[0]==403
  assert req(op,url+'entrar',('pin='+info['pin']).encode())[0]==200
  assert req(op,url+'api/taro',b'{"acao":"celular_info"}')[0]==403
  assert req(op,url+'api/taro',b'{"acao":"cartas"}')[0]==200
  print('PASS rede local: PIN, bloqueio sem autenticação, sessão e proteção do PIN')
 finally:p.terminate();p.wait()
 p,info2=start()
 try:
  assert info2['pin']!=info['pin'];assert req(op,url)[0]==401;assert req(op,url+'entrar',('pin='+info['pin']).encode())[0]==403
  print('PASS reinício: PIN anterior e cookie anterior inválidos')
 finally:p.terminate();p.wait()
