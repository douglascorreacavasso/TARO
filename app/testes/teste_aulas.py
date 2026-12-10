# -*- coding: utf-8 -*-
"""Testes automáticos do SISTEMA DE AULAS do TARÔ (22/11/2026): aulas T1 a T9, concentração C1, testes de compreensão e os 3 exercícios novos.
Rodam isolados (pasta temporária em testes\\_tmp). Uso: python testes\\teste_aulas.py"""
import itertools
import math
import os
import random
import re
import shutil
import sys
import tempfile
import traceback
from fractions import Fraction

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_aulas_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import cartas as C, motor as M, exercicios as EX, aulas as AU  # noqa: E402

RESULT = []
DATAS = [None, '2001-01-02', '1985-12-31', '1993-07-29', '1970-03-21', '2024-02-29']


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def novo(nome):
    return M.Taro(os.path.join(TMP, nome))


def deve_recusar(fn, *a):
    try:
        fn(*a)
    except (ValueError, TypeError):
        return
    raise AssertionError('devia recusar: ' + repr(a))


@teste
def a01_todas_as_aulas_e_testes_validos():
    assert [l['id'] for l in AU.LICOES] == ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10']
    for nasc, l in itertools.product(DATAS, AU.LICOES):
        c = AU.conteudo(l['id'], nasc)
        assert len(c['passos']) >= 3 and c['tecnicas'], (l['id'], nasc)
        assert len(c['quiz']) == 3, l['id']
        for q in c['quiz']:
            assert len(q['ops']) == 4 and len(set(q['ops'])) == 4 and 0 <= q['c'] < 4 and q['e'], (l['id'], nasc, q)
        assert l['treinar'] in EX.TIPOS_EX, l['id']                         # o botão "Treinar" leva a um exercício que existe
    assert AU.conteudo('C1')['foco']
    deve_recusar(AU.conteudo, 'X9')


@teste
def a02_contas_conferidas_por_fora():
    for n in range(0, 5000):                                                 # redução até 22 por força bruta
        m = n
        while m > 22:
            m = sum(map(int, str(m)))
        assert AU.reduz22(n) == m and 0 <= m <= 22
    c = AU.conteudo('T3', '1993-07-29')                                      # 29+7+1993 = 2029 -> 13 (A Morte) -> alma 4
    txt = ' '.join(' '.join(p['conta']) for p in c['passos'])
    assert '2029' in txt and 'XIII' in txt and 'A Morte' in txt and 'IV' in txt, txt
    cauda = lambda n, k: sum(Fraction(math.comb(n, i), 2 ** n) for i in range(k, n + 1))   # frações exatas
    txt = ' '.join(' '.join(p['conta']) for p in AU.conteudo('T8')['passos'])
    assert f"{float(cauda(20, 12)):.4f}" in txt
    lim = next(k for k in range(21) if cauda(20, k) <= Fraction(5, 100))
    assert lim == 15 and f"a partir de {lim} em 20" in txt
    tir = AU.Ctx().tirada('completo_78', 10, 5)
    m = sum(1 for cart, _ in tir if cart['naipe'] == 'maiores')
    esperado = f"{(22 - m) / (78 - len(tir)):.4f}"
    assert esperado in ' '.join(' '.join(p['conta']) for p in AU.conteudo('T6')['passos'])


@teste
def a03_decanato_confere_com_sol_do_astral():
    from taro import astral_ponte as AP
    for nasc in ['1993-07-29', '2001-01-02', '1985-12-31', '1970-03-21']:
        lon, _ = AP.lon_sol(nasc)
        s, g = int(lon // 30), lon % 30
        menor, _r = C.DECANATOS[s * 3 + int(g // 10)]
        c = AU.conteudo('T4', nasc)
        txt = ' '.join(' '.join(p['conta']) for p in c['passos'])
        assert menor in txt and C.SIGNOS[s] in txt, (nasc, menor)
        assert menor in [q['ops'][q['c']] for q in c['quiz']], nasc


@teste
def a04_conteudo_deterministico_e_resposta_nao_viciada():
    for l in AU.LICOES:
        assert AU.conteudo(l['id'], '1993-07-29') == AU.conteudo(l['id'], '1993-07-29')
    cont = [0, 0, 0, 0]
    tot = 0
    for nasc, l in itertools.product(DATAS, AU.LICOES):
        for q in AU.conteudo(l['id'], nasc)['quiz']:
            cont[q['c']] += 1
            tot += 1
    assert min(cont) >= 0.12 * tot and max(cont) <= 0.40 * tot, cont        # nenhuma letra some nem domina
    rng = random.Random(7)                                                   # quem chuta acerta ~25%
    ac = n = 0
    for _ in range(300):
        for q in AU.conteudo(rng.choice(AU.LICOES)['id'], rng.choice(DATAS))['quiz']:
            n += 1
            ac += rng.randrange(4) == q['c']
    assert 0.17 <= ac / n <= 0.33, ac / n


@teste
def a05_quiz_corrige_e_grava_so_perfil():
    T = novo('d1')
    certas = [q['c'] for q in AU.conteudo('T1', T._nasc('doug'))['quiz']]
    r = T.aula_quiz('doug', 'T1', certas)
    assert r['acertos'] == 3 and r['gravado'] and r['melhor'] == 3, r
    r = T.aula_quiz('doug', 'T1', [(x + 1) % 4 for x in certas])
    assert r['acertos'] == 0 and r['melhor'] == 3 and all(not d['ok'] for d in r['detalhe']) and r['detalhe'][0]['certa'], r
    r = T.aula_quiz('visitante', 'T1', certas)
    assert r['acertos'] == 3 and r['gravado'] is False
    deve_recusar(T.aula_quiz, 'doug', 'T1', [0, 1])
    deve_recusar(T.aula_quiz, 'doug', 'T1', ['x', 0, 0])
    deve_recusar(T.aula_quiz, 'naoexiste', 'T1', certas)
    assert T.aula_passo('doug', 'T1', 0)['gravado'] and T.aula_passo('doug', 'T1', 2)['feitos'] == [0, 2]
    assert T.aula_passo('visitante', 'T1', 0)['gravado'] is False
    deve_recusar(T.aula_passo, 'doug', 'ZZ', 0)


@teste
def a06_concentracao_registro_honesto():
    T = novo('d2')
    assert T.aula_foco('doug', {'tecnica': 'resp', 'antes': 2, 'depois': 4})['gravado']
    assert T.aula_foco('doug', {'tecnica': 'resp', 'antes': 3, 'depois': 3})['gravado']
    assert T.aula_foco('visitante', {'tecnica': 'resp', 'antes': 1, 'depois': 1})['gravado'] is False
    for ruim in ({'tecnica': 'resp', 'antes': 6, 'depois': 1}, {'tecnica': 'resp', 'antes': -1, 'depois': 1}, {'tecnica': 'magica', 'antes': 1, 'depois': 1}, {}):
        deve_recusar(T.aula_foco, 'doug', ruim)
    res = {x['tecnica']: x for x in T._resumo_foco(T._au()['perfis']['doug']['foco'])}
    assert res['Respiração 4-2-6']['n'] == 2 and res['Respiração 4-2-6']['media'] == 1.0
    assert all(x['media'] is None for k, x in res.items() if k != 'Respiração 4-2-6')      # sem registro, sem número
    html = T.aulas_html('doug', 'C1')
    assert 'não prova' in html and 'Respiração' in html


@teste
def a07_telas_renderizam_e_escapam():
    T = novo('d3')
    T.salvar_pessoa({'id': 'ana', 'nome': '<b>Ana</b>', 'nascimento': '1990-05-17'})
    for pf in ('doug', 'ana', 'visitante'):
        idx = T.aulas_html(pf)
        assert all(l['id'] in idx for l in AU.LICOES) and 'C1' in idx
        for l in AU.LICOES + [{'id': 'C1'}]:
            h = T.aulas_html(pf, l['id'])
            assert 'data-aula="indice"' in h
            if l['id'] != 'C1':
                assert 'data-aula="treinar"' in h and 'data-aula="quiz"' in h and h.count('data-aula="passo"') >= 3
    assert '17/05/1990' in T.aulas_html('ana', 'T3') and '1990' in T.aulas_html('ana', 'T4')
    assert 'exemplo' in T.aulas_html('doug', 'T3')                           # sem nascimento cadastrado, avisa que é exemplo
    h = T.aulas_html('doug', 'T1')                                           # nada de gabarito marcado na tela
    assert 'checked' not in h and 'class="certa' not in h


@teste
def a08_exercicios_novos_sao_justos():
    pulsos = novo('d4').pulsos()
    for tipo in ('numero_carta', 'decanato', 'acaso'):
        assert tipo in EX.TIPOS_EX
        chaves = set()
        for s in range(400):
            tk = {'t': tipo, 's': s}
            q = EX.montar(tk, {}, pulsos)
            assert q == EX.montar(tk, {}, pulsos)                            # determinístico
            assert len(q['opcoes']) == 4 and len(set(q['opcoes'])) == 4 and 0 <= q['correta'] < 4 and q['explicacao'] and q['chave'].startswith(tipo)
            pub = EX.publica(q, tk)
            assert 'correta' not in pub and 'explicacao' not in pub
            chaves.add(q['chave'])
        assert len(chaves) >= 3, (tipo, chaves)
        rng = random.Random(3)
        ac = 0
        pos = [0] * 4
        for s in range(2000):
            q = EX.montar({'t': tipo, 's': s}, {}, pulsos)
            ac += rng.randrange(4) == q['correta']
            pos[q['correta']] += 1
        assert 0.21 <= ac / 2000 <= 0.29, (tipo, ac / 2000)
        assert min(pos) > 350, (tipo, pos)


@teste
def a09_exercicios_novos_contas_certas():
    achou = 0
    for s in range(300):
        q = EX.montar({'t': 'numero_carta', 's': s}, {}, [])
        if q['chave'].startswith('numero_carta|data'):
            d, m, a = map(int, re.search(r'(\d\d)/(\d\d)/(\d{4})', q['enunciado']).groups())
            v = d + m + a
            while v > 22:
                v = sum(map(int, str(v)))
            carta = C.POR_ID['m00' if v in (0, 22) else f'm{v:02d}']
            assert q['opcoes'][q['correta']] == carta['nome'], (q, carta['nome'])
            achou += 1
    assert achou > 100
    for s in range(300):
        q = EX.montar({'t': 'decanato', 's': s}, {}, [])
        if q['chave'].startswith('decanato|menor'):
            sg = next(i for i, x in enumerate(C.SIGNOS) if q['enunciado'].endswith(f'de {x}. Qual a carta menor do decanato (Golden Dawn)?'))
            g = int(re.search(r'a (\d+)° de', q['enunciado']).group(1))
            assert q['opcoes'][q['correta']] == C.DECANATOS[sg * 3 + g // 10][0], q
    for s in range(300):
        q = EX.montar({'t': 'acaso', 's': s}, {}, [])
        if 'Série' in q['enunciado']:
            n = int(re.search(r'em (\d+) tentativas', q['enunciado']).group(1))
            p = {'sim/não': 1 / 2, 'naipe (4 opções)': 1 / 4, 'arcano maior ou menor': 22 / 78, 'uma carta exata entre as 78': 1 / 78}[re.search(r'«(.+?)»', q['enunciado']).group(1)]
            assert q['opcoes'][q['correta']] == f'{n * p:.1f}'.replace('.', ','), q
        else:
            k, m = map(int, re.findall(r'Saíram (\d+) cartas e (\d+)', q['enunciado'])[0])
            assert q['opcoes'][q['correta']] == f'{(22 - m) / (78 - k) * 100:.1f}%'.replace('.', ','), q


@teste
def a10_exercicio_novo_grava_e_pontua_pelo_programa():
    T = novo('d5')
    T.salvar_pessoa({'id': 'ana', 'nome': 'Ana', 'nascimento': '1990-05-17'})
    for tipo in ('numero_carta', 'decanato', 'acaso'):
        q = T.exercicio_proximo('ana', tipo, {}, semente=11)
        r = T.exercicio_responder('ana', q['token'], 0, 1500, {})
        assert r['gravado'] and 'acertou' in r and r['explicacao']
    ts = {x['tipo']: x for x in T.exercicio_placar('ana')['por_tipo']}
    assert all(ts[t]['n'] == 1 for t in ('numero_carta', 'decanato', 'acaso'))
    assert all(ts[t]['acima_do_acaso'] is False for t in ts)                 # com 1 resposta ninguém está "acima do acaso"


@teste
def a11_rotas_e_tela_ligadas():
    fonte = open(os.path.join(PROG, 'main.py'), encoding='utf-8').read()
    for r in ("'aulas'", "'aula_passo'", "'aula_quiz'", "'aula_foco'"):
        assert r in fonte, r
    html = open(os.path.join(PROG, 'web', 'index.html'), encoding='utf-8').read()
    assert 'data-aba="aulas"' in html and 'id="aba-aulas"' in html and 'aulas.js' in html
    js = open(os.path.join(PROG, 'web', 'aulas.js'), encoding='utf-8').read()
    assert 'APP.abrir.aulas' in js and "api('aula_quiz'" in js


@teste
def a12_ler_tiragem_inteira_contas_certas_e_justas():
    """600 sementes: pergunta determinística, 4 opções diferentes, e a resposta certa conferida por fora a partir das cartas mostradas na tela"""
    assert 'ler_tiragem' in EX.TIPOS_EX and AU.POR_ID['T9']['treinar'] == 'ler_tiragem'
    tir = {k: v for k, v in M.TIRAGENS.items()}
    por_nome = {c['nome']: c for c in C.CARTAS}
    vistos = set()
    pos = [0, 0, 0, 0]
    for s in range(600):
        tk = {'t': 'ler_tiragem', 's': s}
        q = EX.montar(tk, tir, [])
        assert q == EX.montar(tk, tir, [])
        assert len(q['opcoes']) == 4 and len(set(q['opcoes'])) == 4 and 0 <= q['correta'] < 4
        pos[q['correta']] += 1
        vistos.add(q['chave'])
        linhas = q['enunciado'].split(chr(10))
        n_pos = len(linhas) - 2
        itens = linhas[1:1 + n_pos]
        pergunta = linhas[-1]
        cartas = []
        for it in itens:
            nome = it.rsplit(': ', 1)[1]
            inv = nome.endswith(' (invertida)')
            cartas.append((por_nome[nome.replace(' (invertida)', '')], inv))
        certa = q['opcoes'][q['correta']]
        if q['chave'].endswith('maiores'):
            assert certa == str(sum(1 for c, _ in cartas if c['naipe'] == 'maiores'))
        elif q['chave'].endswith('invertidas'):
            assert certa == str(sum(1 for _, i in cartas if i))
        elif q['chave'].endswith('sintese'):
            v = sum(int(c['valor']) for c, _ in cartas)
            while v > 22:
                v = sum(map(int, str(v)))
            assert certa == C.POR_ID['m00' if v in (0, 22) else f'm{v:02d}']['nome']
        elif q['chave'].endswith('posicao'):
            p = re.search(r'posição «(.+?)»', pergunta).group(1)
            assert any(it.rsplit(': ', 1)[0].split('. ', 1)[1] == p and it.rsplit(': ', 1)[1].replace(' (invertida)', '') == certa for it in itens)
        elif q['chave'].endswith('naipe') or q['chave'].endswith('elemento'):
            cont = {}
            for c, _ in cartas:
                if c['naipe'] != 'maiores':
                    cont[c['naipe']] = cont.get(c['naipe'], 0) + 1
            lider = max(cont, key=cont.get)
            assert sorted(cont.values())[-1] > (sorted(cont.values())[-2] if len(cont) > 1 else 0)
            esperado = {'naipe': {'paus': 'Paus', 'copas': 'Copas', 'espadas': 'Espadas', 'ouros': 'Ouros'}, 'elemento': {'paus': 'Fogo', 'copas': 'Água', 'espadas': 'Ar', 'ouros': 'Terra'}}[q['chave'].split('|')[1]]
            assert certa == esperado[lider]
    assert len(vistos) == 6, vistos
    assert min(pos) > 100, pos


@teste
def a13_baloes_do_f1():
    js = open(os.path.join(PROG, 'web', 'baloes.js'), encoding='utf-8').read()
    assert js.count("['#") == 9, js.count("['#")                                   # nove balões numerados
    html = open(os.path.join(PROG, 'web', 'index.html'), encoding='utf-8').read()
    assert 'baloes.js' in html
    pn = open(os.path.join(PROG, 'web', 'paineis.js'), encoding='utf-8').read()
    assert 'data-baloes="1"' in pn and 'data-baloes="0"' in pn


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
