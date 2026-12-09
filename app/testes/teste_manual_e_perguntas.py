# -*- coding: utf-8 -*-
"""Testes do MANUAL DO BARALHO e do ACERVO GRANDE DE PERGUNTAS do TARÔ (06/12/2026). Uso: python testes\\teste_manual_e_perguntas.py"""
import os
import re
import shutil
import sys
import tempfile
import threading
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_manual_', dir=os.path.join(AQUI, '_tmp'))
PASTA_BAR = os.path.join(TMP, 'baralhos')
os.makedirs(os.path.join(PASTA_BAR, 'Meu Deck com ação'), exist_ok=True)
os.makedirs(os.path.join(PASTA_BAR, 'Outro baralho'), exist_ok=True)
for i in range(3):
    open(os.path.join(PASTA_BAR, 'Meu Deck com ação', f'c{i}.jpg'), 'wb').write(b'\xff\xd8\xff\xe0' + b'0' * 100 + bytes([i]))
open(os.path.join(PASTA_BAR, 'Outro baralho', 'x.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + b'1' * 50)
os.environ['TARO_BARALHOS_PASTA'] = PASTA_BAR
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import acervo as AC, cartas as C, motor as M  # noqa: E402

RESULT = []
DECK = 'Meu Deck com ação'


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


def listagem(pasta):
    return sorted((os.path.relpath(os.path.join(r, f), pasta), os.path.getsize(os.path.join(r, f)), os.path.getmtime(os.path.join(r, f))) for r, _, fs in os.walk(pasta) for f in fs)


# ------------------------------------------------------------------ perguntas
@teste
def p01_acervo_grande_limpo_e_estavel():
    ps = AC.perguntas()
    assert len(ps) >= 1264, len(ps)
    assert len({p['id'] for p in ps}) == len(ps) and len({p['pergunta'] for p in ps}) == len(ps)
    assert ps == AC.perguntas()                                                       # sempre a mesma lista
    ids = {p['id'] for p in ps}
    assert 'amor_01' in ids and 'aberta_01' in ids and 'cotidiano_08' in ids          # os ids antigos continuam
    for p in ps:
        assert p['pergunta'].endswith('?') and 15 <= len(p['pergunta']) <= 100 and p['tema'] and p['formato'] in ('sim_nao', 'aberta'), p
        if p['formato'] == 'sim_nao':
            assert p['acaso'] == 0.5 and p['conferivel'] and p['dica']
        assert not re.search(r'  |\?\?|\s\?|^\s', p['pergunta']), p['pergunta']
    gerais = [p for p in ps if '_g' in p['id']]
    assert len(gerais) >= 1200 and {p['prazo'] for p in gerais} == {'hoje', 'amanha', 'semana', 'mes'}
    temas = {p['tema'] for p in ps}
    assert {'amor', 'trabalho', 'dinheiro', 'bem_estar', 'cotidiano', 'espiritual', 'estudos', 'familia', 'viagem', 'casa', 'aberta'} <= temas


@teste
def p02_perguntas_sem_a_finalidade_reservada():
    txt = ' '.join(p['pergunta'] for p in AC.perguntas()).lower() + open(os.path.join(PROG, 'taro', 'perguntas_grandes.py'), encoding='utf-8').read().lower()
    assert not re.search(r'mega|loteria|sena|quina|aposta|sorteio', txt), 'acervo com palavra reservada'


@teste
def p03_perguntas_chegam_a_tela_e_o_filtro_existe():
    js = open(os.path.join(PROG, 'web', 'app.js'), encoding='utf-8').read()
    assert 'aqPrazo' in js and 'aqBusca' in js and 'slice(0, 150)' in js
    fonte = open(os.path.join(PROG, 'main.py'), encoding='utf-8').read()
    assert "'perguntas': lambda: {'perguntas': AC.perguntas()" in fonte


# ------------------------------------------------------------------ manual do baralho
@teste
def m01_ver_salvar_e_reabrir():
    T = novo('d1')
    v = T.mb_ver('doug', DECK)
    assert v['anotadas'] == 0 and v['imagens'] == 3 and 'maiores_22' in v['tipos'] and 'waite' in v['escolas']
    r = T.mb_salvar('doug', DECK, {'tipo': 'completo_78', 'escola': 'marselha', 'descricao': 'Baralho de teste', 'regras': 'Leio de baixo para cima',
                                   'notas': 'Linha 1\nLinha 2', 'cartas': {'m00': 'O Louco é azul aqui', 'copas_05': '  nota  ', 'paus_01': ''}})
    assert r['ok'] and r['anotadas'] == 2
    v = T.mb_ver('doug', DECK)
    assert v['tipo'] == 'completo_78' and v['escola'] == 'marselha' and v['cartas'] == {'m00': 'O Louco é azul aqui', 'copas_05': 'nota'} and v['notas'] == 'Linha 1\nLinha 2'
    T2 = novo('d1')                                                                   # depois de fechar o programa
    assert T2.mb_ver('doug', DECK)['anotadas'] == 2


@teste
def m02_so_baralho_que_existe_e_entradas_hostis():
    T = novo('d2')
    for nome in ('../x', '..\\..\\x', 'Inexistente', '', None, 123, 'x' * 300, DECK + '/../Outro baralho', 'Meu Deck com ac'):
        recusa(T.mb_ver, 'doug', nome)
        recusa(T.mb_salvar, 'doug', nome, {'notas': 'a'})
    ruins = [{'tipo': 'inventado'}, {'escola': 'xyz'}, {'cartas': {'m99': 'x'}}, {'cartas': 'texto'}, {'cartas': {'m00': 5}}, {'cartas': {'m00': 'x' * 301}}, {'descricao': 'x' * 501},
             {'regras': 'x' * 1501}, {'notas': 'x' * 3001}, {'descricao': ['a']}, {'notas': 123}, 'texto', None, {'cartas': {c: 'a' for c in list(C.POR_ID)[:78]} | {'zzz': 'a'}}]
    for r in ruins:
        recusa(T.mb_salvar, 'doug', DECK, r)
    assert T.mb_ver('doug', DECK)['anotadas'] == 0
    r = T.mb_salvar('doug', DECK, {'notas': 'a\x00b\x07c\nd', 'cartas': {'m01': '<b>x</b>\x00'}})
    v = T.mb_ver('doug', DECK)
    assert '\x00' not in v['notas'] and '\x07' not in v['notas'] and '\n' in v['notas'] and v['cartas']['m01'].startswith('<b>')      # guardado como texto; a tela escapa


@teste
def m03_visitante_nao_grava_e_cada_perfil_tem_o_seu():
    T = novo('d3')
    T.salvar_pessoa({'id': 'ana', 'nome': 'Ana'})
    recusa(T.mb_salvar, 'visitante', DECK, {'notas': 'x'})
    recusa(T.mb_salvar, 'perfil_que_nao_existe', DECK, {'notas': 'x'})
    T.mb_salvar('doug', DECK, {'notas': 'do doug'})
    T.mb_salvar('ana', DECK, {'notas': 'da ana'})
    assert T.mb_ver('doug', DECK)['notas'] == 'do doug' and T.mb_ver('ana', DECK)['notas'] == 'da ana'
    assert T.mb_ver('visitante', DECK)['notas'] == ''                                  # o Visitante pode ver (vazio), não grava


@teste
def m04_documento_docx_e_markdown_dentro_da_saida():
    T = novo('d4')
    saida = os.path.join(TMP, 'saida')
    recusa(T.mb_documento, 'doug', DECK, saida)                                        # manual vazio: recusa
    T.mb_salvar('doug', DECK, {'tipo': 'maiores_22', 'escola': 'thoth', 'descricao': 'Teste', 'regras': 'Regra', 'cartas': {'m08': 'Luxúria', 'm17': 'Estrela azul'}})
    r = T.mb_documento('doug', DECK, saida)
    assert os.path.exists(r['arquivo']) and os.path.realpath(r['arquivo']).startswith(os.path.realpath(saida)) and r['formato'] in ('docx', 'md')
    if r['formato'] == 'docx':
        import docx
        d = docx.Document(r['arquivo'])
        txt = '\n'.join(p.text for p in d.paragraphs) + '\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
        assert DECK in txt and 'Luxúria' in txt and 'Estrela azul' in txt and 'Teste' in txt
    sys.modules['docx'] = None                                                         # sem python-docx: cai para Markdown
    try:
        r2 = T.mb_documento('doug', DECK, saida)
    finally:
        del sys.modules['docx']
    assert r2['formato'] == 'md' and 'Luxúria' in open(r2['arquivo'], encoding='utf-8').read()


@teste
def m05_pasta_dos_baralhos_nunca_muda():
    antes = listagem(PASTA_BAR)
    T = novo('d5')
    T.mb_salvar('doug', DECK, {'notas': 'x', 'cartas': {'m00': 'y'}})
    T.mb_ver('doug', DECK)
    T.mb_documento('doug', DECK, os.path.join(TMP, 'saida5'))
    assert listagem(PASTA_BAR) == antes


@teste
def m06_trabalho_simultaneo_e_arquivo_estragado():
    T = novo('d6')
    erros = []

    def trabalha(i):
        try:
            for j in range(10):
                T.mb_salvar('doug', DECK if (i + j) % 2 else 'Outro baralho', {'notas': f'{i}-{j}', 'cartas': {'m00': str(j)}})
        except Exception as ex:
            erros.append(repr(ex))
    ths = [threading.Thread(target=trabalha, args=(i,)) for i in range(8)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    assert not erros, erros[:2]
    assert T.mb_ver('doug', DECK)['anotadas'] == 1 and T.mb_ver('doug', 'Outro baralho')['anotadas'] == 1
    caminho = os.path.join(T.dados, 'manuais_baralho.json')
    with open(caminho, 'r+', encoding='utf-8') as f:
        f.truncate(os.path.getsize(caminho) // 2)
    assert isinstance(T.mb_ver('doug', DECK), dict)                                    # não cai
    T.mb_salvar('doug', DECK, {'notas': 'depois'})


@teste
def m07_servidor_tela_e_sigilo():
    fonte = open(os.path.join(PROG, 'main.py'), encoding='utf-8').read()
    for r in ("'mb_ver'", "'mb_salvar'", "'mb_documento'"):
        assert r in fonte, r
    html = open(os.path.join(PROG, 'web', 'index.html'), encoding='utf-8').read()
    assert 'manual_baralho.js' in html
    js = open(os.path.join(PROG, 'web', 'manual_baralho.js'), encoding='utf-8').read()
    assert "api('mb_salvar'" in js and "api('mb_documento'" in js and 'esc(' in js
    for rel in ('taro/manual_baralho.py', 'web/manual_baralho.js'):
        txt = open(os.path.join(PROG, rel), encoding='utf-8').read().lower()
        assert not re.search(r'mega|loteria|sena\b|sorteio', txt), rel


if __name__ == '__main__':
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
