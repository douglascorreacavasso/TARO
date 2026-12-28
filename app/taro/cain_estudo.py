"""Study exercises on the existing deck catalogue, no divination, bets or personal claims."""
from pathlib import Path
from contextlib import closing
import os,json,hashlib,subprocess,sqlite3,uuid,random,shutil
from .cartas import POR_ID
P=Path(__file__).parent/"cain_r24"
THEMES={"naipes":("paus","copas","espadas"),"arcano":("maiores","ouros","copas"),"contraste":("ouros","espadas","paus")}
def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def run(path,payload):
    n=Path(os.environ.get("ProgramFiles",r"C:\\Program Files"))/"nodejs/node.exe"
    if os.name!="nt":
        v=shutil.which("node")
        if not v:raise ValueError("Node local indisponível")
        n=Path(v).resolve()
    if not n.is_file():raise ValueError("Node local indisponível")
    for rel,sha in json.loads((P/"MANIFEST.json").read_text(encoding="utf8")).items():
        f=(P/rel).resolve()
        if not f.is_relative_to(P.resolve()) or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise ValueError("CAIN integridade inválida")
    try:q=subprocess.run([str(n),str(path)],input=json.dumps(payload),text=True,encoding="utf8",capture_output=True,timeout=8,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except subprocess.TimeoutExpired:raise ValueError("CAIN tempo limite")
    if q.returncode:raise ValueError("CAIN indisponível")
    return json.loads(q.stdout)
def db_at(base):
    p=Path(base)/"cain-r24";p.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(p/"taro-study.sqlite",timeout=5)
    db.execute("CREATE TABLE IF NOT EXISTS proposals (id TEXT PRIMARY KEY, owner TEXT, theme TEXT, cards TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS feedback (id TEXT PRIMARY KEY, useful INTEGER)")
    return db
def graph(db,owner,theme):
    rows=[{"id":rid,"cards":json.loads(cards),"useful":bool(useful)} for rid,cards,useful in db.execute("SELECT p.id,p.cards,f.useful FROM proposals p JOIN feedback f ON p.id=f.id WHERE p.owner=? AND p.theme=? ORDER BY f.rowid DESC LIMIT 500",(owner,theme))]
    return run(Path(__file__).with_name("cain_estudo_graph.cjs"),{"owner":owner,"theme":theme,"rows":rows})
def public_cards(ids):
    return [{k:POR_ID[cid][k] for k in ("id","nome","numero","naipe")} for cid in ids]
def variants(base,pid,theme,n):
    if theme not in THEMES or type(n) is not int or not 1<=n<=3:raise ValueError("Opções inválidas")
    owner=digest(["taro",pid]);groups=THEMES[theme];pools=[[cid for cid,c in POR_ID.items() if c["naipe"]==g] for g in groups]
    first=[p[0] for p in pools];known={tuple(first)}
    out=[{"id":None,"source":"exercício conhecido","cards":public_cards(first)}]
    if n==1:return out
    if pid=="visitante":return out # no writes for guest
    with closing(db_at(base)) as db,db:
        g=graph(db,owner,theme);scores=g["scores"];actions=[];mapping={}
        rng=random.SystemRandom()
        for i,pool in enumerate(pools):
            ids=rng.sample(pool,4);ids.sort(key=lambda cid:-scores.get(cid,0))
            for j,cid in enumerate(ids):
                aid=f"pick{i}_{j}";mapping[aid]=(i,j,cid)
                actions.append({"id":aid,"role":"card_"+cid,"requires":[[0,i,i]],"delta":[[0,1]],"assign":[[i+1,j+1]]})
        q={"version":3,"goal":"plan","id":"taro-"+uuid.uuid4().hex[:16],"context":{"domain":"taro_study","initial":[0]*4,"limits":[3,4,4,4],"target":[[0,3,3]],"actions":actions,"horizon":3},"constraints":{"budget":400,"alternatives":8}}
        x=run(P/"bridge-r24.cjs",{"action":"request","request":q,"memory":{}})
        if x.get("ok") is not True:raise ValueError("CAIN recusou")
        r=x["result"]
        if r.get("version")!=3 or not 0<=r.get("used",-1)<=400:raise ValueError("Recibo inválido")
        for a in r.get("alternatives",[]):
            if len(a.get("path",[]))!=3:continue
            state=[0]*4;ids=[];roles=[]
            for aid in a["path"]:
                if aid not in mapping:break
                i,j,cid=mapping[aid]
                if i!=state[0] or POR_ID[cid]["naipe"]!=groups[i]:break
                state[0]+=1;state[i+1]=j+1;ids.append(cid);roles.append("card_"+cid)
            if state[0]!=3 or state!=a.get("state") or roles!=a.get("roles") or len(set(ids))!=3 or tuple(ids) in known:continue
            known.add(tuple(ids));rid=uuid.uuid4().hex
            db.execute("INSERT INTO proposals VALUES (?,?,?,?)",(rid,owner,theme,json.dumps(ids)))
            out.append({"id":rid,"source":"CAIN R24","cards":public_cards(ids),"graph_events":g["stats"]["eventos"],"used":r["used"]})
            if len(out)>=n:break
    return out
def answer(base,pid,rid,picks):
    if pid=="visitante" or not isinstance(rid,str) or not isinstance(picks,list) or len(picks)!=3:raise ValueError("Resposta inválida")
    owner=digest(["taro",pid])
    with closing(db_at(base)) as db:
        row=db.execute("SELECT theme,cards FROM proposals WHERE id=? AND owner=?",(rid,owner)).fetchone()
    if not row:raise ValueError("Exercício desconhecido neste perfil")
    theme,raw=row;ids=json.loads(raw);groups=THEMES[theme]
    if len(ids)!=3 or len(set(ids))!=3 or any(POR_ID[c]["naipe"]!=g for c,g in zip(ids,groups)):raise ValueError("Recibo inválido")
    if any(type(x) is not str or x not in ids for x in picks):raise ValueError("Escolha inválida")
    return {"correct":ids,"score":sum(a==b for a,b in zip(picks,ids))}
def feedback(base,pid,rid,useful):
    if pid=="visitante" or not isinstance(rid,str) or type(useful) is not bool:raise ValueError("Avaliação inválida")
    owner=digest(["taro",pid])
    with closing(db_at(base)) as db,db:
        if not db.execute("SELECT id FROM proposals WHERE id=? AND owner=?",(rid,owner)).fetchone():raise ValueError("Exercício desconhecido neste perfil")
        try:db.execute("INSERT INTO feedback VALUES (?,?)",(rid,int(useful)))
        except sqlite3.IntegrityError:raise ValueError("Avaliação já registrada")
    return {"ok":True}
