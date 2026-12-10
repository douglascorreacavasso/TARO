# -*- coding: utf-8 -*-
"""TARÔ · TIPOS DE BARALHO, CONVERSÕES, ESCOLAS e TIRAGENS POR BARALHO. Claude, 22/11/2026 (pedido do doug).

O doug tem baralhos de vários tipos: completo (78), só de arcanos maiores (22), só de menores (56) e outros recortes. Este módulo:
  1. define os TIPOS de baralho (cada um é um recorte das 78 cartas do banco);
  2. CONVERTE uma carta de um tipo para outro por três métodos, todos escritos e explicados (nada é adivinhado):
       numero   = redução numerológica (Ás=1 ... Rei=14 ↔ arcano de mesmo número; 15 a 21 reduzem por soma dos dígitos);
       astro    = Golden Dawn (menores 2–10 pelo decanato → signo → arcano do signo; arcano de planeta ↔ decanatos do regente);
       elemento = naipe ↔ elemento ↔ arcano de elemento (Paus Fogo XX, Copas Água XII, Espadas Ar 0, Ouros Terra XXI);
  3. converte entre ESCOLAS de numeração e nome (Waite, Marselha, Thoth);
  4. oferece TIRAGENS próprias de cada tipo (algumas com regra "uma carta de cada naipe") e o sorteio por tipo, com semente.
As fontes discordam em detalhes (ver TELAS_V2/PESQUISA.md); as tabelas aqui são as do banco do programa e dos testes.
As tiragens específicas e os nomes de cada posição são SUGESTÃO do Claude para o doug revisar (marcadas assim na tela)."""
import random

from . import cartas as C

SIGLAS = {"paus": "Paus", "copas": "Copas", "espadas": "Espadas", "ouros": "Ouros"}

# ---------------------------------------------------------------- tipos de baralho
_TODAS = [c["id"] for c in C.CARTAS]
_MAIORES = [c["id"] for c in C.CARTAS if c["naipe"] == "maiores"]
_MENORES = [c["id"] for c in C.CARTAS if c["naipe"] != "maiores"]
TIPOS = {
    "completo_78": {"nome": "Completo (78)", "descricao": "22 arcanos maiores + 56 menores: o baralho de tarô inteiro.",
                    "ids": _TODAS, "meu": True},
    "maiores_22": {"nome": "Só arcanos maiores (22)", "descricao": "O Louco (0) ao Mundo (XXI). Muitos baralhos de arte e de oráculo são assim.",
                   "ids": _MAIORES, "meu": True},
    "menores_56": {"nome": "Só arcanos menores (56)", "descricao": "4 naipes × 14 cartas (Ás a 10, Valete, Cavaleiro, Rainha, Rei).",
                   "ids": _MENORES, "meu": True},
    "numeradas_40": {"nome": "Menores numerados (40)", "descricao": "Ás a 10 dos 4 naipes, sem as figuras (baralho de cartas comum + Ás).", "ids": [c for c in _MENORES if C.POR_ID[c]["valor"] <= 10], "meu": False},
    "figuras_16": {"nome": "Só figuras da corte (16)", "descricao": "Valete, Cavaleiro, Rainha e Rei dos 4 naipes (as 'pessoas' do tarô).", "ids": [c for c in _MENORES if C.POR_ID[c]["valor"] >= 11], "meu": False},
    "decanos_36": {"nome": "Decanos (36)", "descricao": "Os menores de 2 a 10: as 36 cartas dos decanatos do zodíaco (Golden Dawn).", "ids": [c for c in _MENORES if 2 <= C.POR_ID[c]["valor"] <= 10], "meu": False},
}
for _k, _t in TIPOS.items():
    _t["n"] = len(_t["ids"])
    _t["conjunto"] = frozenset(_t["ids"])
assert [TIPOS[k]["n"] for k in ("completo_78", "maiores_22", "menores_56", "numeradas_40", "figuras_16", "decanos_36")] == [78, 22, 56, 40, 16, 36]


def tipo_sugerido(n_imagens):
    """Dado o número de imagens de uma pasta de baralho, que tipo provável é (o doug confirma; o programa não decide sozinho)."""
    cand = []
    for k, t in TIPOS.items():
        if n_imagens == t["n"]:
            cand.append(k)
    if n_imagens in (23, 24, 25) :
        cand.append("maiores_22")      # costuma vir com verso/carta extra
    if n_imagens in (57, 58, 59):
        cand.append("menores_56")
    if 79 <= n_imagens <= 120:
        cand.append("completo_78")      # completo com verso, cartas em branco, cartas extras ou bônus (o doug confere)
    return list(dict.fromkeys(cand))


# ---------------------------------------------------------------- tabelas de correspondência
ELEMENTO_MAIOR = {"Fogo": "m20", "Água": "m12", "Ar": "m00", "Terra": "m21"}
MAIOR_ELEMENTO = {v: k for k, v in ELEMENTO_MAIOR.items()}
ELEMENTO_NAIPE = {v[1]: k for k, v in C.NAIPES.items()}                 # Fogo -> paus ...
PLANETA_MAIOR = {"Mercúrio": "m01", "Lua": "m02", "Vênus": "m03", "Júpiter": "m10", "Marte": "m16", "Sol": "m19", "Saturno": "m21"}
MAIOR_PLANETA = {v: k for k, v in PLANETA_MAIOR.items()}
DEC_IDS = []                                                             # (id da carta, índice do signo, nº do decanato, regente)
for _k, (_nome, _reg) in enumerate(C.DECANATOS):
    DEC_IDS.append((C.POR_NOME[_nome]["id"], _k // 3, _k % 3 + 1, _reg))
DEC_DA_CARTA = {i: (s, d, r) for i, s, d, r in DEC_IDS}
METODOS = {"numero": "Número (redução numerológica)", "astro": "Astrologia (Golden Dawn: decanato, signo, planeta)", "elemento": "Elemento (naipe ↔ elemento)"}


def _reduz_para_menor(n):
    """arcano nº n (1 a 21) -> posto de menor (1 a 14): 1 a 14 ficam; 15 a 21 reduzem pela soma dos dígitos até caber em 1..10 (19 fica 10)."""
    if n <= 14:
        return n
    while n > 10:
        n = sum(int(c) for c in str(n))
        if n == 10:
            break
    return n


def _menores_do_posto(v):
    return [f"{nk}_{v:02d}" for nk in C.NAIPES]


def _filtrar(ids, destino):
    cj = TIPOS[destino]["conjunto"]
    return [i for i in ids if i in cj]


def converter(cid, destino, metodo="numero"):
    """Converte UMA carta do banco para o baralho `destino`. Devolve {'origem','destino','metodo','resultado':[ids],'explicacao'}.
    Resultado com mais de uma carta = várias correspondentes (o doug escolhe pela pergunta); vazio = sem correspondente nesse tipo."""
    if cid not in C.POR_ID:
        raise ValueError("carta desconhecida: " + str(cid))
    if destino not in TIPOS:
        raise ValueError("tipo de baralho desconhecido: " + str(destino))
    if metodo not in METODOS:
        raise ValueError("método desconhecido: " + str(metodo))
    c = C.POR_ID[cid]
    nome = c["nome"]
    r = {"origem": cid, "origem_nome": nome, "destino": destino, "metodo": metodo}
    if cid in TIPOS[destino]["conjunto"]:
        r.update(resultado=[cid], explicacao=f"{nome} já faz parte do baralho '{TIPOS[destino]['nome']}': fica igual.", igual=True)
        return r
    r["igual"] = False
    maior_dest = destino == "maiores_22"
    if c["naipe"] != "maiores" and maior_dest:                              # menor -> maior
        v, nk, elem = c["valor"], c["naipe"], c["elemento"]
        if metodo == "numero":
            alvo = f"m{v:02d}"
            expl = f"Número {v} ({c['numero']}) → arcano {C.POR_ID[alvo]['numero']}: {C.POR_ID[alvo]['nome']}. (Ás=1, Valete=11, Cavaleiro=12, Rainha=13, Rei=14.)"
        elif metodo == "astro":
            if cid in DEC_DA_CARTA:
                s, d, reg = DEC_DA_CARTA[cid]
                alvo = C.MAIOR_DO_SIGNO[s]
                expl = f"{nome} é o {d}º decanato de {C.SIGNOS[s]} ({reg}) → arcano do signo: {C.POR_ID[alvo]['nome']}."
            else:
                alvo = ELEMENTO_MAIOR[elem]
                expl = f"{nome} não tem decanato (Ás ou figura): usa o elemento {elem} do naipe → {C.POR_ID[alvo]['nome']}."
        else:
            alvo = ELEMENTO_MAIOR[elem]
            expl = f"Naipe {SIGLAS[nk]} = {elem} → arcano do elemento: {C.POR_ID[alvo]['nome']}."
        r.update(resultado=[alvo], explicacao=expl)
        return r
    if c["naipe"] == "maiores":                                             # maior -> recortes de menores
        n = c["valor"]
        if metodo == "numero":
            if n == 0:
                res = _menores_do_posto(1)
                expl = "O Louco é o número 0, sem posto de menor: usa os Ases (o começo) dos 4 naipes."
            else:
                v = _reduz_para_menor(n)
                res = _menores_do_posto(v)
                expl = (f"Arcano {c['numero']} ({n})" + (f" reduz para {v}" if v != n else "") + f" → posto {C.POSTOS[v - 1]} dos 4 naipes.")
        elif metodo == "astro":
            if cid in C.MAIOR_DO_SIGNO:
                s = C.MAIOR_DO_SIGNO.index(cid)
                res = [i for i, si, d, rg in DEC_IDS if si == s]
                expl = f"{nome} é o arcano de {C.SIGNOS[s]} → os 3 decanatos de {C.SIGNOS[s]}: " + ", ".join(C.POR_ID[i]["nome"] for i in res) + "."
            elif cid in MAIOR_PLANETA:
                pl = MAIOR_PLANETA[cid]
                res = [i for i, si, d, rg in DEC_IDS if rg == pl]
                if cid == "m21":
                    res += [f"ouros_01"]
                expl = f"{nome} é o arcano de {pl} → os decanatos regidos por {pl}: " + ", ".join(C.POR_ID[i]["nome"] for i in res) + "."
            elif cid in MAIOR_ELEMENTO:
                el = MAIOR_ELEMENTO[cid]
                res = [f"{ELEMENTO_NAIPE[el]}_01"]
                expl = f"{nome} é o arcano do elemento {el} → o Ás desse elemento: {C.POR_ID[res[0]]['nome']}."
            else:
                res, expl = [], f"{nome} não tem correspondência astrológica própria no banco."
        else:
            el = MAIOR_ELEMENTO.get(cid)
            if el:
                nk = ELEMENTO_NAIPE[el]
                res = [i for i in _MENORES if C.POR_ID[i]["naipe"] == nk]
                expl = f"{nome} é o arcano do elemento {el} → todo o naipe de {SIGLAS[nk]} (14 cartas)."
            else:
                res, expl = [], f"{nome} não é arcano de elemento (só O Louco-Ar, O Enforcado-Água, O Julgamento-Fogo, O Mundo-Terra)."
        ok = _filtrar(res, destino)
        if res and not ok:
            expl += f" Nenhuma dessas existe no baralho '{TIPOS[destino]['nome']}'."
        r.update(resultado=ok, explicacao=expl)
        return r
    # menor -> outro recorte de menores que não contém a carta
    r.update(resultado=[], explicacao=f"{nome} não existe no baralho '{TIPOS[destino]['nome']}' (ele não tem essa posição ou essa figura).")
    return r


def converter_varias(cartas, destino, metodo="numero"):
    """converte as cartas de uma tiragem inteira (lista de ids); devolve a lista e as que ficaram sem correspondente."""
    saida = [converter(c, destino, metodo) for c in cartas]
    return {"conversoes": saida, "sem_correspondente": [s["origem"] for s in saida if not s["resultado"]]}


# ---------------------------------------------------------------- escolas: numeração e nomes
ESCOLAS = {"waite": "Waite (Rider-Waite-Smith, 1909): a do banco do programa", "marselha": "Marselha (tradicional francês)", "thoth": "Thoth (Crowley/Harris)"}
_MARS = {"m01": ("O Bateleiro (O Mago)", "I"), "m02": ("A Papisa", "II"), "m05": ("O Papa", "V"), "m06": ("O Enamorado", "VI"),
         "m08": ("A Força", "XI"), "m11": ("A Justiça", "VIII"), "m13": ("O Arcano sem nome (a Morte)", "XIII"), "m16": ("A Casa de Deus (a Torre)", "XVI"),
         "m00": ("O Louco", "sem número (ou XXII)")}
_THOTH = {"m08": ("Luxúria", "XI"), "m11": ("Ajuste", "VIII"), "m10": ("A Fortuna", "X"), "m14": ("Arte", "XIV"), "m20": ("O Éon", "XX"),
          "m21": ("O Universo", "XXI"), "m02": ("A Sacerdotisa", "II"), "m01": ("O Mago", "I")}
_NAIPES_THOTH = {"paus": "Bastões", "copas": "Taças", "espadas": "Espadas", "ouros": "Discos"}
_CORTE_THOTH = {"Valete": "Princesa", "Cavaleiro": "Príncipe", "Rainha": "Rainha", "Rei": "Cavaleiro"}


def nome_escola(cid, escola="waite"):
    if cid not in C.POR_ID:
        raise ValueError("carta desconhecida: " + str(cid))
    if escola not in ESCOLAS:
        raise ValueError("escola desconhecida: " + str(escola))
    c = C.POR_ID[cid]
    if c["naipe"] == "maiores":
        nome, num = c["nome"], c["numero"]
        tab = _MARS if escola == "marselha" else _THOTH if escola == "thoth" else {}
        if cid in tab:
            nome, num = tab[cid]
        return {"id": cid, "nome": nome, "numero": num, "escola": escola}
    nk = c["naipe"]
    posto = c["numero"]
    if escola == "thoth":
        naipe = _NAIPES_THOTH[nk]
        posto2 = _CORTE_THOTH.get(posto, posto)
        return {"id": cid, "nome": f"{posto2} de {naipe}" if c["valor"] > 1 else f"Ás de {naipe}", "numero": posto2, "escola": escola}
    return {"id": cid, "nome": c["nome"], "numero": posto, "escola": escola}


def converter_escola(cid, de="waite", para="marselha"):
    a, b = nome_escola(cid, de), nome_escola(cid, para)
    return {"carta": cid, "de": a, "para": b, "mudou": (a["nome"], a["numero"]) != (b["nome"], b["numero"])}


def diferencas_escolas(de="waite", para="marselha"):
    return [converter_escola(c["id"], de, para) for c in C.CARTAS if converter_escola(c["id"], de, para)["mudou"]]


# ---------------------------------------------------------------- letra hebraica dos 22 arcanos (Golden Dawn; é a tabela de "correspondências" do desenho)
# (letra, nome, valor). No Golden Dawn O Imperador é Heh e A Estrela é Tzaddi; A Força é Teth e A Justiça é Lamed.
HEBRAICA = {"m00": ("א", "Aleph", 1), "m01": ("ב", "Beth", 2), "m02": ("ג", "Gimel", 3), "m03": ("ד", "Daleth", 4), "m04": ("ה", "Heh", 5), "m05": ("ו", "Vav", 6),
            "m06": ("ז", "Zain", 7), "m07": ("ח", "Cheth", 8), "m08": ("ט", "Teth", 9), "m09": ("י", "Yod", 10), "m10": ("כ", "Kaph", 20), "m11": ("ל", "Lamed", 30),
            "m12": ("מ", "Mem", 40), "m13": ("נ", "Nun", 50), "m14": ("ס", "Samekh", 60), "m15": ("ע", "Ayin", 70), "m16": ("פ", "Peh", 80), "m17": ("צ", "Tzaddi", 90),
            "m18": ("ק", "Qoph", 100), "m19": ("ר", "Resh", 200), "m20": ("ש", "Shin", 300), "m21": ("ת", "Tav", 400)}


def correspondencias(cid):
    """tudo o que o programa sabe ligar a uma carta além do sentido: letra hebraica, nome nas 3 escolas e (menores) decanato/elemento"""
    out = {"escolas": {e: nome_escola(cid, e) for e in ESCOLAS}}
    if cid in HEBRAICA:
        l, n, v = HEBRAICA[cid]
        out["hebraica"] = {"letra": l, "nome": n, "valor": v}
    return out


# ---------------------------------------------------------------- tiragens específicas de cada tipo (sugestão do Claude)
# regras: lista com um naipe por posição (ou None = livre)
TIRAGENS_TIPO = {
    # só arcanos maiores
    "m_jornada7": {"nome": "Jornada em 7 passos (maiores)", "baralho": ["maiores_22"], "regras": None,
                   "posicoes": ["O chamado", "O obstáculo", "O mentor", "A prova", "A transformação", "O retorno", "O dom"]},
    "m_tres_mundos": {"nome": "Três mundos (maiores)", "baralho": ["maiores_22"], "regras": None,
                      "posicoes": ["Mundo material", "Mundo emocional", "Mundo espiritual"]},
    "m_cruz_destino": {"nome": "Cruz do destino (5 maiores)", "baralho": ["maiores_22"], "regras": None,
                       "posicoes": ["Passado", "Presente", "Futuro", "A lição", "O resultado"]},
    "m_arvore": {"nome": "Árvore (4 maiores)", "baralho": ["maiores_22"], "regras": None, "posicoes": ["Raiz", "Tronco", "Copa", "Fruto"]},
    # só menores
    "n_quatro_elementos": {"nome": "Quatro elementos (uma carta de cada naipe)", "baralho": ["menores_56", "numeradas_40", "completo_78"],
                           "regras": ["paus", "copas", "espadas", "ouros"], "posicoes": ["Paus · Fogo: a ação", "Copas · Água: a emoção", "Espadas · Ar: a mente", "Ouros · Terra: a matéria"]},
    "n_cruz_naipes": {"nome": "Cruz de naipes (5)", "baralho": ["menores_56", "numeradas_40", "completo_78"],
                      "regras": [None, "paus", "copas", "espadas", "ouros"], "posicoes": ["O centro", "Norte · Paus", "Leste · Copas", "Sul · Espadas", "Oeste · Ouros"]},
    "n_dia": {"nome": "Quatro momentos do dia (menores)", "baralho": ["menores_56"], "regras": None, "posicoes": ["Manhã", "Tarde", "Noite", "Madrugada"]},
    # recortes
    "f_quem_e_quem": {"nome": "Quem é quem (uma figura de cada naipe)", "baralho": ["figuras_16", "menores_56", "completo_78"],
                      "regras": ["paus", "copas", "espadas", "ouros"], "posicoes": ["Quem age (Paus)", "Quem sente (Copas)", "Quem pensa (Espadas)", "Quem sustenta (Ouros)"]},
    "z_tres_decanatos": {"nome": "Três decanatos (36 decanos)", "baralho": ["decanos_36"], "regras": None, "posicoes": ["1º decanato: o começo", "2º decanato: o meio", "3º decanato: o fim"]},
    "z_roda_12": {"nome": "Roda de 12 (decanos)", "baralho": ["decanos_36"], "regras": None, "posicoes": [f"Casa {i}" for i in range(1, 13)]},
    "d_linha_5": {"nome": "Linha do número (5 numerados)", "baralho": ["numeradas_40"], "regras": None, "posicoes": ["Origem", "Esforço", "Virada", "Colheita", "Fim"]},
}
for _k, _t in TIRAGENS_TIPO.items():
    _t["grupo"] = "por baralho (sugestão do Claude)"
    assert _t["regras"] is None or len(_t["regras"]) == len(_t["posicoes"])


def tiragens_do_tipo(tipo, tiragens_gerais):
    """quais tiragens servem para o baralho `tipo`: as gerais que cabem (n ≤ tamanho) e as específicas."""
    t = TIPOS[tipo]
    out = {k: {"nome": v["nome"], "n": len(v["posicoes"]), "especifica": False} for k, v in tiragens_gerais.items() if len(v["posicoes"]) <= t["n"] - 1}
    for k, v in TIRAGENS_TIPO.items():
        if tipo in v["baralho"]:
            out[k] = {"nome": v["nome"], "n": len(v["posicoes"]), "especifica": True}
    return out


def sortear_tipo(semente, tipo, n, invertidas=True, regras=None):
    """Puro e repetível (como o sortear original), mas só com as cartas do tipo de baralho e, se houver `regras`, com um naipe por posição."""
    if tipo not in TIPOS:
        raise ValueError("tipo de baralho desconhecido: " + str(tipo))
    pool = list(TIPOS[tipo]["ids"])
    if n > len(pool):
        raise ValueError(f"o baralho '{TIPOS[tipo]['nome']}' tem só {len(pool)} cartas")
    rng = random.Random(f"taro-v2|{tipo}|{int(semente)}")
    rng.shuffle(pool)
    escolhidas, usados = [None] * n, set()
    for i, rg in enumerate(regras or []):
        if rg:
            cand = [c for c in pool if c not in usados and C.POR_ID[c]["naipe"] == rg]
            if not cand:
                raise ValueError(f"o baralho '{TIPOS[tipo]['nome']}' não tem carta do naipe {rg} para a posição {i + 1}")
            escolhidas[i] = cand[0]
            usados.add(cand[0])
    resto = [c for c in pool if c not in usados]
    k = 0
    for i in range(n):
        if escolhidas[i] is None:
            escolhidas[i] = resto[k]
            k += 1
    inv = [rng.random() < 0.5 if invertidas else False for _ in escolhidas]
    sobra = resto[k:]
    fora = not sobra
    ctrl_id = sobra[0] if sobra else rng.choice([c for c in _TODAS if c not in set(escolhidas)])
    controle = {"id": ctrl_id, "invertida": rng.random() < 0.5 if invertidas else False, "ordem": rng.randrange(n + 1)}
    if fora:
        controle["fora_do_baralho"] = True        # o baralho todo foi usado na tiragem: a carta de controle vem do completo
    return [{"id": i, "invertida": v} for i, v in zip(escolhidas, inv)], controle
