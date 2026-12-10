# -*- coding: utf-8 -*-
"""TARÔ · desenho PRÓPRIO das cartas em SVG (formas simples feitas aqui, sem imagem de baralho de terceiros).
Claude, 20/11/2026. Paleta suave (pastel), como pede a regra de conforto visual do doug.
Se um dia o doug quiser as imagens do Rider-Waite-Smith de 1909 (domínio público), entram como opção à parte."""
from xml.sax.saxutils import escape

from . import cartas as C

FUNDO = {"maiores": ("#efe3f7", "#d7c4ea"), "paus": ("#fbe9d6", "#f0cfaa"), "copas": ("#e4eff8", "#c3d9ec"),
         "espadas": ("#eceef4", "#cdd3e0"), "ouros": ("#f3f3dc", "#dde3b4")}
TINTA = {"maiores": "#5b3f7a", "paus": "#8a4b1f", "copas": "#2f5d85", "espadas": "#4a5168", "ouros": "#5f6b22"}
GLIFO = {"Áries": "♈", "Touro": "♉", "Gêmeos": "♊", "Câncer": "♋", "Leão": "♌", "Virgem": "♍", "Libra": "♎", "Escorpião": "♏",
         "Sagitário": "♐", "Capricórnio": "♑", "Aquário": "♒", "Peixes": "♓", "Sol": "☉", "Lua": "☽", "Mercúrio": "☿",
         "Vênus": "♀", "Marte": "♂", "Júpiter": "♃", "Saturno": "♄", "Ar (elemento)": "△", "Água (elemento)": "▽", "Fogo (elemento)": "△"}


def _simbolo(naipe, x, y, s, cor):
    """um símbolo do naipe centrado em (x, y), tamanho s (≈ altura)."""
    h = s / 2
    if naipe == "paus":      # bastão com folhas
        return (f'<g fill="{cor}"><rect x="{x - s * .06:.1f}" y="{y - h:.1f}" width="{s * .12:.1f}" height="{s:.1f}" rx="{s * .05:.1f}"/>'
                f'<ellipse cx="{x + s * .16:.1f}" cy="{y - h * .45:.1f}" rx="{s * .12:.1f}" ry="{s * .06:.1f}" opacity=".8"/>'
                f'<ellipse cx="{x - s * .16:.1f}" cy="{y - h * .05:.1f}" rx="{s * .12:.1f}" ry="{s * .06:.1f}" opacity=".8"/></g>')
    if naipe == "copas":     # taça
        return (f'<g fill="{cor}"><path d="M{x - h * .8:.1f},{y - h:.1f} h{s * .8:.1f} q0,{s * .55:.1f} -{s * .4:.1f},{s * .55:.1f} '
                f'q-{s * .4:.1f},0 -{s * .4:.1f},-{s * .55:.1f}z"/><rect x="{x - s * .05:.1f}" y="{y + s * .05:.1f}" width="{s * .1:.1f}" height="{s * .3:.1f}"/>'
                f'<rect x="{x - s * .25:.1f}" y="{y + s * .35:.1f}" width="{s * .5:.1f}" height="{s * .1:.1f}" rx="{s * .04:.1f}"/></g>')
    if naipe == "espadas":   # espada
        return (f'<g fill="{cor}"><polygon points="{x:.1f},{y - h:.1f} {x + s * .08:.1f},{y + s * .15:.1f} {x - s * .08:.1f},{y + s * .15:.1f}"/>'
                f'<rect x="{x - s * .28:.1f}" y="{y + s * .15:.1f}" width="{s * .56:.1f}" height="{s * .08:.1f}" rx="{s * .03:.1f}"/>'
                f'<rect x="{x - s * .05:.1f}" y="{y + s * .23:.1f}" width="{s * .1:.1f}" height="{s * .25:.1f}"/></g>')
    if naipe == "ouros":     # moeda com estrela de 5 pontas
        import math
        pts = []
        for k in range(10):
            r = h * (.62 if k % 2 == 0 else .25)
            a = math.radians(-90 + k * 36)
            pts.append(f"{x + r * math.cos(a):.1f},{y + r * math.sin(a):.1f}")
        return (f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="{h * .9:.1f}" fill="none" stroke="{cor}" stroke-width="{max(1.2, s * .06):.1f}"/>'
                f'<polygon points="{" ".join(pts)}" fill="{cor}"/></g>')
    return ""


def _pips(naipe, n, cor):
    """n símbolos distribuídos no meio da carta (2 a 10)."""
    linhas = {2: [1, 1], 3: [1, 1, 1], 4: [2, 2], 5: [2, 1, 2], 6: [2, 2, 2], 7: [2, 3, 2], 8: [3, 2, 3], 9: [3, 3, 3], 10: [3, 2, 2, 3]}[n]
    out, topo, baixo = [], 50, 150
    passo = (baixo - topo) / len(linhas)
    for i, q in enumerate(linhas):
        y = topo + passo * (i + .5)
        for j in range(q):
            x = 60 + (j - (q - 1) / 2) * 30
            out.append(_simbolo(naipe, x, y, 24, cor))
    return "".join(out)


def _quebrar(nome, largura=14):
    pal, linhas, atual = nome.split(), [], ""
    for p in pal:
        if len(atual) + len(p) + 1 > largura and atual:
            linhas.append(atual)
            atual = p
        else:
            atual = (atual + " " + p).strip()
    linhas.append(atual)
    return linhas[:2]


def svg_carta(carta_id, largura=120):
    c = C.POR_ID[carta_id]
    f1, f2 = FUNDO[c["naipe"]]
    cor = TINTA[c["naipe"]]
    corpo = ""
    if c["naipe"] == "maiores":
        glifo = GLIFO.get(c["astro"], "✦")
        corpo = (f'<circle cx="60" cy="92" r="34" fill="none" stroke="{cor}" stroke-width="2" opacity=".55"/>'
                 f'<text x="60" y="104" text-anchor="middle" font-size="34" fill="{cor}" font-family="Segoe UI Symbol,serif">{escape(glifo)}</text>'
                 f'<text x="60" y="146" text-anchor="middle" font-size="11" fill="{cor}" opacity=".85" font-family="Constantia,Georgia,serif">{escape(c["astro"].replace(" (elemento)", ""))}</text>')
    elif c["valor"] == 1:
        corpo = _simbolo(c["naipe"], 60, 96, 70, cor)
    elif c["valor"] <= 10:
        corpo = _pips(c["naipe"], c["valor"], cor)
    else:
        letra = {11: "V", 12: "C", 13: "R", 14: "K"}[c["valor"]]
        corpo = (_simbolo(c["naipe"], 60, 84, 50, cor)
                 + f'<text x="60" y="146" text-anchor="middle" font-size="22" fill="{cor}" font-family="Constantia,Georgia,serif">{letra}</text>')
    nome = "".join(f'<text x="60" y="{176 + i * 13}" text-anchor="middle" font-size="11.5" fill="#3b2a4a" font-family="Constantia,Georgia,serif">{escape(l)}</text>'
                   for i, l in enumerate(_quebrar(c["nome"])))
    altura = round(largura * 200 / 120)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 200" width="{largura}" height="{altura}" role="img" aria-label="{escape(c["nome"])}">'
            # sem <defs>/gradiente: a mesma carta aparece várias vezes na tela e id repetido some em aba escondida
            f'<rect x="2" y="2" width="116" height="196" rx="10" fill="{f1}" stroke="#c9a85a" stroke-width="2"/>'
            f'<path d="M2,120 H118 V188 a10,10 0 0 1 -10,10 H12 a10,10 0 0 1 -10,-10 Z" fill="{f2}" opacity=".75"/>'
            f'<rect x="7" y="7" width="106" height="186" rx="7" fill="none" stroke="#c9a85a" stroke-width=".8" opacity=".7"/>'
            f'<text x="60" y="27" text-anchor="middle" font-size="15" fill="{cor}" font-family="Constantia,Georgia,serif">{escape(c["numero"])}</text>'
            f'{corpo}{nome}</svg>')


def svg_verso(largura=120):
    altura = round(largura * 200 / 120)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 200" width="{largura}" height="{altura}">'
            '<rect x="2" y="2" width="116" height="196" rx="10" fill="#6d5a86" stroke="#c9a85a" stroke-width="2"/>'
            '<rect x="10" y="10" width="100" height="180" rx="6" fill="none" stroke="#e8d7a8" stroke-width="1" opacity=".7"/>'
            '<circle cx="60" cy="100" r="26" fill="none" stroke="#e8d7a8" stroke-width="1.5"/>'
            '<text x="60" y="110" text-anchor="middle" font-size="26" fill="#e8d7a8" font-family="Segoe UI Symbol,serif">✦</text></svg>')
