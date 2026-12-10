import tempfile,os,sys,json,base64,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main
from taro import baralhos as B
from taro.biblioteca import Biblioteca
from PIL import Image
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp
 p=main.ProgramaTaro('tarot','Teste',str(Path(main.__file__).parent),0)
 def api(ac,**kw):return p.api('/api/taro',dict(acao=ac,perfil='doug',sessao='r5',**kw))
 m={'pergunta':'Meu dia?','cartas':[{'id':'m01','ordem':1,'pulso':'claro','brilho':'branco','gif':'lua','tags':['trabalho'],'nota':'atenção'},{'id':'m18','ordem':2,'pulso':'dourado'},{'id':'m16','ordem':3,'pulso':'vermelho','intensidade':4}]}
 x=api('ler_mesa',dados=m)
 assert x['marcacoes']['a_favor']==1 and x['marcacoes']['contra']==0
 for t in ['brilho branco','lua','trabalho','atenção','em teste','intensidade 4/5']:assert t in x['sintese'],t
 assert len(x['cartas'])==3
 print('PASS interpretação com pulsos, brilho, símbolo, etiquetas, nota e intensidade')
 im=Image.new('RGB',(30,50),'purple');b=io.BytesIO();im.save(b,'PNG');data=base64.b64encode(b.getvalue()).decode()
 f=B.importar('Teste cache','x.png',data)['arquivo'];pasta=Path(B.IMPORTADOS)/'Teste cache';path=pasta/f
 B._HASHES.clear();a=B.abrir('Teste cache',{});assert len(B._HASHES)==1
 b=B.abrir('Teste cache',{});assert a==b and len(B._HASHES)==1
 im=Image.new('RGB',(30,50),'gold');im.save(path);c=B.abrir('Teste cache',{});assert c['arquivos'][0]['sha']!=a['arquivos'][0]['sha']
 print('PASS cache incremental e invalidação de imagem editada')
 bi=p.biblioteca;bi.definir_modelo('Teste cache','tarot78');bi.definir_modelo('Teste cache','maiores22');assert Path(bi.arq+'.bak').exists()
 Path(bi.arq).write_text('{',encoding='utf8')
 try:bi.definir_modelo('Teste cache','tarot78');raise AssertionError('corrompido aceito')
 except ValueError:pass
 assert Path(bi.arq).read_text()=='{';assert json.loads(Path(bi.arq+'.bak').read_text())['baralhos']
 print('PASS biblioteca corrompida não sobrescrita, backup preservado')
 server=p.criar_servidor();port=server.server_address[1]
 import threading
 worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
 try:
  from nucleo_portatil import ja_aberto
  assert ja_aberto(port)
 finally:server.shutdown();server.server_close();worker.join()
 assert not ja_aberto(port)
 print('PASS detecção servidor existente e encerrado')
