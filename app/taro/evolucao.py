"""Motores incrementais; não modificam leituras seladas nem fazem previsão factual."""
from collections import Counter
from pathlib import Path
import math, json, hashlib
from . import cartas as C, tipos_baralho as TB


def wilson(k,n):
    if not 0<=k<=n: raise ValueError('Contagem inválida')
    if not n:return None
    z=1.959963984540054;p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0,mid-delta),min(1,mid+delta)]

def holm(valores):
    """Ajuste para uma família predefinida de testes; não corrige seleção posterior."""
    out=[0]*len(valores);prev=0
    for i,(idx,p) in enumerate(sorted(enumerate(valores),key=lambda x:x[1])):
        if not 0<=p<=1:raise ValueError('p inválido')
        prev=min(1,max(prev,(len(valores)-i)*p));out[idx]=prev
    return out

def contexto(cartas,tema,pergunta=''):
    from .relacoes import relacoes, composicao
    import unicodedata,re
    def norm(x):return ''.join(c for c in unicodedata.normalize('NFKD',str(x).lower()) if not unicodedata.combining(c))
    vocab={'amor':{'amor','namoro','relacionamento','casamento','parceiro','afetivo'},'trabalho':{'trabalho','emprego','carreira','profissao','empresa','projeto'},'dinheiro':{'dinheiro','financas','investimento','divida','salario'},'bem_estar':{'saude','bem-estar','sono','cansaco','ansiedade'},'espiritual':{'espiritual','meditacao','espiritualidade'}}
    tokens=set(re.findall(r'[a-z-]+',norm(pergunta)))
    candidatos={k:len(tokens&v) for k,v in vocab.items()}; maximo=max(candidatos.values(),default=0)
    sugeridos=[k for k,v in candidatos.items() if v==maximo and v>0]
    area='bem_estar' if tema=='saude' else tema
    if area not in vocab and len(sugeridos)==1:area=sugeridos[0]
    if area not in vocab:area='geral'
    linhas=[]
    for i,c in enumerate(cartas):
        base=c.get('sentido') or c.get('invertido' if c.get('invertida') else 'normal','')
        linhas.append({'posicao':c.get('posicao') or i+1,'carta':c['nome'],'sentido':c.get('meu_sentido') or (base if c.get('escopo')=='geral' else c.get('areas',{}).get(area) or base),'escopo':c.get('escopo',''),'areas':c.get('areas',{}) if c.get('escopo')=='geral' else {},'sentido_base':base,'pessoal':c.get('meu_sentido',''),'fonte':c.get('areas',{}).get('fonte','Banco TARÔ'),'astro':c.get('astro','')})
    pares=relacoes(cartas)
    return {'tema':tema,'area':area,'sugestoes':sugeridos,'ambiguo':len(sugeridos)>1,'cartas':linhas,'relacoes':pares,'composicao':composicao(cartas,pares),'aviso':'Relações simbólicas, não previsão factual. Questões médicas, jurídicas ou financeiras exigem orientação profissional.'}

def comparar(leituras):
    if not 2<=len(leituras)<=30:raise ValueError('Selecione entre 2 e 30 leituras')
    cartas=Counter(c['id'] for l in leituras for c in {c['id']:c for c in l['cartas']}.values())
    temas=Counter(l.get('tema','geral') for l in leituras)
    return {'leituras':len(leituras),'recorrentes':[{'id':k,'nome':C.POR_ID[k]['nome'],'leituras':v} for k,v in cartas.most_common() if v>1 and k in C.POR_ID],'temas':dict(temas),'aviso':'Frequência descritiva; não prova significado causal.'}

def escolas(cid):
    if cid not in C.POR_ID:raise ValueError('Carta inválida')
    return {'id':cid,'escolas':{k:TB.nome_escola(cid,k) for k in ('waite','marselha','thoth')},'astro':C.POR_ID[cid]['astro'],'tradicao':'Golden Dawn (correspondências tradicionais)' }

def diagnostico(pasta):
    raiz=Path(pasta);ok=[];erros=[]
    for p in sorted(raiz.glob('*.json')):
        try:
            with p.open(encoding='utf8') as f:json.load(f)
            ok.append(p.name)
        except (ValueError,OSError):erros.append(p.name)
    return {'json_validos':ok,'json_invalidos':erros,'cartas':len(C.CARTAS),'aviso':'Diagnóstico somente leitura; não repara nem apaga dados.'}

def exportar_grafo(g):
    """Intercâmbio intermediário tipado; não simula banco SQLite GEP nem validação externa."""
    ids={k:'tarot:n_'+hashlib.sha256(k.encode()).hexdigest()[:32] for k in g['nos']}
    nos=[{'id':ids[k],'tipo':'conceito','texto':str(n['texto'])[:600],'camada':str(n.get('camada',''))} for k,n in g['nos'].items()]
    edges=[]
    for key,e in g['arestas'].items():
        a,b=json.loads(key)
        if a in ids and b in ids:edges.append({'de':ids[a],'para':ids[b],'tipo':'coativacao','peso':e['peso'],'usos':e['usos'],'sucessos':e['sucessos'],'falhas':e['falhas']})
    return {'formato':'taro-intercambio-1','compatibilidade':'Tipos e IDs GEP V1; exige importador oficial e aprovação. Não é arquivo GEP.','nos':nos,'arestas':edges}


def integrar_marcacoes(cartas,pulsos):
    """Preserva a leitura tradicional e distingue anotações do usuário de regras experimentais."""
    defs={p['id']:p for p in pulsos};linhas=[];favor=contra=0
    for c in cartas:
        pulso=c.get('pulso'); p=defs.get(pulso,{});det=[]
        if pulso:
            det.append('pulso '+str(p.get('nome',pulso))+': '+str(p.get('sentido','sem regra cadastrada'))+(' (em teste)' if p.get('teste') else ''))
            if not p.get('teste'):
                if pulso=='claro':favor+=1
                elif pulso=='escuro':contra+=1
            if p.get('intensidade') and c.get('intensidade'):det.append('intensidade '+str(c['intensidade'])+'/5')
        if c.get('brilho'):det.append('brilho '+str(c['brilho'])+' (marcação visual)')
        if c.get('gif'):det.append('símbolo '+str(c['gif']))
        if c.get('tags'):det.append('etiquetas: '+', '.join(map(str,c['tags'])))
        if c.get('nota'):det.append('anotação: '+str(c['nota']))
        if det:linhas.append({'carta':c['nome'],'ordem':c.get('ordem'),'detalhes':det})
    texto=''
    if linhas:
        texto='Marcas informadas: '+ '; '.join(l['carta']+' — '+', '.join(l['detalhes']) for l in linhas)+'. '
        if favor or contra:
            texto+=f'Pelos pulsos registrados: {favor} a favor e {contra} contra. '
        texto+='São indicações pessoais; não equivalem a fatos nem a probabilidades de previsão.'
    return {'cartas':linhas,'a_favor':favor,'contra':contra,'texto':texto}
