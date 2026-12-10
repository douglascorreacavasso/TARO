# -*- coding: utf-8 -*-
"""TARÔ · INTERPRETADOR DA FALA (pedido do doug, 06/12/2026). Claude (infraestrutura).

Transforma o que o doug FALA (já em texto, vindo da transcrição local ou digitado) em comandos para a tela «Números»:
  • nomes de cartas: «dez de copas», «a lua», «rei de espadas invertido», «ás de ouros», «arcano treze», «oito paus»;
  • várias cartas numa frase: «a torre, três de espadas e o sol invertido»;
  • «invertida» sozinho vale para a última carta; «desfazer», «limpar» e «calcular» (também «interpretar», «pronto»).
Tolera erro de transcrição (acentos, plural, letra a mais ou a menos) por semelhança, e diz o que não entendeu em vez de adivinhar:
se uma palavra não vira carta nem comando, ela volta em `nao_entendi` e nada é marcado por ela.
Sem rede, sem modelo: só texto e tabelas do próprio programa."""
import difflib
import re
import unicodedata

from . import cartas as C

NUMEROS = {"um": 1, "uma": 1, "as": 1, "ase": 1, "ace": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
           "valete": 11, "valet": 11, "pajem": 11, "princesa": 11, "cavaleiro": 12, "cavalo": 12, "principe": 12, "rainha": 13, "rei": 14}
ORDINAIS_MAIORES = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12,
                    "treze": 13, "catorze": 14, "quatorze": 14, "quinze": 15, "dezesseis": 16, "dezasseis": 16, "dezessete": 17, "dezassete": 17, "dezoito": 18, "dezenove": 19, "dezanove": 19,
                    "vinte": 20, "vinte e um": 21, "vinte e uma": 21}
NAIPES = {"paus": "paus", "pau": "paus", "bastos": "paus", "basto": "paus", "copas": "copas", "copa": "copas", "tacas": "copas", "espadas": "espadas", "espada": "espadas",
          "ouros": "ouros", "ouro": "ouros", "moedas": "ouros", "pentaculos": "ouros", "pentaculo": "ouros", "diamantes": "ouros"}
MAIORES = {   # frase normalizada (sem artigo) -> id
    "louco": "m00", "bobo": "m00", "mago": "m01", "mago da vida": "m01", "sacerdotisa": "m02", "papisa": "m02", "imperatriz": "m03", "imperador": "m04", "hierofante": "m05", "papa": "m05",
    "enamorados": "m06", "namorados": "m06", "amantes": "m06", "carro": "m07", "forca": "m08", "eremita": "m09", "ermitao": "m09", "roda da fortuna": "m10", "roda": "m10",
    "justica": "m11", "enforcado": "m12", "pendurado": "m12", "morte": "m13", "temperanca": "m14", "diabo": "m15", "torre": "m16", "estrela": "m17", "lua": "m18", "sol": "m19",
    "julgamento": "m20", "mundo": "m21",
}
INVERTIDA = {"invertida", "invertido", "invertidas", "invertidos", "virada", "virado", "ao contrario", "de cabeca para baixo", "de ponta cabeca"}
COMANDOS = {"calcular": "calcular", "calcula": "calcular", "calculo": "calcular", "interpretar": "calcular", "interpreta": "calcular", "interpretacao": "calcular", "pronto": "calcular",
            "terminei": "calcular", "fechar leitura": "calcular", "ler": "calcular", "desfazer": "desfazer", "desfaz": "desfazer", "apagar ultima": "desfazer", "apagar a ultima": "desfazer",
            "volta": "desfazer", "voltar": "desfazer", "limpar": "limpar", "limpa": "limpar", "recomecar": "limpar", "zerar": "limpar", "comecar de novo": "limpar"}
IGNORAR = {"de", "da", "do", "das", "dos", "a", "o", "as", "os", "e", "depois", "em", "seguida", "carta", "cartas", "proxima", "proximo", "mais", "tambem", "arcano", "ai", "esta", "essa",
           "agora", "entao", "ta", "tá", "ok", "bom", "so", "que", "saiu", "tirei", "tirou", "outra", "ela", "ele", "tem", "foi", "vem", "veio"}


def normalizar(t):
    t = unicodedata.normalize("NFKD", str(t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9 ]+", " ", t.replace("-", " "))
    return re.sub(r"\s+", " ", t).strip()


def _perto(pal, opcoes, corte=0.78):
    if pal in opcoes:
        return pal
    if len(pal) < 4:
        return None
    r = difflib.get_close_matches(pal, list(opcoes), n=1, cutoff=corte)
    return r[0] if r else None


def _id_menor(valor, naipe):
    return f"{naipe}_{valor:02d}"


NAIPE_RE = r"(?:paus?|bastos?|copas?|tacas|espadas?|ouros?|oros|orus|moedas|pentaculos?|diamantes)"
# o que o reconhecimento de voz costuma ouvir no lugar de «dez de» e «rei de» antes de um naipe (achado no teste com voz sintética, 06/12)
CONFUSOES = [(rf"\b(?:desde|des de|dez e|deis de|deis|des)\s+(?=(?:o |a )?{NAIPE_RE}\b)", "dez de "),
             (rf"\b(?:heide o|hei de o|heide|hei de|reide|rey de|rei e|rede|reis de|reis)\s+(?=(?:o |a )?{NAIPE_RE}\b)", "rei de "),
             (r"\b(?:orus|oros)\b", "ouros")]



def _confusoes(norm):
    for pad, rep in CONFUSOES:
        norm = re.sub(pad, rep, norm)
    return norm


def interpretar(texto):
    """devolve {'itens': [{'tipo': 'carta', 'id', 'invertida', 'dito'} | {'tipo': 'comando', 'comando'}], 'nao_entendi': [palavras], 'normalizado': texto}"""
    norm = normalizar(texto)
    norm = _confusoes(norm)
    # frases de comando e de inversão com mais de uma palavra viram uma palavra só
    for frase, cmd in sorted(COMANDOS.items(), key=lambda kv: -len(kv[0])):
        if " " in frase:
            norm = re.sub(rf"\b{frase}\b", frase.replace(" ", "_"), norm)
    for frase in sorted(INVERTIDA, key=len, reverse=True):
        if " " in frase:
            norm = re.sub(rf"\b{frase}\b", "invertida", norm)
    norm = re.sub(r"\bvinte e um(a)?\b", "vinte_e_um", norm)
    toks = norm.split()
    itens, nao, i = [], [], 0
    n = len(toks)

    def ultimo_carta():
        for it in reversed(itens):
            if it["tipo"] == "carta":
                return it
        return None
    while i < n:
        t = toks[i]
        # comando
        c = COMANDOS.get(t) or COMANDOS.get(t.replace("_", " ")) or COMANDOS.get(_perto(t, COMANDOS.keys(), 0.85) or "")
        if c and t not in IGNORAR:
            itens.append({"tipo": "comando", "comando": c, "dito": t})
            i += 1
            continue
        # invertida (vale para a carta do mesmo trecho ou, sozinha, para a última)
        if t in INVERTIDA or _perto(t, ["invertida", "invertido"], 0.82):
            u = ultimo_carta()
            if u:
                u["invertida"] = True
            else:
                nao.append(t)
            i += 1
            continue
        if t in ("a", "o", "os"):                                   # artigo solto: «a lua», «o sol», «os enamorados»
            i += 1
            continue
        # arcano maior pelo número: «arcano treze», «arcano 13»
        if t == "arcano" and i + 1 < n:
            prox = toks[i + 1]
            val = int(prox) if prox.isdigit() else ORDINAIS_MAIORES.get(prox.replace("_", " "))
            if val is not None and 0 <= val <= 21:
                itens.append({"tipo": "carta", "id": f"m{val:02d}", "invertida": False, "dito": f"arcano {prox}"})
                i += 2
                continue
        # carta menor: [número ou figura] [de] [naipe]
        rank = None
        if t.isdigit() and 1 <= int(t) <= 10:
            rank = int(t)
        elif t in NUMEROS:
            rank = NUMEROS[t]
        else:
            p = _perto(t, NUMEROS.keys(), 0.8)
            if p:
                rank = NUMEROS[p]
        if rank is not None:
            j = i + 1
            if j < n and toks[j] in ("de", "do", "da"):
                j += 1
            naipe = None
            if j < n:
                naipe = NAIPES.get(toks[j]) or (NAIPES.get(_perto(toks[j], NAIPES.keys(), 0.8) or "") if len(toks[j]) >= 3 else None)
            if naipe:
                itens.append({"tipo": "carta", "id": _id_menor(rank, naipe), "invertida": False, "dito": " ".join(toks[i:j + 1])})
                i = j + 1
                continue
            # «a lua», «o sol» não passam por aqui; «um» ou «as» soltos são artigos
            if t in ("um", "uma", "as", "a", "o"):
                i += 1
                continue
        # arcano maior pelo nome (1 a 3 palavras)
        achou = False
        for tam in (3, 2, 1):
            if i + tam > n:
                continue
            fr = " ".join(toks[i:i + tam])
            mesmas = [k for k in MAIORES if k.count(" ") == tam - 1]          # só compara com nomes do mesmo número de palavras (senão «louco 6» engole o «6»)
            alvo = MAIORES.get(fr) or (MAIORES.get(_perto(fr, mesmas, 0.8) or "") if len(fr) >= 4 else None)
            if alvo:
                itens.append({"tipo": "carta", "id": alvo, "invertida": False, "dito": fr})
                i += tam
                achou = True
                break
        if achou:
            continue
        if t not in IGNORAR and not t.isdigit():
            nao.append(t)
        i += 1
    return {"itens": itens, "nao_entendi": nao, "normalizado": norm}


def aplicar(lista_atual, itens):
    """aplica os itens a uma lista de cartas {'id','invertida'}: devolve (nova lista, pediu_calcular, avisos). Carta repetida é recusada com aviso."""
    cartas = [dict(c) for c in lista_atual]
    calcular, avisos = False, []
    for it in itens:
        if it["tipo"] == "carta":
            if any(c["id"] == it["id"] for c in cartas):
                avisos.append(f"{C.POR_ID[it['id']]['nome']} já está na leitura")
                continue
            if len(cartas) >= 20:
                avisos.append("o limite é de 20 cartas")
                continue
            cartas.append({"id": it["id"], "invertida": bool(it.get("invertida"))})
        else:
            if it["comando"] == "calcular":
                calcular = True
            elif it["comando"] == "desfazer" and cartas:
                cartas.pop()
            elif it["comando"] == "limpar":
                cartas = []
    return cartas, calcular, avisos
