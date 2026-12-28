from pathlib import Path
import sys, json, tempfile, os, subprocess, socket, time, urllib.request as u
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro import cain_estudo as c
checks=[]
def check(name,v):
 assert v,name
 checks.append(name)
def denied(f):
 try:f()
 except (ValueError,OSError):return True
 return False
with tempfile.TemporaryDirectory(prefix="taro-cain-qa-") as tmp:
 base=Path(tmp)
 check("known_no_db",len(c.variants(base,"qa","naipes",1))==1 and not (base/"cain-r24").exists())
 check("guest_no_db",len(c.variants(base,"visitante","naipes",3))==1 and not (base/"cain-r24").exists())
 r=c.variants(base,"qa","naipes",3)
 check("unique",len(r)==3 and len({tuple(x["id"] for x in v["cards"]) for v in r})==3)
 v=r[1]; ids=[x["id"] for x in v["cards"]]
 check("catalog",all(x["naipe"]==g for x,g in zip(v["cards"],c.THEMES["naipes"])))
 check("answer",c.answer(base,"qa",v["id"],ids)["score"]==3)
 check("incorrect",c.answer(base,"qa",v["id"],ids[::-1])["score"]==1)
 check("other_profile",denied(lambda:c.answer(base,"other",v["id"],ids)))
 check("feedback",c.feedback(base,"qa",v["id"],True)["ok"])
 check("duplicate",denied(lambda:c.feedback(base,"qa",v["id"],False)))
 check("foreign_feedback",denied(lambda:c.feedback(base,"other",v["id"],True)))
 check("graph_3",c.variants(base,"qa","naipes",3)[1]["graph_events"]==3)
 check("theme_separation",c.variants(base,"qa","arcano",3)[1]["graph_events"]==0)
 check("profile_separation",c.variants(base,"other","naipes",3)[1]["graph_events"]==0)
 with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
 env=dict(os.environ,TARO_HOME=str(base/"home"),TARO_DADOS=str(base/"host"),TARO_SAIDA=str(base/"out"),TARO_BARALHOS_PASTA=str(base/"cards"),TARO_NUCLEO_DIR=str(base/"none"),TARO_PORTA=str(port))
 app=Path(__file__).resolve().parents[1]
 url=f"http://127.0.0.1:{port}"
 def call(action,**extra):
  b=json.dumps(dict(acao=action,perfil="doug",**extra)).encode()
  return json.load(u.urlopen(u.Request(url+"/api/taro",data=b,headers={"Content-Type":"application/json","Origin":url}),timeout=12))
 p=subprocess.Popen([sys.executable,"main.py","--sem-janela"],cwd=app,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(80):
   try:
    with u.urlopen(url,timeout=1) as res: html=res.read()
    break
   except Exception:time.sleep(.15)
  else:raise RuntimeError("server startup")
  check("http_home",len(html)>1000)
  a=call("cain_estudo",theme="naipes",n=3)
  check("http_variants",len(a.get("variants",[]))==3)
  v=a["variants"][1];ids=[x["id"] for x in v["cards"]]
  check("http_answer",call("cain_estudo_responder",id=v["id"],picks=ids)["score"]==3)
  check("http_feedback",call("cain_estudo_feedback",id=v["id"],useful=True)["ok"])
  check("http_graph",call("cain_estudo",theme="naipes",n=3)["variants"][1]["graph_events"]==3)
 finally:p.terminate();p.wait(timeout=15)
print(json.dumps({"checks":checks,"total":len(checks)},ensure_ascii=False))
