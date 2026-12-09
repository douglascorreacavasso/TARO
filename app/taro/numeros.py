# -*- coding: utf-8 -*-
"""TARÔ · modo NUMÉRICO do dono (pedido do doug, 01/12/2026). Claude (infraestrutura).

O que é: uma leitura das cartas pelos NÚMEROS delas. O programa só DESCREVE (números da carta, reduções, naipe, elemento, sentido); ele não aponta
número nenhum. O doug escreve os números que ele lê ("meus números") e, depois, o conjunto correto. Com isso o programa monta uma base e mede, contra
o acaso, se o jeito dele de ler está melhorando.

Regras deste modo (a pedido do doug):
  • não aparece escrito: nenhum texto de tela, relatório ou documento público descreve a finalidade; a tela só diz «Números»;
  • só o perfil do dono (doug) usa; qualquer outro perfil recebe recusa do servidor, e a aba nem aparece para eles;
  • os dados ficam só em numeros.json, na pasta DADOS; nada vai para SAIDA nem para exportações;
  • medição honesta: acerto esperado pelo acaso (hipergeométrica exata), cauda exata da soma de todas as leituras (convolução), comparação com a leitura
    «crua» (só os números das cartas) e tendência só com dados suficientes. O programa não afirma melhora que os dados não mostram."""
import base64
import binascii
import datetime
import math
import os
import random
import secrets

from . import cartas as C
from . import fala as FA
from . import tipos_baralho as TB
from . import voz_local as VL

FAIXA = 60            # números de 1 a 60
TAM_CORRETO = 6       # tamanho do conjunto correto
MIN_ESCOLHA, MAX_ESCOLHA = 1, 30
MAX_ENTRADAS = 5000
MIN_PARA_Z = 10       # com menos leituras medidas não se diz "acima do acaso"
MIN_PARA_TENDENCIA = 40
LIMIAR_ACIMA = 0.01   # p exato ≤ 1% (mais rígido que 5%: o dono olha o placar várias vezes)
DONO = "doug"


def _red9(n):
    n = abs(int(n))
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n


def _red22(n):
    n = abs(int(n))
    while n > 22:
        n = sum(int(c) for c in str(n))
    return n


def info_carta(cid, invertida=False):
    """tudo o que o programa sabe dizer da carta em números e em sentido (nada de apontar número)"""
    c = C.POR_ID[cid]
    v = int(c["valor"])
    return {"id": cid, "nome": c["nome"], "invertida": bool(invertida), "valor": v, "numero": str(c["numero"]), "red9": _red9(v) if v else 0, "red22": _red22(v) if v else 0,
            "soma_digitos": sum(int(d) for d in str(v)), "naipe": c["naipe"], "elemento": c.get("elemento") or "", "sentido": C.sentido(c, bool(invertida))}


def resumo_conjunto(infos):
    """o que as cartas, juntas, dizem em números (somas e contagens); só descrição"""
    vals = [i["valor"] for i in infos]
    soma = sum(vals)
    naipes = {}
    for i in infos:
        naipes[i["naipe"]] = naipes.get(i["naipe"], 0) + 1
    return {"valores": vals, "soma": soma, "soma_red9": _red9(soma) if soma else 0, "soma_red22": _red22(soma) if soma else 0, "naipes": naipes,
            "invertidas": sum(1 for i in infos if i["invertida"]), "repetidos": sorted({v for v in vals if vals.count(v) > 1})}


def numeros_crus(infos):
    """leitura «crua» de comparação: só os números das próprias cartas, dentro da faixa (sem a leitura do dono)"""
    return sorted({i["valor"] for i in infos if 1 <= i["valor"] <= FAIXA})


# ------------------------------------------------------------------ validação
def _inteiros(lista, minimo, maximo, rotulo):
    if not isinstance(lista, (list, tuple)):
        raise ValueError(f"{rotulo}: mande uma lista de números")
    if len(lista) > 200:
        raise ValueError(f"{rotulo}: números demais")
    out = []
    for x in lista:
        if isinstance(x, bool):
            raise ValueError(f"{rotulo}: número inválido")
        try:
            if isinstance(x, float) and not x.is_integer():
                raise ValueError
            n = int(x) if not isinstance(x, str) else int(x.strip())
        except (ValueError, TypeError):
            raise ValueError(f"{rotulo}: «{str(x)[:12]}» não é número inteiro")
        if not 1 <= n <= FAIXA:
            raise ValueError(f"{rotulo}: {n} fora de 1 a {FAIXA}")
        out.append(n)
    if len(set(out)) != len(out):
        raise ValueError(f"{rotulo}: há número repetido")
    if not minimo <= len(out) <= maximo:
        raise ValueError(f"{rotulo}: precisa de {minimo} a {maximo} números" if minimo != maximo else f"{rotulo}: precisa de exatamente {minimo} números")
    return sorted(out)


# ------------------------------------------------------------------ estatística exata
def pmf_acertos(k, n_correto=TAM_CORRETO, faixa=FAIXA):
    """P(h acertos) quando se escolhe k números e o correto tem n_correto, tudo ao acaso (hipergeométrica exata)"""
    tot = math.comb(faixa, k)
    return [math.comb(n_correto, h) * math.comb(faixa - n_correto, k - h) / tot if 0 <= k - h <= faixa - n_correto else 0.0 for h in range(n_correto + 1)]


def esperado(k, n_correto=TAM_CORRETO, faixa=FAIXA):
    return k * n_correto / faixa


def variancia(k, n_correto=TAM_CORRETO, faixa=FAIXA):
    return k * (n_correto / faixa) * (1 - n_correto / faixa) * (faixa - k) / (faixa - 1)


def cauda_soma(ks, total):
    """P(soma dos acertos ≥ total) quando cada leitura i escolhe ks[i] números ao acaso (convolução exata das distribuições)"""
    dist = [1.0]
    for k in ks:
        p = pmf_acertos(k)
        novo = [0.0] * (len(dist) + len(p) - 1)
        for i, a in enumerate(dist):
            if a:
                for j, b in enumerate(p):
                    novo[i + j] += a * b
        dist = novo
    return min(1.0, sum(dist[total:])) if total < len(dist) else 0.0


def acertos(escolhidos, correto):
    return len(set(escolhidos) & set(correto))


def medir(entradas):
    """placar honesto da base: só entram leituras que já têm o correto"""
    med = [e for e in entradas if e.get("correto")]
    n = len(med)
    out = {"n_leituras": len(entradas), "n_medidas": n, "aguardando": len(entradas) - n}
    if not n:
        out.update(texto="Ainda sem leituras com o correto: nada para medir.", acima=False)
        return out

    def bloco(chave):
        itens = [(e[chave], e["correto"]) for e in med if e.get(chave)]
        if not itens:
            return None
        ks = [len(s) for s, _ in itens]
        hits = sum(acertos(s, c) for s, c in itens)
        esp = sum(esperado(k) for k in ks)
        var = sum(variancia(k) for k in ks)
        z = (hits - esp) / math.sqrt(var) if var > 0 else 0.0
        return {"n": len(itens), "acertos": hits, "esperado_acaso": round(esp, 2), "z": round(z, 2), "p_exato": round(cauda_soma(ks, hits), 5),
                "media_por_leitura": round(hits / len(itens), 3)}
    meus, crus = bloco("escolhidos"), bloco("crus")
    out.update(meus=meus, crus=crus)
    out["acima"] = bool(meus and meus["n"] >= MIN_PARA_Z and meus["p_exato"] <= LIMIAR_ACIMA and meus["acertos"] > meus["esperado_acaso"])
    # tendência: excesso sobre o acaso (acertos − esperado) na 1ª e na 2ª metade, na ordem em que foram medidas; só com dados suficientes
    seq = sorted((e for e in med if e.get("escolhidos")), key=lambda e: e.get("medido_em", ""))
    if len(seq) >= MIN_PARA_TENDENCIA:
        m = len(seq) // 2
        ex = lambda L: sum(acertos(e["escolhidos"], e["correto"]) - esperado(len(e["escolhidos"])) for e in L) / len(L)
        a, b = ex(seq[:m]), ex(seq[m:])
        out["tendencia"] = {"primeira_metade": round(a, 3), "segunda_metade": round(b, 3), "diferenca": round(b - a, 3),
                            "texto": ("melhor na segunda metade" if b - a > 0.05 else "pior na segunda metade" if b - a < -0.05 else "sem diferença clara") + " (diferença pequena pode ser acaso)"}
    else:
        out["tendencia"] = {"texto": f"ainda sem dados suficientes para falar em melhora (precisa de {MIN_PARA_TENDENCIA} leituras medidas)"}
    if meus is None:
        out["texto"] = "Sem leituras suas com o correto."
    elif n < MIN_PARA_Z:
        out["texto"] = f"{n} leitura(s) medida(s): ainda sem dados suficientes para dizer se passa do acaso (precisa de {MIN_PARA_Z})."
    elif out["acima"]:
        out["texto"] = f"Acima do acaso com folga (p exato {meus['p_exato']:.4f}). Continue medindo: olhar o placar toda hora também gera falsos alarmes."
    else:
        out["texto"] = f"No nível do acaso (p exato {meus['p_exato']:.3f}). Isso não diz que o jeito de ler não ajuda, só que os dados até aqui não mostram."
    return out


# ------------------------------------------------------------------ API (misturada no Taro)
class NumerosAPI:
    def _dono(self, pf):
        if pf != DONO:
            raise ValueError("Esta tela não está disponível neste perfil.")

    def _num_arq(self):
        d = self._ler_arq("numeros.json", {"entradas": []})
        if not isinstance(d, dict) or not isinstance(d.get("entradas"), list):
            d = {"entradas": []}
        return d

    def _num_achar(self, d, eid):
        e = next((x for x in d["entradas"] if x.get("id") == str(eid)), None)
        if e is None:
            raise ValueError("leitura não encontrada")
        return e

    @staticmethod
    def _num_publica(e):
        return {k: e.get(k) for k in ("id", "criado", "tipo_baralho", "semente", "cartas", "resumo", "escolhidos", "crus", "correto", "medido_em", "acertos", "acertos_crus", "esperado", "nota")}

    def num_nova(self, pf, d):
        """tira as cartas no programa (semente guardada) ou recebe as cartas que o doug tirou no baralho físico; devolve o que o programa sabe dizer, sem apontar números"""
        self._dono(pf)
        manual = d.get("cartas")
        if manual is not None:
            if not isinstance(manual, list) or not 1 <= len(manual) <= 20:
                raise ValueError("Informe de 1 a 20 cartas.")
            ids, inv = [], []
            for x in manual:
                cid = str((x or {}).get("id") if isinstance(x, dict) else x)
                if cid not in C.POR_ID:
                    raise ValueError("Carta desconhecida: " + cid[:20])
                ids.append(cid)
                inv.append(bool(x.get("invertida")) if isinstance(x, dict) else False)
            if len(set(ids)) != len(ids):
                raise ValueError("Carta repetida na mesma leitura.")
            tipo, semente = "manual", 0
        else:
            tipo = str(d.get("tipo_baralho") or "completo_78")
            try:
                n = int(d["quantidade"]) if "quantidade" in d and d["quantidade"] is not None else 3
            except (ValueError, TypeError):
                raise ValueError("Escolha de 1 a 20 cartas.")
            if tipo not in TB.TIPOS or not 1 <= n <= 20:
                raise ValueError("Escolha o baralho e de 1 a 20 cartas.")
            try:
                semente = int(d.get("semente")) if d.get("semente") not in (None, "") else secrets.randbelow(10 ** 9)
            except (ValueError, TypeError):
                raise ValueError("Semente inválida.")
            cs, _ = TB.sortear_tipo(semente, tipo, n, bool(d.get("invertidas", True)))
            ids, inv = [c["id"] for c in cs], [bool(c["invertida"]) for c in cs]
        infos = [info_carta(i, v) for i, v in zip(ids, inv)]
        with self.trava:
            dados = self._num_arq()
            if len(dados["entradas"]) >= MAX_ENTRADAS:
                raise ValueError("Base cheia.")
            e = {"id": "n" + secrets.token_hex(5), "criado": datetime.datetime.now().isoformat(timespec="seconds"), "tipo_baralho": tipo, "semente": semente,
                 "cartas": [{"id": i["id"], "invertida": i["invertida"]} for i in infos], "resumo": resumo_conjunto(infos), "crus": numeros_crus(infos), "escolhidos": None, "correto": None}
            dados["entradas"].append(e)
            self._gravar_arq("numeros.json", dados)
        return {"id": e["id"], "cartas": infos, "resumo": e["resumo"], "crus": e["crus"]}


    # ------------------------------------------------------------------ fala e clique (06/12): marcar as cartas uma a uma e interpretar ao dizer «calcular»
    def _voz(self):
        if not hasattr(self, "_transcritor"):
            self._transcritor = VL.Transcritor(os.path.join(self.dados, "_voz_tmp"))
        return self._transcritor

    def num_voz_estado(self, pf):
        self._dono(pf)
        ok, motivo = self._voz().disponivel()
        return {"disponivel": ok, "motivo": motivo, "modelo": self._voz().modelo}

    def num_falar(self, pf, d):
        """recebe a fala (áudio) ou o texto digitado, as cartas já marcadas, e devolve as cartas atualizadas;
        com «calcular» (e pelo menos uma carta) já cria a leitura e devolve o id para a tela abrir"""
        self._dono(pf)
        if not isinstance(d, dict):
            raise ValueError("Dados inválidos.")
        atuais = d.get("cartas") or []
        if not isinstance(atuais, list) or len(atuais) > 20:
            raise ValueError("Cartas inválidas.")
        limpas = []
        for c in atuais:
            cid = str((c or {}).get("id") if isinstance(c, dict) else "")
            if cid not in C.POR_ID:
                raise ValueError("Carta desconhecida: " + cid[:20])
            limpas.append({"id": cid, "invertida": bool(c.get("invertida"))})
        if len({c["id"] for c in limpas}) != len(limpas):
            raise ValueError("Carta repetida na leitura.")
        texto = d.get("texto")
        if texto is None:
            b64 = d.get("audio_b64")
            if not isinstance(b64, str) or len(b64) > 9 * 1024 * 1024:
                raise ValueError("Mande o texto ou o áudio.")
            try:
                bruto = base64.b64decode(b64, validate=True)
            except (binascii.Error, ValueError):
                raise ValueError("Áudio inválido.")
            texto = self._voz().transcrever(bruto, str(d.get("ext") or "webm"), d.get("modelo") if d.get("modelo") in ("base", "medium") else None)
        elif not isinstance(texto, str) or len(texto) > 600:
            raise ValueError("Texto inválido.")
        r = FA.interpretar(texto)
        cartas, calcular, avisos = FA.aplicar(limpas, r["itens"])
        out = {"texto": texto.strip(), "cartas": cartas, "calcular": bool(calcular and cartas), "avisos": avisos, "nao_entendi": r["nao_entendi"],
               "entendi": [i["id"] if i["tipo"] == "carta" else i["comando"] for i in r["itens"]]}
        if calcular and not cartas:
            out["avisos"].append("Marque pelo menos uma carta antes de calcular.")
        if out["calcular"]:
            out["leitura"] = self.num_nova(pf, {"cartas": cartas})["id"]
        return out

    def num_ver(self, pf, eid):
        self._dono(pf)
        e = self._num_achar(self._num_arq(), eid)
        return dict(self._num_publica(e), cartas_info=[info_carta(c["id"], c["invertida"]) for c in e["cartas"]])

    def num_escolher(self, pf, eid, numeros, nota=""):
        """grava «meus números» desta leitura (antes de saber o correto); pode ser corrigido até o correto ser informado"""
        self._dono(pf)
        nums = _inteiros(numeros, MIN_ESCOLHA, MAX_ESCOLHA, "Meus números")
        with self.trava:
            dados = self._num_arq()
            e = self._num_achar(dados, eid)
            if e.get("correto"):
                raise ValueError("Esta leitura já tem o correto: os números dela não mudam mais (é o que garante a medição justa).")
            e["escolhidos"] = nums
            e["nota"] = str(nota or "")[:300]
            e["escolhido_em"] = datetime.datetime.now().isoformat(timespec="seconds")
            self._gravar_arq("numeros.json", dados)
        return {"id": e["id"], "escolhidos": nums}

    def num_correto(self, pf, eid, numeros):
        """«o correto era isto»: fecha a leitura e mede; depois disso os números escolhidos ficam travados"""
        self._dono(pf)
        cor = _inteiros(numeros, TAM_CORRETO, TAM_CORRETO, "O correto")
        with self.trava:
            dados = self._num_arq()
            e = self._num_achar(dados, eid)
            if not e.get("escolhidos"):
                raise ValueError("Escreva primeiro os seus números desta leitura; o correto só entra depois (para a medição ser justa).")
            e["correto"] = cor
            e["medido_em"] = datetime.datetime.now().isoformat(timespec="seconds")
            e["acertos"] = acertos(e["escolhidos"], cor)
            e["acertos_crus"] = acertos(e["crus"], cor) if e.get("crus") else None
            e["esperado"] = round(esperado(len(e["escolhidos"])), 3)
            self._gravar_arq("numeros.json", dados)
        return {"id": e["id"], "acertos": e["acertos"], "acertos_crus": e["acertos_crus"], "esperado": e["esperado"], "k": len(e["escolhidos"])}

    def num_lista(self, pf):
        self._dono(pf)
        dados = self._num_arq()
        return {"entradas": [self._num_publica(e) for e in reversed(dados["entradas"])][:300], "placar": medir(dados["entradas"])}

    def num_remover(self, pf, eid, motivo=""):
        self._dono(pf)
        if not str(motivo or "").strip():
            raise ValueError("Escreva o motivo para remover (fica registrado).")
        with self.trava:
            dados = self._num_arq()
            e = self._num_achar(dados, eid)
            dados["entradas"] = [x for x in dados["entradas"] if x is not e]
            reg = self._ler_arq("numeros_removidos.json", {"removidos": []})
            reg["removidos"].append({"id": e["id"], "motivo": str(motivo)[:200], "quando": datetime.datetime.now().isoformat(timespec="seconds"), "tinha_correto": bool(e.get("correto"))})
            self._gravar_arq("numeros_removidos.json", reg)
            self._gravar_arq("numeros.json", dados)
        return {"ok": True}
