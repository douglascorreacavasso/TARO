# -*- coding: utf-8 -*-
"""TARÔ · ponte com o ASTRAL (projeto 28). SÓ LEITURA: usa o motor de efemérides e a tabela Golden Dawn do ASTRAL
(astral/efemerides.py e astral/tradicoes.py) para achar a posição do Sol no nascimento e as cartas do signo e do decanato.
Não grava nada no ASTRAL. Se o ASTRAL não estiver no lugar, usa a conta própria do Sol (Meeus, precisão de ~0,01°)
e a mesma tabela de decanatos (cartas.DECANATOS). Claude, 20/11/2026."""
import datetime
import math
import os
import sys

from . import cartas as C

ASTRAL_PASTA = os.environ.get("TARO_ASTRAL_PASTA", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "ASTRAL", "PROGRAMA_V1")))
_E = _T = None
ERRO_ASTRAL = ""
try:
    if os.path.isdir(os.path.join(ASTRAL_PASTA, "astral")):
        if ASTRAL_PASTA not in sys.path:
            sys.path.append(ASTRAL_PASTA)        # no fim da lista: nada do ASTRAL toma o lugar de módulo do TARÔ
        _antes = sys.dont_write_bytecode
        sys.dont_write_bytecode = True           # só leitura: não deixa nem __pycache__ na pasta do ASTRAL
        try:
            from astral import efemerides as _E  # noqa: E402
            from astral import tradicoes as _T   # noqa: E402
        finally:
            sys.dont_write_bytecode = _antes
    else:
        ERRO_ASTRAL = "pasta do ASTRAL não encontrada: " + ASTRAL_PASTA
except Exception as e:                           # o tarô funciona sem o ASTRAL
    _E = _T = None
    ERRO_ASTRAL = f"{type(e).__name__}: {e}"


def astral_ligado():
    return _E is not None and _T is not None


def _sol_proprio(jd):
    T = (jd - 2451545.0) / 36525.0
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = math.radians(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    Cc = (1.914602 - 0.004817 * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
    om = math.radians(125.04 - 1934.136 * T)
    return (L0 + Cc - 0.00569 - 0.00478 * math.sin(om)) % 360.0


def _jd(ano, mes, dia, hora_ut):
    y, m = ano, mes
    if m <= 2:
        y, m = y - 1, m + 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + dia + b - 1524.5 + hora_ut / 24.0


def lon_sol(data_iso, hora="", fuso=-3.0):
    """data 'AAAA-MM-DD', hora 'HH:MM' (opcional; sem hora usa meio-dia). Fuso padrão: Brasília (-3)."""
    d = datetime.date.fromisoformat(str(data_iso))
    if hora:
        hh, mm = (int(x) for x in str(hora).split(":")[:2])
        h_local = hh + mm / 60
    else:
        h_local = 12.0
    jd = _jd(d.year, d.month, d.day, h_local - fuso)
    if astral_ligado():
        return _E.posicoes(jd)["sol"][0], "ASTRAL"
    return _sol_proprio(jd), "conta própria"


def cartas_do_sol(data_iso, hora=""):
    lon, fonte = lon_sol(data_iso, hora)
    s = int(lon // 30)
    dec = int((lon % 30) // 10)
    menor_nome, regente = C.DECANATOS[s * 3 + dec]
    maior = C.POR_ID[C.MAIOR_DO_SIGNO[s]]
    menor = C.POR_NOME[menor_nome]
    if astral_ligado():                       # confere com a tabela do ASTRAL (as duas devem bater)
        a = _T.carta_de(lon)
        if a["menor"] != menor_nome or not a["maior"].startswith(maior["nome"]):
            raise RuntimeError(f"tabela do TARÔ e do ASTRAL não batem: {a} x {maior['nome']}/{menor_nome}")
    grau = lon % 30
    perto = min(grau, 30 - grau) < 0.5 or min(abs(grau - 10), abs(grau - 20)) < 0.5
    aviso = ""
    if perto and not hora:
        aviso = "O Sol estava perto da troca de signo ou de decanato nesse dia; com a hora de nascimento o resultado fica certo."
    return {"lon": round(lon, 3), "signo": C.SIGNOS[s], "grau": f"{int(grau)}°{int((grau % 1) * 60):02d}'", "decanato": dec + 1,
            "regente": regente, "maior": maior["id"], "menor": menor["id"], "fonte": fonte, "aviso": aviso}
