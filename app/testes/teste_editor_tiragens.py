# -*- coding: utf-8 -*-
"""Testes do EDITOR DE TIRAGENS PRÓPRIAS do TARÔ (01/12/2026): criar, editar, ordenar, apagar sem perder o histórico, limites, ataque e trabalho simultâneo.
Uso: python testes\\teste_editor_tiragens.py"""
import json
import os
import shutil
import sys
import tempfile
import threading
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_editor_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import motor as M  # noqa: E402

RESULT = []
ANTES = {k: json.dumps(v, sort_keys=True) for k, v in M.TIRAGENS.items()}
ANTES_B = {k: json.dumps({a: b for a, b in v.items() if a != 'baralho'}, sort_keys=True, default=str) for k, v in M.TIRAGENS_BARALHO.items()}


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def recusa(fn, *a):
    try:
        fn(*a)
    except (ValueError, TypeError):
        return
    raise AssertionError('devia recusar: ' + repr(a)[:100])


def novo(nome):
    return M.Taro(os.path.join(TMP, nome))


@teste
def e01_criar_editar_ordenar_e_sortear():
    T = novo('d1')
    t = T.tp_salvar('doug', {'nome': '  Meu   caminho ', 'posicoes': ['Onde estou', 'O que me trava', 'O que fazer']})
    assert t['nome'] == 'Meu caminho' and t['chave'] == 'u_' + t['id'] and len(t['posicoes']) == 3
    assert t['chave'] in T.inicio()['tiragens'] and T.inicio()['tiragens'][t['chave']]['grupo'] == 'Minhas tiragens'
    t2 = T.tp_salvar('doug', {'id': t['id'], 'nome': 'Meu caminho', 'posicoes': ['O que fazer', 'Onde estou', 'O que me trava', 'Resultado']})
    assert t2['id'] == t['id'] and t2['posicoes'][0] == 'O que fazer' and len(T.tp_lista('doug')['tiragens']) == 1
    r = T.tirar({'tiragem': t['chave'], 'tema': 'geral', 'pessoa': 'doug', 'semente': 5})
    assert len(r['cartas']) == 4
    r2 = T.tirar({'tiragem': t['chave'], 'tema': 'geral', 'pessoa': 'doug', 'semente': 5})
    assert [c['id'] for c in r['cartas']] == [c['id'] for c in r2['cartas']]


@teste
def e02_apagar_nao_destroi_o_historico():
    T = novo('d2')
    t = T.tp_salvar('doug', {'nome': 'Temporária', 'posicoes': ['A', 'B']})
    T.tirar({'tiragem': t['chave'], 'tema': 'geral', 'pessoa': 'doug'})
    T.tp_apagar('doug', t['id'])
    assert t['chave'] not in T.inicio()['tiragens'] and not T.tp_lista('doug')['tiragens']
    l = T.historico()[-1]
    out = T.ver(l['id'])
    assert out['tiragem_nome'] == 'Temporária'
    recusa(T.tp_apagar, 'doug', t['id'])
    recusa(T.tp_salvar, 'doug', {'id': t['id'], 'nome': 'x', 'posicoes': ['a']})


@teste
def e03_persistencia_depois_de_fechar_o_programa():
    T = novo('d3')
    t = T.tp_salvar('doug', {'nome': 'Persistente', 'posicoes': ['Um', 'Dois']})
    M.TIRAGENS.pop(t['chave'], None)
    T2 = novo('d3')
    assert t['chave'] in T2.inicio()['tiragens'] and T2.tp_lista('doug')['tiragens'][0]['nome'] == 'Persistente'


@teste
def e04_acervo_e_tiragens_de_baralho_nao_mudam():
    T = novo('d4')
    for i in range(20):
        T.tp_salvar('doug', {'nome': f'T{i}', 'posicoes': ['a', 'b']})
    for k, v in ANTES.items():
        assert json.dumps(M.TIRAGENS[k], sort_keys=True) == v, k
    assert {k for k in M.TIRAGENS if not k.startswith('u_')} == set(ANTES)
    for k, v in ANTES_B.items():
        assert json.dumps({a: b for a, b in M.TIRAGENS_BARALHO[k].items() if a != 'baralho'}, sort_keys=True, default=str) == v, k
    assert len([k for k in ANTES if not k.startswith("exp_")]) == 32 and len(ANTES_B) == 11
    assert len([k for k in ANTES if k.startswith("exp_")]) == 36


@teste
def e05_entradas_hostis_recusadas():
    T = novo('d5')
    ruins = [{'nome': '', 'posicoes': ['a']}, {'nome': '   ', 'posicoes': ['a']}, {'nome': 'x' * 61, 'posicoes': ['a']}, {'nome': 'ok', 'posicoes': []}, {'nome': 'ok', 'posicoes': ['a'] * 13},
             {'nome': 'ok', 'posicoes': 'texto'}, {'nome': 'ok', 'posicoes': None}, {'nome': 'ok', 'posicoes': ['']}, {'nome': 'ok', 'posicoes': ['  ']}, {'nome': 'ok', 'posicoes': ['x' * 61]},
             {'nome': 'ok', 'posicoes': [1]}, {'nome': 'ok', 'posicoes': [None]}, {'nome': 'ok', 'posicoes': [['a']]}, {'nome': 5, 'posicoes': ['a']}, {'nome': None, 'posicoes': ['a']},
             {'nome': 'ok', 'posicoes': {'a': 1}}, {'nome': 'ok', 'posicoes': ['a'], 'id': 'inexistente'}, {'nome': ['a'], 'posicoes': ['a']}]
    for r in ruins:
        recusa(T.tp_salvar, 'doug', r)
    recusa(T.tp_apagar, 'doug', 'nao_existe')
    recusa(T.tp_apagar, 'doug', None)
    assert T.tp_lista('doug')['tiragens'] == []
    t = T.tp_salvar('doug', {'nome': 'a\x00b\nc', 'posicoes': ['x\ty\x07z']})
    assert '\x00' not in t['nome'] and '\n' not in t['nome'] and '\x07' not in t['posicoes'][0]
    t = T.tp_salvar('doug', {'nome': '<script>alert(1)</script>', 'posicoes': ['<b>x</b>']})
    assert t['nome'].startswith('<script>')
    recusa(T.tp_salvar, 'visitante', {'nome': 'v', 'posicoes': ['a']})


@teste
def e06_limite_de_60_e_trabalho_simultaneo():
    T = novo('d6')
    erros = []

    def trabalha(i):
        try:
            for j in range(6):
                T.tp_salvar('doug', {'nome': f'S{i}-{j}', 'posicoes': ['a', 'b', 'c']})
        except Exception as ex:
            erros.append(repr(ex))
    ths = [threading.Thread(target=trabalha, args=(i,)) for i in range(8)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    assert not erros, erros[:2]
    lista = T.tp_lista('doug')['tiragens']
    assert len(lista) == 48 and len({t['id'] for t in lista}) == 48
    for i in range(12):
        T.tp_salvar('doug', {'nome': f'Mais{i}', 'posicoes': ['a']})
    recusa(T.tp_salvar, 'doug', {'nome': 'a mais', 'posicoes': ['a']})
    T.tp_apagar('doug', T.tp_lista('doug')['tiragens'][0]['id'])
    T.tp_salvar('doug', {'nome': 'cabe de novo', 'posicoes': ['a']})


@teste
def e07_arquivo_estragado_nao_derruba():
    T = novo('d7')
    T.tp_salvar('doug', {'nome': 'Um', 'posicoes': ['a']})
    T.tp_salvar('doug', {'nome': 'Dois', 'posicoes': ['a']})
    caminho = os.path.join(T.dados, 'tiragens_proprias.json')
    with open(caminho, 'r+', encoding='utf-8') as f:
        f.truncate(os.path.getsize(caminho) // 2)
    assert isinstance(T.tp_lista('doug')['tiragens'], list)
    novo('d7')
    T.tp_salvar('doug', {'nome': 'Depois', 'posicoes': ['a']})


@teste
def e08_servidor_e_tela():
    fonte = open(os.path.join(PROG, 'main.py'), encoding='utf-8').read()
    for r in ("'tp_lista'", "'tp_salvar'", "'tp_apagar'"):
        assert r in fonte, r
    html = open(os.path.join(PROG, 'web', 'index.html'), encoding='utf-8').read()
    assert 'data-sub="editor"' in html and 'id="sub-editor"' in html and 'editor_tiragens.js' in html
    js = open(os.path.join(PROG, 'web', 'editor_tiragens.js'), encoding='utf-8').read()
    assert "api('tp_salvar'" in js and "api('tp_apagar'" in js and 'draggable' in js


if __name__ == '__main__':
    for k in [k for k in list(M.TIRAGENS) if k.startswith('u_')]:
        M.TIRAGENS.pop(k, None)
    ok = sum(1 for r in RESULT if r[1] == 'ok')
    for nome, st, det in RESULT:
        print(f'{st:7} {nome}')
        if det:
            print('        ' + det.replace('\n', '\n        '))
    print(f'\n{ok} de {len(RESULT)} testes passaram. (pasta temporária: {TMP})')
    if ok == len(RESULT):
        shutil.rmtree(TMP, ignore_errors=True)
        try:
            os.rmdir(os.path.join(AQUI, '_tmp'))
        except OSError:
            pass
    sys.exit(0 if ok == len(RESULT) else 1)
