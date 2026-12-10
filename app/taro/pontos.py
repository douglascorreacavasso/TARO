# -*- coding: utf-8 -*-
"""TARÔ · Pontuação estilo jogo (feedback do doug, 02/12/2026). Claude.

Não mexe no medidor: o placar contra o acaso continua igual. Os pontos são uma camada de jogo por cima:
- acerto vale mais quando o acaso é menor (PONTOS_BASE × raiz(1/acaso)): sim/não 14, naipe 20, dado 24, Zener 22, Zener 2.0 24, arcano 47, carta 88;
- sequência de acertos multiplica (combo), até COMBO_MAX; errar zera a sequência mas nunca tira pontos;
- bloco completo dá bônus; bloco acima da faixa do acaso dá bônus grande;
- exercício certo, leitura guardada e leitura selada também somam pouco;
- nível = 1 + raiz(xp / XP_POR_NIVEL); medalhas por marcos.
Um arquivo por perfil em DADOS (pontos_<perfil>.json). Visitante não ganha pontos (nada é gravado)."""
import datetime
import json
import math
import os
import re
import threading

PONTOS_BASE = 10
COMBO_PASSO = 0.25
COMBO_MAX = 3.0
BONUS_BLOCO = 20
BONUS_ACIMA_DO_ACASO = 100
PONTOS_EXERCICIO = 3
PONTOS_LEITURA = 5
PONTOS_SELADA = 8
PONTOS_PARTICIPAR = 1
XP_POR_NIVEL = 50
HISTORICO_MAX = 60

TITULOS = ["Aprendiz", "Iniciado", "Leitor", "Intérprete", "Vidente", "Oráculo", "Mestre do Arcano", "Guardião das Estrelas"]
MEDALHAS = {
    "primeiro_acerto": "Primeiro acerto",
    "combo_3": "Três seguidas",
    "combo_5": "Cinco seguidas",
    "combo_10": "Dez seguidas",
    "primeiro_bloco": "Primeiro bloco completo",
    "acima_acaso": "Acima do acaso num bloco",
    "zener": "Treinou com Zener",
    "zener2": "Treinou com Zener 2.0",
    "dado": "Treinou com o dado",
    "cem_tentativas": "100 tentativas",
    "leitor": "10 leituras guardadas",
}

_trava = threading.Lock()


def _arq(pasta, perfil):
    nome = re.sub(r"[^a-z0-9_]", "_", str(perfil).lower())[:40] or "doug"
    return os.path.join(pasta, f"pontos_{nome}.json")


def _vazio():
    return {"xp": 0, "combo": 0, "melhor_combo": 0, "tentativas": 0, "acertos": 0, "blocos": 0, "leituras": 0,
            "medalhas": {}, "historico": []}


def ler(pasta, perfil):
    try:
        with open(_arq(pasta, perfil), encoding="utf-8") as f:
            d = json.load(f)
        base = _vazio()
        base.update(d)
        return base
    except (OSError, ValueError):
        return _vazio()


def _gravar(pasta, perfil, d):
    os.makedirs(pasta, exist_ok=True)
    cam = _arq(pasta, perfil)
    tmp = cam + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, cam)


def nivel(xp):
    return 1 + int(math.sqrt(max(0, xp) / XP_POR_NIVEL))


def xp_do_nivel(n):
    return XP_POR_NIVEL * (n - 1) ** 2


def pontos_do_acerto(acaso):
    acaso = min(1.0, max(1 / 1000, float(acaso or 0.5)))
    return int(round(PONTOS_BASE * math.sqrt(1 / acaso)))


def resumo(d):
    n = nivel(d["xp"])
    ini, fim = xp_do_nivel(n), xp_do_nivel(n + 1)
    return {"xp": d["xp"], "nivel": n, "titulo": TITULOS[min(len(TITULOS) - 1, n - 1)], "combo": d["combo"],
            "melhor_combo": d["melhor_combo"], "tentativas": d["tentativas"], "acertos": d["acertos"], "blocos": d["blocos"],
            "leituras": d["leituras"], "falta": fim - d["xp"], "progresso": round((d["xp"] - ini) / max(1, fim - ini), 3),
            "medalhas": [{"id": k, "nome": MEDALHAS.get(k, k), "quando": v} for k, v in d["medalhas"].items()],
            "historico": d["historico"][-15:][::-1]}


def _medalha(d, chave, novas):
    if chave not in d["medalhas"]:
        d["medalhas"][chave] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        novas.append(MEDALHAS.get(chave, chave))


def registrar(pasta, perfil, evento, dados):
    """evento: tentativa | bloco | exercicio | leitura | selada. Devolve o que ganhou (para a tela comemorar)."""
    if perfil == "visitante":
        return None
    with _trava:
        d = ler(pasta, perfil)
        antes = nivel(d["xp"])
        ganho, novas, texto = 0, [], ""
        if evento == "tentativa":
            d["tentativas"] += 1
            if dados.get("tipo") in ("zener", "zener2", "dado"):
                _medalha(d, dados["tipo"], novas)
            if dados.get("acertou"):
                d["acertos"] += 1
                d["combo"] += 1
                d["melhor_combo"] = max(d["melhor_combo"], d["combo"])
                mult = min(COMBO_MAX, 1 + COMBO_PASSO * (d["combo"] - 1))
                ganho = int(round(pontos_do_acerto(dados.get("acaso")) * mult))
                texto = f"Acerto! +{ganho}" + (f" (sequência {d['combo']}, ×{mult:.2f})" if d["combo"] > 1 else "")
                _medalha(d, "primeiro_acerto", novas)
                for k in (3, 5, 10):
                    if d["combo"] >= k:
                        _medalha(d, f"combo_{k}", novas)
            else:
                d["combo"] = 0
                ganho = PONTOS_PARTICIPAR
                texto = f"Errou: a sequência recomeça. +{ganho} por treinar"
            if d["tentativas"] >= 100:
                _medalha(d, "cem_tentativas", novas)
        elif evento == "bloco":
            if dados.get("estado") == "completo":
                d["blocos"] += 1
                ganho = BONUS_BLOCO
                texto = f"Bloco completo: +{BONUS_BLOCO}"
                _medalha(d, "primeiro_bloco", novas)
                fx = dados.get("faixa95") or [0, 0]
                if dados.get("acertos", 0) > fx[1]:
                    ganho += BONUS_ACIMA_DO_ACASO
                    texto += f" · acima da faixa do acaso: +{BONUS_ACIMA_DO_ACASO}"
                    _medalha(d, "acima_acaso", novas)
        elif evento == "exercicio":
            if dados.get("acertou"):
                ganho = PONTOS_EXERCICIO
                texto = f"Exercício certo: +{ganho}"
        elif evento in ("leitura", "selada"):
            d["leituras"] += 1
            ganho = PONTOS_SELADA if evento == "selada" else PONTOS_LEITURA
            texto = ("Leitura selada" if evento == "selada" else "Leitura guardada") + f": +{ganho}"
            if d["leituras"] >= 10:
                _medalha(d, "leitor", novas)
        else:
            raise ValueError("evento de pontos desconhecido")
        d["xp"] += ganho
        if ganho or novas:
            d["historico"].append({"quando": datetime.datetime.now().strftime("%d/%m %H:%M"), "ganho": ganho, "texto": texto})
            d["historico"] = d["historico"][-HISTORICO_MAX:]
        _gravar(pasta, perfil, d)
        depois = nivel(d["xp"])
        return {"ganho": ganho, "texto": texto, "medalhas_novas": novas, "subiu": depois > antes, **resumo(d)}
