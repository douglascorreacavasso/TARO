# -*- coding: utf-8 -*-
"""TARÔ · EXERCÍCIOS de treino e melhoramento (pedido do doug, 22/11/2026). Claude (infraestrutura).

O doug pediu um sistema de treino "como exercício" para tudo o que o programa sabe: tipos de baralho, conversões entre eles,
escolas (Waite, Marselha, Thoth), sentidos (em pé, invertido, por área), posições das tiragens e o significado dos pulsos.
Como funciona:
  • cada pergunta tem 4 opções e UMA certa; a conta vem das mesmas tabelas do programa (tipos_baralho, cartas, acervo): nada é inventado na hora;
  • a pergunta é montada de uma semente (token): o programa não manda a resposta para a tela, e recalcula ao conferir;
  • MELHORAMENTO por caixas (método de Leitner): acertou, sobe de caixa e demora mais para voltar; errou, volta para a caixa 0 e volta logo;
    itens nunca vistos têm prioridade. Cada perfil tem as suas caixas;
  • PLACAR HONESTO: o acaso é 25% (4 opções). Para cada tipo mostra acertos, taxa, z contra o acaso, tempo médio e se os últimos 20 melhoraram
    ou pioraram em relação aos 20 anteriores. Sem dado suficiente, diz 'ainda sem dados suficientes' em vez de afirmar melhora;
  • o Visitante pode responder mas nada é gravado."""
import datetime
import hashlib
import json
import math
import random

from . import acervo as AC
from . import cartas as C
from . import tipos_baralho as TB

ACASO = 0.25
TIPOS_EX = {
    "conversao": "Converter uma carta entre baralhos (22, 56, 78 e recortes)",
    "escola": "Escolas: Waite, Marselha e Thoth",
    "baralho": "Tipos de baralho",
    "sentido": "Sentido da carta (em pé e invertida)",
    "area": "Sentido por área da vida",
    "tiragem": "Posições das tiragens",
    "pulso": "Pulsos e visualizações: o que cada um significa",
    "numero_carta": "Numerologia das cartas (reduzir e achar a carta da data)",
    "decanato": "Signo, decanato e as cartas do Sol",
    "acaso": "Acaso: esperado e chance sem repor",
    "ler_tiragem": "Ler uma tiragem inteira (posições, conjunto e síntese)",
}
_DECOYS_PULSO = ["sorte nos números", "a carta de controle", "uma pergunta sem resposta", "o cansaço de quem treina", "o fim do bloco de treino"]
_AREAS = ("amor", "trabalho", "dinheiro", "bem_estar", "espiritual")
_ROT_AREA = {"amor": "amor", "trabalho": "trabalho", "dinheiro": "dinheiro", "bem_estar": "bem-estar", "espiritual": "espiritual"}


def _rng(token):
    return random.Random(f"taro-ex|{token['t']}|{token['s']}")


def _opcoes(rng, correta, erradas, n=4):
    """4 opções sem repetir, na ordem sorteada pela semente; devolve (lista, índice da certa)"""
    erradas = [e for e in dict.fromkeys(erradas) if e != correta]
    rng.shuffle(erradas)
    ops = [correta] + erradas[: n - 1]
    rng.shuffle(ops)
    return ops, ops.index(correta)


def _nome_carta(cid):
    return C.POR_ID[cid]["nome"]


def _q_conversao(rng, tiragens, pulsos):
    for _ in range(200):
        dest = rng.choice(["maiores_22", "menores_56", "numeradas_40", "decanos_36", "figuras_16"])
        origem = rng.choice([c["id"] for c in C.CARTAS if c["id"] not in TB.TIPOS[dest]["conjunto"]])
        metodo = rng.choice(list(TB.METODOS))
        r = TB.converter(origem, dest, metodo)
        if len(r["resultado"]) == 1 and not r["igual"]:
            certa = _nome_carta(r["resultado"][0])
            erradas = [_nome_carta(c) for c in TB.TIPOS[dest]["ids"] if c != r["resultado"][0]]
            ops, i = _opcoes(rng, certa, rng.sample(erradas, min(12, len(erradas))))
            return {"enunciado": f"No baralho «{TB.TIPOS[dest]['nome']}», qual carta corresponde a «{_nome_carta(origem)}» pelo método «{TB.METODOS[metodo]}»?",
                    "opcoes": ops, "correta": i, "explicacao": r["explicacao"], "chave": f"conv|{origem}|{dest}|{metodo}", "carta": origem}
    raise ValueError("não consegui montar uma conversão de resposta única")


def _q_escola(rng, tiragens, pulsos):
    de, para = rng.choice([("waite", "marselha"), ("waite", "thoth"), ("marselha", "thoth"), ("marselha", "waite"), ("thoth", "waite")])
    difs = TB.diferencas_escolas(de, para)
    d = rng.choice(difs)
    certa = d["para"]["nome"] + " · " + d["para"]["numero"]
    erradas = [x["para"]["nome"] + " · " + x["para"]["numero"] for x in difs if x["carta"] != d["carta"]]
    erradas += [TB.nome_escola(c["id"], para)["nome"] + " · " + TB.nome_escola(c["id"], para)["numero"] for c in rng.sample(C.CARTAS, 6)]
    ops, i = _opcoes(rng, certa, erradas)
    return {"enunciado": f"A carta que na escola {de.capitalize()} é «{d['de']['nome']} · {d['de']['numero']}» aparece na escola {para.capitalize()} como:",
            "opcoes": ops, "correta": i, "explicacao": f"Waite, Marselha e Thoth trocam nomes e números em alguns arcanos (por exemplo Força e Justiça trocam de número). {d['de']['nome']} ({de}) = {certa} ({para}).",
            "chave": f"escola|{d['carta']}|{de}|{para}", "carta": d["carta"]}


def _q_baralho(rng, tiragens, pulsos):
    k = rng.choice(list(TB.TIPOS))
    t = TB.TIPOS[k]
    if rng.random() < 0.5:
        ops, i = _opcoes(rng, str(t["n"]), [str(x["n"]) for x in TB.TIPOS.values()] + ["54", "72", "24"])
        return {"enunciado": f"Quantas cartas tem o baralho «{t['nome']}»?", "opcoes": ops, "correta": i, "explicacao": t["descricao"], "chave": f"baralho|n|{k}", "carta": ""}
    ops, i = _opcoes(rng, t["nome"], [x["nome"] for x in TB.TIPOS.values()])
    return {"enunciado": f"Qual baralho é este? «{t['descricao']}»", "opcoes": ops, "correta": i, "explicacao": f"{t['nome']}: {t['n']} cartas.", "chave": f"baralho|nome|{k}", "carta": ""}


def _q_sentido(rng, tiragens, pulsos):
    c = rng.choice(C.CARTAS)
    inv = rng.random() < 0.5
    certa = C.sentido(c, inv)
    erradas = [C.sentido(x, inv) for x in rng.sample(C.CARTAS, 12) if x["id"] != c["id"]]
    ops, i = _opcoes(rng, certa, erradas)
    return {"enunciado": f"Quais palavras-chave descrevem «{c['nome']}» {'INVERTIDA' if inv else 'em pé'}?", "opcoes": ops, "correta": i,
            "explicacao": f"{c['nome']} {'invertida' if inv else 'em pé'}: {certa}.", "chave": f"sentido|{c['id']}|{int(inv)}", "carta": c["id"]}


def _q_area(rng, tiragens, pulsos):
    c = rng.choice(C.CARTAS)
    area = rng.choice(_AREAS)
    certa = AC.sentidos_area(c["id"])[area]
    erradas = [AC.sentidos_area(x["id"])[area] for x in rng.sample(C.CARTAS, 12) if x["id"] != c["id"]]
    ops, i = _opcoes(rng, certa, erradas)
    return {"enunciado": f"Na área «{_ROT_AREA[area]}», o que fala «{c['nome']}»?", "opcoes": ops, "correta": i,
            "explicacao": f"{c['nome']} em {_ROT_AREA[area]}: {certa}.", "chave": f"area|{c['id']}|{area}", "carta": c["id"]}


def _q_tiragem(rng, tiragens, pulsos):
    ks = sorted(k for k, t in tiragens.items() if len(t["posicoes"]) >= 4 and k != "do_dia")
    k = rng.choice(ks)
    t = tiragens[k]
    p = rng.randrange(len(t["posicoes"]))
    certa = t["posicoes"][p]
    erradas = [x for x in t["posicoes"] if x != certa]
    outros = [x for kk, tt in tiragens.items() if kk != k for x in tt["posicoes"] if x != certa]
    ops, i = _opcoes(rng, certa, erradas + rng.sample(outros, min(6, len(outros))) if len(erradas) < 3 else erradas)
    return {"enunciado": f"Na tiragem «{t['nome']}», o que representa a posição {p + 1}?", "opcoes": ops, "correta": i,
            "explicacao": f"{t['nome']}, posição {p + 1}: {certa}.", "chave": f"tiragem|{k}|{p}", "carta": ""}


def _q_pulso(rng, tiragens, pulsos):
    if len(pulsos) < 2:
        raise ValueError("preciso de pelo menos 2 pulsos")
    p = rng.choice(pulsos)
    certa = p["sentido"]
    ops, i = _opcoes(rng, certa, [x["sentido"] for x in pulsos] + _DECOYS_PULSO)
    return {"enunciado": f"Na mesa, o que significa o pulso «{p['nome']}» ({p['letra']})?", "opcoes": ops, "correta": i,
            "explicacao": f"Pulso {p['nome']}: {certa}.", "chave": f"pulso|{p['id']}", "carta": ""}


def _red22(n):
    while n > 22:
        n = sum(int(c) for c in str(n))
    return n


def _maior_por_valor(v):
    return C.POR_ID["m00" if v in (0, 22) else f"m{v:02d}"]


_MAIORES = [c for c in C.CARTAS if c["naipe"] == "maiores"]


def _q_numero_carta(rng, tiragens, pulsos):
    """aula T3: reduzir o número de uma carta (1 a 9) ou achar a carta da personalidade de uma data (até 22)"""
    if rng.random() < 0.4:
        c = rng.choice([x for x in C.CARTAS if x["valor"] >= 10])
        certa = sum(int(d) for d in str(c["valor"]))
        ops, i = _opcoes(rng, str(certa), [str(x) for x in range(1, 10)])
        return {"enunciado": f"Reduzindo os dígitos, qual o número de «{c['nome']}» (posto {c['valor']})?", "opcoes": ops, "correta": i,
                "explicacao": f"{c['valor']} → {' + '.join(str(c['valor']))} = {certa}.", "chave": f"numero_carta|red|{c['valor']}", "carta": c["id"]}
    ano, mes, dia = rng.randint(1950, 2025), rng.randint(1, 12), rng.randint(1, 28)
    soma = dia + mes + ano
    v = _red22(soma)
    carta = _maior_por_valor(v)
    ops, i = _opcoes(rng, carta["nome"], [x["nome"] for x in _MAIORES])
    passos = f"{dia} + {mes} + {ano} = {soma}" + (f" → soma dos dígitos até caber em 22 = {v}" if soma > 22 else "")
    return {"enunciado": f"Carta da personalidade de {dia:02d}/{mes:02d}/{ano} (dia + mês + ano, reduzido até 22)?", "opcoes": ops, "correta": i,
            "explicacao": f"{passos}: {carta['numero']} · {carta['nome']}.", "chave": f"numero_carta|data|{v}", "carta": carta["id"]}


def _q_decanato(rng, tiragens, pulsos):
    """aula T4: signo + grau do Sol -> decanato -> carta menor e arcano maior do signo"""
    s, g = rng.randrange(12), rng.randrange(30)
    dec = g // 10
    menor, reg = C.DECANATOS[s * 3 + dec]
    maior = C.POR_ID[C.MAIOR_DO_SIGNO[s]]
    if rng.random() < 0.5:
        ops, i = _opcoes(rng, menor, [d[0] for d in C.DECANATOS])
        return {"enunciado": f"O Sol está a {g}° de {C.SIGNOS[s]}. Qual a carta menor do decanato (Golden Dawn)?", "opcoes": ops, "correta": i,
                "explicacao": f"{g}° ÷ 10 = {g / 10:.1f} → {dec + 1}º decanato de {C.SIGNOS[s]} (nº {s * 3 + dec + 1} de 36): {menor}, regente {reg}.",
                "chave": f"decanato|menor|{s}|{dec}", "carta": ""}
    ops, i = _opcoes(rng, maior["nome"], [x["nome"] for x in _MAIORES])
    return {"enunciado": f"Qual o arcano maior do signo de {C.SIGNOS[s]} (Golden Dawn)?", "opcoes": ops, "correta": i,
            "explicacao": f"{C.SIGNOS[s]} → {maior['numero']} · {maior['nome']}.", "chave": f"decanato|maior|{s}", "carta": maior["id"]}


def _q_acaso(rng, tiragens, pulsos):
    """aula T8 e T6: o que se espera só por sorte, e a chance da próxima carta sem repor"""
    if rng.random() < 0.5:
        series = [("sim/não", 1, 2), ("naipe (4 opções)", 1, 4), ("arcano maior ou menor", 22, 78), ("uma carta exata entre as 78", 1, 78)]
        nome, a, b = rng.choice(series)
        n = rng.choice([20, 40, 60, 80, 100, 156])
        esperado = n * a / b
        fmt = lambda x: f"{x:.1f}".replace(".", ",")
        ops, i = _opcoes(rng, fmt(esperado), [fmt(n * a2 / b2) for _, a2, b2 in series] + [fmt(n / 2 + 3), fmt(esperado + 5), fmt(esperado * 2)])
        return {"enunciado": f"Série «{nome}»: em {n} tentativas, quantos acertos se esperam SÓ por sorte?", "opcoes": ops, "correta": i,
                "explicacao": f"esperado = N · p = {n} · {a}/{b} = {fmt(esperado)}.", "chave": f"acaso|esperado|{a}/{b}", "carta": ""}
    k = rng.randint(2, 12)
    m = rng.randint(0, min(k, 22))
    resta = 78 - k
    p = (22 - m) / resta
    fm = lambda x: f"{x * 100:.1f}%".replace(".", ",")
    ops, i = _opcoes(rng, fm(p), [fm((22 - m) / 78), fm(22 / resta), fm(m / k if k else 0), fm((22 - m + 1) / resta), fm((22 - m) / (resta + 1))])
    return {"enunciado": f"Saíram {k} cartas e {m} delas eram arcanos maiores (sem repor). Qual a chance de a próxima ser um arcano maior?", "opcoes": ops, "correta": i,
            "explicacao": f"restam {resta} cartas e {22 - m} maiores: {22 - m} ÷ {resta} = {fm(p)}.", "chave": f"acaso|semrepor|{k}", "carta": ""}


def _q_ler_tiragem(rng, tiragens, pulsos):
    """aula T9: uma tiragem completa na tela e uma pergunta de leitura (posição, conjunto, síntese). Tudo é contado a partir das cartas mostradas."""
    ks = sorted(k for k, t in tiragens.items() if 3 <= len(t["posicoes"]) <= 6 and k != "do_dia")
    for _ in range(80):
        k = rng.choice(ks)
        t = tiragens[k]
        n = len(t["posicoes"])
        ids = rng.sample([c["id"] for c in C.CARTAS], n)
        inv = [rng.random() < 0.35 for _ in ids]
        cs = [C.POR_ID[i] for i in ids]
        naipes = {}
        for c in cs:
            if c["naipe"] != "maiores":
                naipes[c["naipe"]] = naipes.get(c["naipe"], 0) + 1
        mx = max(naipes.values()) if naipes else 0
        lideres = [x for x, v in naipes.items() if v == mx]
        sub = rng.choice(["posicao", "maiores", "naipe", "sintese", "invertidas", "elemento"])
        if sub in ("naipe", "elemento") and len(lideres) != 1:
            continue
        mostra = "\n".join(f"{i + 1}. {t['posicoes'][i]}: {cs[i]['nome']}{' (invertida)' if inv[i] else ''}" for i in range(n))
        cab = f"Tiragem «{t['nome']}»:\n{mostra}\n"
        if sub == "posicao":
            p = rng.randrange(n)
            certa = cs[p]["nome"]
            ops, i = _opcoes(rng, certa, [c["nome"] for c in cs] + [c["nome"] for c in rng.sample(C.CARTAS, 6)])
            return {"enunciado": cab + f"Qual carta caiu na posição «{t['posicoes'][p]}»?", "opcoes": ops, "correta": i,
                    "explicacao": f"Posição {p + 1} ({t['posicoes'][p]}): {certa}.", "chave": "ler_tiragem|posicao", "carta": cs[p]["id"]}
        if sub == "maiores":
            m = sum(1 for c in cs if c["naipe"] == "maiores")
            ops, i = _opcoes(rng, str(m), [str(x) for x in range(0, n + 1)] + [str(n + 1)])
            return {"enunciado": cab + "Quantos arcanos maiores saíram?", "opcoes": ops, "correta": i,
                    "explicacao": f"Contando: {m} arcano(s) maior(es) de {n} cartas.", "chave": "ler_tiragem|maiores", "carta": ""}
        if sub == "invertidas":
            m = sum(inv)
            ops, i = _opcoes(rng, str(m), [str(x) for x in range(0, n + 1)] + [str(n + 1)])
            return {"enunciado": cab + "Quantas cartas estão invertidas?", "opcoes": ops, "correta": i,
                    "explicacao": f"Contando: {m} invertida(s).", "chave": "ler_tiragem|invertidas", "carta": ""}
        if sub == "naipe":
            nome = {"paus": "Paus", "copas": "Copas", "espadas": "Espadas", "ouros": "Ouros"}
            certa = nome[lideres[0]]
            ops, i = _opcoes(rng, certa, list(nome.values()))
            return {"enunciado": cab + "Qual naipe aparece mais (sem contar os arcanos maiores)?", "opcoes": ops, "correta": i,
                    "explicacao": f"{certa} aparece {mx} vez(es): {naipes}.", "chave": "ler_tiragem|naipe", "carta": ""}
        if sub == "elemento":
            el = {"paus": "Fogo", "copas": "Água", "espadas": "Ar", "ouros": "Terra"}
            certa = el[lideres[0]]
            ops, i = _opcoes(rng, certa, list(el.values()))
            return {"enunciado": cab + "Que elemento domina (pelos naipes, sem contar os arcanos maiores)? Paus = Fogo, Copas = Água, Espadas = Ar, Ouros = Terra.", "opcoes": ops, "correta": i,
                    "explicacao": f"{certa}: naipe {lideres[0]} aparece {mx} vez(es).", "chave": "ler_tiragem|elemento", "carta": ""}
        soma = sum(int(c["valor"]) for c in cs)
        v = soma
        while v > 22:
            v = sum(int(ch) for ch in str(v))
        carta = C.POR_ID["m00" if v in (0, 22) else f"m{v:02d}"]
        ops, i = _opcoes(rng, carta["nome"], [c["nome"] for c in C.CARTAS if c["naipe"] == "maiores"])
        return {"enunciado": cab + "Qual a carta-síntese (soma dos números das cartas, reduzida até 22)?", "opcoes": ops, "correta": i,
                "explicacao": f"{' + '.join(str(int(c['valor'])) for c in cs)} = {soma}" + (f" → {v}" if soma > 22 else "") + f": {carta['numero']} · {carta['nome']}.",
                "chave": "ler_tiragem|sintese", "carta": carta["id"]}
    raise ValueError("não consegui montar uma tiragem sem empate")


_FAB = {"conversao": _q_conversao, "escola": _q_escola, "baralho": _q_baralho, "sentido": _q_sentido, "area": _q_area, "tiragem": _q_tiragem, "pulso": _q_pulso, "numero_carta": _q_numero_carta, "decanato": _q_decanato, "acaso": _q_acaso, "ler_tiragem": _q_ler_tiragem}


def montar(token, tiragens, pulsos):
    """pergunta completa (inclui a resposta certa: uso interno) montada da semente do token"""
    if token.get("t") not in _FAB:
        raise ValueError("tipo de exercício desconhecido")
    q = _FAB[token["t"]](_rng(token), tiragens, pulsos)
    q["tipo"] = token["t"]
    return q


def publica(q, token):
    return {"token": token, "tipo": q["tipo"], "tipo_nome": TIPOS_EX[q["tipo"]], "enunciado": q["enunciado"], "opcoes": q["opcoes"], "chave": q["chave"]}


# ---------------------------------------------------------------- caixas (Leitner), placar, tendência
INTERVALO_CAIXA = [0, 1, 3, 7, 15]          # em respostas de outros itens antes de voltar (caixa 0 = logo)


def _peso(item):
    if not item:
        return 3.0                                   # nunca visto: prioridade
    return 1.0 / (1 + item["caixa"]) ** 2 * (1.5 if item["erros"] > item["acertos"] else 1.0)


def _z(acertos, n):
    if n < 10:
        return None
    return (acertos - n * ACASO) / math.sqrt(n * ACASO * (1 - ACASO))


def _tendencia(oks):
    if len(oks) < 40:
        return "ainda sem dados suficientes (preciso de 40 respostas deste tipo)"
    a, b = sum(oks[-20:]) / 20, sum(oks[-40:-20]) / 20
    if a - b >= 0.15:
        return f"melhorando: {a:.0%} nas últimas 20 contra {b:.0%} nas 20 anteriores"
    if b - a >= 0.15:
        return f"caindo: {a:.0%} nas últimas 20 contra {b:.0%} nas 20 anteriores"
    return f"estável: {a:.0%} contra {b:.0%}"


class ExerciciosAPI:
    """misturado no Taro: usa _ler_arq/_gravar_arq, trava, _perfil_ok, pulsos e _gep."""

    def _ex_arq(self):
        return self._ler_arq("exercicios.json", {"perfis": {}})

    def exercicio_tipos(self):
        return TIPOS_EX

    def exercicio_proximo(self, perfil, tipo=None, tiragens=None, semente=None):
        tiragens = tiragens or {}
        pulsos = self.pulsos()
        tipos = [tipo] if tipo else list(TIPOS_EX)
        if any(t not in _FAB for t in tipos):
            raise ValueError("tipo de exercício desconhecido")
        dados = self._ex_arq()
        itens = dados["perfis"].get(perfil, {}).get("itens", {})
        rng = random.Random(semente) if semente is not None else random.SystemRandom()
        cand = []
        for _ in range(40):
            tk = {"t": rng.choice(tipos), "s": rng.randrange(10 ** 9)}
            try:
                q = montar(tk, tiragens, pulsos)
            except ValueError:
                continue
            cand.append((_peso(itens.get(q["chave"])), tk, q))
        if not cand:
            raise ValueError("não consegui montar um exercício agora")
        tot = sum(w for w, _, _ in cand)
        x = rng.random() * tot
        for w, tk, q in cand:
            x -= w
            if x <= 0:
                break
        vis = itens.get(q["chave"])
        r = publica(q, tk)
        r["caixa"] = vis["caixa"] if vis else None
        return r

    def exercicio_responder(self, perfil, token, escolha, ms=0, tiragens=None):
        tiragens = tiragens or {}
        q = montar(token, tiragens, self.pulsos())
        try:
            escolha = int(escolha)
        except (TypeError, ValueError):
            raise ValueError("escolha inválida")
        if not 0 <= escolha < len(q["opcoes"]):
            raise ValueError("escolha fora das opções")
        ok = escolha == q["correta"]
        res = {"acertou": ok, "correta": q["correta"], "certa_texto": q["opcoes"][q["correta"]], "explicacao": q["explicacao"], "gravado": False}
        if perfil == "visitante":
            return res
        self._perfil_ok(perfil)
        with self.trava:
            dados = self._ex_arq()
            pf = dados["perfis"].setdefault(perfil, {"itens": {}, "hist": []})
            it = pf["itens"].setdefault(q["chave"], {"caixa": 0, "acertos": 0, "erros": 0, "ultimo": ""})
            if ok:
                it["acertos"] += 1
                it["caixa"] = min(4, it["caixa"] + 1)
            else:
                it["erros"] += 1
                it["caixa"] = 0
            it["ultimo"] = datetime.datetime.now().isoformat(timespec="seconds")
            pf["hist"].append({"q": it["ultimo"], "tipo": q["tipo"], "chave": q["chave"], "ok": ok, "ms": max(0, min(int(ms or 0), 600000))})
            pf["hist"] = pf["hist"][-3000:]
            self._gravar_arq("exercicios.json", dados)
        r = self._gep({"acao": "episodio", "origem": "uso_programa", "entrada": f"exercicio {q['tipo']} {q['chave']}",
                       "nos": [{"nome": f"exercicio_{q['tipo']}", "texto": TIPOS_EX[q["tipo"]], "tipo": "procedimento", "camada": "exercicios"}]
                       + ([{"nome": q["carta"], "texto": _nome_carta(q["carta"]), "camada": "cartas"}] if q.get("carta") else [])})
        if r and r.get("episodio"):
            self._gep({"acao": "feedback", "episodio": r["episodio"], "nota": 1.0 if ok else 0.0, "texto": "exercício", "origem": "uso_programa"})
        res["gravado"] = True
        res["caixa"] = it["caixa"]
        return res

    def exercicio_placar(self, perfil):
        pf = self._ex_arq()["perfis"].get(perfil, {"itens": {}, "hist": []})
        por = {}
        for h in pf["hist"]:
            d = por.setdefault(h["tipo"], {"oks": [], "ms": []})
            d["oks"].append(1 if h["ok"] else 0)
            if h["ms"]:
                d["ms"].append(h["ms"])
        out = []
        for t, nome in TIPOS_EX.items():
            d = por.get(t, {"oks": [], "ms": []})
            n, a = len(d["oks"]), sum(d["oks"])
            z = _z(a, n)
            out.append({"tipo": t, "nome": nome, "n": n, "acertos": a, "taxa": round(a / n, 3) if n else None, "acaso": ACASO, "z": round(z, 2) if z is not None else None,
                        "acima_do_acaso": (z is not None and z >= 1.64), "tempo_medio_s": round(sum(d["ms"]) / len(d["ms"]) / 1000, 1) if d["ms"] else None,
                        "tendencia": _tendencia(d["oks"])})
        caixas = [0] * 5
        for it in pf["itens"].values():
            caixas[it["caixa"]] += 1
        revisar = sorted((k for k, it in pf["itens"].items() if it["caixa"] == 0 and it["erros"] > 0), key=lambda k: -pf["itens"][k]["erros"])[:10]
        return {"por_tipo": out, "total": len(pf["hist"]), "caixas": caixas, "itens_vistos": len(pf["itens"]), "para_revisar": revisar,
                "aviso": "Acaso = 25% (4 opções). 'Acima do acaso' só aparece com pelo menos 10 respostas e z ≥ 1,64."}
