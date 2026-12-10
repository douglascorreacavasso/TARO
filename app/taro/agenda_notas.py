"""Agenda pessoal independente das leituras seladas."""
import datetime as dt, uuid, re

def operar(T,pf,acao,d):
    T._perfil_ok(pf,gravar=acao!='agenda_notas')
    if pf=='visitante': return {'notas':[]}
    nome='agenda_notas.json'
    with T.trava:
        dados=T._ler_arq(nome,{})
        notas=dados.setdefault(pf,[])
        if acao=='agenda_notas':
            return {'notas':sorted(notas,key=lambda x:(x['dia'],x['hora']))}
        if acao=='agenda_nota_apagar':
            dados[pf]=[n for n in notas if n['id']!=d.get('id')]
        else:
            dia=dt.date.fromisoformat(str(d.get('dia',''))).isoformat()
            hora=str(d.get('hora','')); dt.time.fromisoformat(hora)
            if not re.fullmatch(r'[0-9]{2}:[0-9]{2}',hora): raise ValueError('Hora inválida')
            texto=str(d.get('texto','')).strip()[:1000]
            if not texto: raise ValueError('Escreva uma anotação')
            id_=d.get('id') or uuid.uuid4().hex
            if d.get('id') and not any(n['id']==id_ for n in notas): raise ValueError('Anotação não encontrada')
            dados[pf]=[n for n in notas if n['id']!=id_]+[{'id':id_,'dia':dia,'hora':hora,'texto':texto}]
        T._gravar_arq(nome,dados)
    return {'ok':True}
