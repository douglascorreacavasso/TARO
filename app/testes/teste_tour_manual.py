# -*- coding: utf-8 -*-
"""Testes do PASSO A PASSO (balões) e do MANUAL do TARÔ (01/12/2026; padrão novo do doug para todos os programas). Uso: python testes\\teste_tour_manual.py"""
import hashlib
import os
import re
import sys
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
COMUM = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', 'TOUR_GUIADO', 'tour.js'))
MANUAL = os.path.abspath(os.path.join(PROG, '..', 'MANUAL_TARO.docx'))
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

RESULT = []


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def ler(rel):
    return open(os.path.join(PROG, rel), encoding='utf-8').read()


@teste
def t01_motor_igual_ao_comum_e_ligado_na_pagina():
    h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    assert h(COMUM) == h(os.path.join(PROG, 'web', 'tour.js')), 'web\\tour.js difere da peça comum'
    html = ler('web/index.html')
    assert html.index('tour.js') < html.index('tour_taro.js') and 'data-tour="principal"' in html
    js = ler('web/tour_taro.js')
    assert 'Tour.registrar' in js and 'abrirAba' in js


@teste
def t02_passos_completos_e_texto_de_instrucao():
    js = ler('web/tour_taro.js')
    passos = re.findall(r"\{ alvo: '([^']+)', titulo: '([^']+)', texto: '((?:[^'\\]|\\.)*)'", js)
    assert len(passos) >= 18, len(passos)
    for alvo, tit, txt in passos:
        assert len(txt) >= 40 and len(tit) >= 8, (tit, txt)
    # cobre as telas principais
    junto = ' '.join(a for a, _, _ in passos) + ' ' + ' '.join(t for _, t, _ in passos)
    for chave in ('#bPerfil', '#mDig', '#tComeca', '#fTirSel', '#bTirar', '#cvOk', '#exTipo', '#bolinhas', 'Precisão', 'dado', 'aulas', 'editor', '#cBusca'):
        assert chave in junto, chave
    # todo alvo estático que é id existe no HTML ou é criado por uma tela conhecida
    html = ler('web/index.html') + ler('web/mesa.js') + ler('web/treino.js') + ler('web/baralhos_ex.js') + ler('web/app.js') + ler('web/paineis.js')
    for alvo, _, _ in passos:
        for i in re.findall(r'#([A-Za-z][A-Za-z0-9_-]*)', alvo):
            assert f'id="{i}"' in html or f"id=\"{i}\"" in html or f"'{i}'" in html or f'id=\\"{i}\\"' in html or i in html, ('alvo sem origem', i)


@teste
def t03_sigilo_da_tela_reservada():
    js = ler('web/tour_taro.js')
    assert 'bNumeros' not in js and 'Números' not in js and 'numeros' not in js.lower().replace('os números de 1 a 4', '')
    from docx import Document
    d = Document(MANUAL)
    txt = '\n'.join(p.text for p in d.paragraphs)
    assert 'Números' not in txt and not re.search(r'mega|loteria|sena', txt, re.I), 'o manual não pode citar a tela reservada'


@teste
def t04_manual_existe_e_tem_o_essencial():
    from docx import Document
    assert os.path.exists(MANUAL)
    d = Document(MANUAL)
    tit = [p.text for p in d.paragraphs if p.style.name.startswith('Heading') or p.style.name == 'Title']
    for t in ('O que é', 'Primeiros passos', 'Cada tela em poucas linhas', 'Atalhos', 'Avisos honestos'):
        assert t in tit, t
    passos = [p for p in d.paragraphs if p.style.name == 'List Number']
    assert len(passos) >= 5 and len(d.inline_shapes) >= 3
    txt = '\n'.join(p.text for p in d.paragraphs)
    for tela in ('Mesa livre', 'Treino', 'Precisão', 'Tiragens', 'Minhas tiragens', 'Aulas', 'Exercícios', 'Conversões'):
        assert tela in txt, tela


@teste
def t05_botao_do_manual_abre_so_o_arquivo_fixo():
    import main as MT
    chamadas = []
    original = getattr(os, 'startfile', None)
    os.startfile = lambda c: chamadas.append(c)
    try:
        r = MT._abrir_manual()
    finally:
        if original is not None:
            os.startfile = original
    assert chamadas == [MANUAL] and r['ok'] and r['arquivo'] == MANUAL
    fonte = ler('main.py')
    assert "'abrir_manual': lambda: _abrir_manual()" in fonte          # a ação não recebe caminho da tela


if __name__ == '__main__':
    ok = sum(1 for r in RESULT if r[1] == 'ok')
    for nome, st, det in RESULT:
        print(f'{st:7} {nome}')
        if det:
            print('        ' + det.replace('\n', '\n        '))
    print(f'\n{ok} de {len(RESULT)} testes passaram.')
    sys.exit(0 if ok == len(RESULT) else 1)
