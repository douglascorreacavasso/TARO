# -*- coding: utf-8 -*-
"""BANCADA de teste da FALA e do CLIQUE no modo «Números» do TARÔ (06/12/2026): interpretador de fala (as 78 cartas pelo nome, variações, erros de
transcrição, comandos, entradas hostis), o servidor (só o dono, limites, áudio/texto inválido, carta repetida, «calcular» cria a leitura) e o sigilo.
O motor de voz é trocado por um falso (a transcrição real está em teste_voz_real.py). Uso: python testes\\teste_fala_voz.py"""
import base64
import json
import os
import random
import shutil
import sys
import tempfile
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_fala_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import cartas as C, fala as F, motor as M, voz_local as VL  # noqa: E402

RESULT = []


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def novo(nome):
    return M.Taro(os.path.join(TMP, nome))


def ids(r):
    return [i['id'] for i in r['itens'] if i['tipo'] == 'carta']


def recusa(fn, *a, **k):
    try:
        fn(*a, **k)
    except (ValueError, TypeError):
        return True
    raise AssertionError('devia recusar: ' + repr(a)[:120])


class Falso:
    """no lugar do motor de voz: devolve o texto combinado e guarda o que recebeu"""
    def __init__(self, texto='a torre'):
        self.texto, self.recebidos, self.modelo = texto, [], 'base'

    def disponivel(self):
        return True, ''

    def transcrever(self, dados, ext, modelo=None):
        self.recebidos.append((len(dados), ext, modelo))
        return self.texto


def b64(n=500):
    return base64.b64encode(bytes(range(256)) * (n // 256 + 1)).decode()


# ------------------------------------------------------------------ interpretador
@teste
def f01_as_78_cartas_pelo_proprio_nome():
    todas = list(C.POR_ID)
    assert len(todas) == 78, len(todas)
    for cid in todas:
        nome = C.POR_ID[cid]['nome']
        for dito in (nome, nome.lower(), 'a ' + nome.lower(), F.normalizar(nome)):
            r = F.interpretar(dito)
            assert ids(r) == [cid], (dito, ids(r), r['nao_entendi'])


@teste
def f02_numero_em_algarismo_arcano_e_variacoes():
    casos = {'3 de espadas': ['espadas_03'], 'tres de espadas': ['espadas_03'], 'três espadas': ['espadas_03'], 'arcano treze': ['m13'], 'arcano 13': ['m13'],
             'arcano zero': ['m00'], 'rei de ouros': ['ouros_14'], 'ás de copas': ['copas_01'], 'as de copas': ['copas_01'], 'valete de paus': ['paus_11'],
             'cavaleiro de espadas': ['espadas_12'], 'rainha de copas': ['copas_13'], 'dez de paus': ['paus_10'], 'dois de ouros': ['ouros_02'], 'a roda da fortuna': ['m10'],
             'os enamorados': ['m06'], 'o enforcado': ['m12'], 'a justiça': ['m11']}
    for dito, esperado in casos.items():
        assert ids(F.interpretar(dito)) == esperado, (dito, ids(F.interpretar(dito)))


@teste
def f03_varias_cartas_e_inversao():
    r = F.interpretar('a torre, três de espadas e o sol invertido')
    assert ids(r) == ['m16', 'espadas_03', 'm19']
    assert [i['invertida'] for i in r['itens'] if i['tipo'] == 'carta'] == [False, False, True]
    r = F.interpretar('rei de espadas invertido depois dois de copas')
    assert [i['invertida'] for i in r['itens'] if i['tipo'] == 'carta'] == [True, False]
    r = F.interpretar('a lua de cabeça para baixo')
    assert ids(r) == ['m18'] and r['itens'][0]['invertida']


@teste
def f04_comandos():
    for frase, cmd in (('calcular', 'calcular'), ('interpretar', 'calcular'), ('pronto', 'calcular'), ('desfazer', 'desfazer'), ('limpar', 'limpar'), ('recomeçar', 'limpar')):
        r = F.interpretar(frase)
        assert [i['comando'] for i in r['itens'] if i['tipo'] == 'comando'] == [cmd], (frase, r)
    cartas, calc, av = F.aplicar([], F.interpretar('três de copas, a morte e calcular')['itens'])
    assert [c['id'] for c in cartas] == ['copas_03', 'm13'] and calc and not av


@teste
def f05_aplicar_regras_repetida_limite_desfazer_limpar():
    cartas, calc, av = F.aplicar([], F.interpretar('a lua a lua')['itens'])
    assert [c['id'] for c in cartas] == ['m18'] and av, (cartas, av)
    cartas, _, _ = F.aplicar(cartas, F.interpretar('o sol desfazer')['itens'])
    assert [c['id'] for c in cartas] == ['m18']
    cartas, _, _ = F.aplicar(cartas, F.interpretar('limpar')['itens'])
    assert cartas == []
    cheia = [{'id': i, 'invertida': False} for i in list(C.POR_ID)[:20]]
    cartas, _, av = F.aplicar(cheia, F.interpretar('arcano vinte e um')['itens'] or [])
    assert len(cartas) <= 20
    sobra = [i for i in C.POR_ID if i not in {c['id'] for c in cheia}][0]
    cartas, _, av = F.aplicar(cheia, [{'tipo': 'carta', 'id': sobra, 'invertida': False}])
    assert len(cartas) == 20 and av and '20' in av[0]
    cartas, _, _ = F.aplicar([], F.interpretar('invertida')['itens'])
    assert cartas == []                                                                    # «invertida» sem carta antes não marca nada


@teste
def f06_erro_de_transcricao_tolerado_e_o_que_nao_entende_volta():
    assert ids(F.interpretar('tres de espadass')) == ['espadas_03']
    assert ids(F.interpretar('a imperatris')) == ['m03']
    assert ids(F.interpretar('rei de copa')) == ['copas_14']
    r = F.interpretar('banana azul a lua')
    assert ids(r) == ['m18'] and 'banana' in r['nao_entendi'] and 'azul' in r['nao_entendi']
    r = F.interpretar('um de copas')
    assert ids(r) == ['copas_01']
    assert F.interpretar('quinze de copas')['itens'] == [] or ids(F.interpretar('quinze de copas')) == []   # não existe


@teste
def f07_entradas_hostis_nao_quebram():
    rng = random.Random(7)
    ruins = ['', '   ', None, 123, '\x00\x01', 'á' * 5000, '; DROP TABLE cartas; --', '<script>alert(1)</script>', '../../etc/passwd', '{"id": "m01"}', '‮​', 'invertida ' * 300,
             'calcular ' * 300, 'três de ' * 300]
    for _ in range(300):
        ruins.append(''.join(rng.choice('abcdeé 0123456789,.-ãç') for _ in range(rng.randint(0, 200))))
    for t in ruins:
        r = F.interpretar(t)
        assert isinstance(r['itens'], list) and isinstance(r['nao_entendi'], list)
        for it in r['itens']:
            assert it['tipo'] == 'comando' or it['id'] in C.POR_ID
        F.aplicar([], r['itens'])


@teste
def f08_sorteio_de_milhares_de_frases_acerta_as_cartas():
    rng = random.Random(11)
    todas = list(C.POR_ID)
    for _ in range(2000):
        k = rng.randint(1, 6)
        escolha = rng.sample(todas, k)
        partes, inv = [], []
        for cid in escolha:
            v = rng.random() < 0.3
            inv.append(v)
            partes.append(C.POR_ID[cid]['nome'].lower() + (' invertida' if v else ''))
        r = F.interpretar(rng.choice([', ', ' e ', ' depois ', ' ']).join(partes))
        assert ids(r) == escolha, (partes, ids(r))
        assert [i['invertida'] for i in r['itens'] if i['tipo'] == 'carta'] == inv, partes


@teste
def f07b_confusoes_conhecidas_da_transcricao():
    casos = {'Heide o orus.': ['ouros_14'], 'Desde paus e rainha de espadas.': ['paus_10', 'espadas_13'], 'hei de copas': ['copas_14'], 'Desde que a lua': ['m18'],
             'o louco 6 de paus': ['m00', 'paus_06'], 'valete de oros': ['ouros_11']}
    for t, esperado in casos.items():
        assert ids(F.interpretar(t)) == esperado, (t, ids(F.interpretar(t)))


# ------------------------------------------------------------------ servidor
def tarô_com_falso(nome, texto='a torre'):
    T = novo(nome)
    T._transcritor = Falso(texto)
    return T


@teste
def f09_so_o_dono_fala():
    T = tarô_com_falso('s1')
    for pf in ('ana', '', None, 'DOUG', 'doug '):
        recusa(T.num_falar, pf, {'texto': 'a lua'})
        recusa(T.num_voz_estado, pf)
    r = T.num_falar('doug', {'texto': 'a lua'})
    assert [c['id'] for c in r['cartas']] == ['m18'] and not r['calcular']


@teste
def f10_texto_calcular_cria_leitura_e_devolve_id():
    T = tarô_com_falso('s2')
    r = T.num_falar('doug', {'texto': 'três de espadas, a torre invertida e calcular'})
    assert r['calcular'] and r['leitura'], r
    v = T.num_ver('doug', r['leitura'])
    assert [c['id'] for c in v['cartas']] == ['espadas_03', 'm16'] and v['cartas'][1]['invertida']
    antes = len(T.num_lista('doug')['entradas'])
    r = T.num_falar('doug', {'texto': 'calcular'})                                           # sem cartas: avisa e não cria
    assert not r['calcular'] and 'leitura' not in r and r['avisos'], r
    assert len(T.num_lista('doug')['entradas']) == antes


@teste
def f11_cartas_ja_marcadas_continuam_e_desfazer():
    T = tarô_com_falso('s3')
    r = T.num_falar('doug', {'texto': 'a lua', 'cartas': [{'id': 'm19', 'invertida': True}]})
    assert [c['id'] for c in r['cartas']] == ['m19', 'm18'] and r['cartas'][0]['invertida']
    r = T.num_falar('doug', {'texto': 'desfazer', 'cartas': r['cartas']})
    assert [c['id'] for c in r['cartas']] == ['m19']
    r = T.num_falar('doug', {'texto': 'a lua', 'cartas': [{'id': 'm18'}]})                 # repetida
    assert [c['id'] for c in r['cartas']] == ['m18'] and r['avisos']


@teste
def f12_audio_vai_para_o_motor_local_e_o_texto_volta_interpretado():
    T = tarô_com_falso('s4', 'o sol e o mundo invertido')
    r = T.num_falar('doug', {'audio_b64': b64(900), 'ext': 'webm'})
    assert [c['id'] for c in r['cartas']] == ['m19', 'm21'] and r['cartas'][1]['invertida'] and r['texto'] == 'o sol e o mundo invertido'
    assert T._transcritor.recebidos and T._transcritor.recebidos[0][1] == 'webm'
    T.num_falar('doug', {'audio_b64': b64(900), 'ext': 'ogg', 'modelo': 'medium'})
    assert T._transcritor.recebidos[-1][2] == 'medium'
    T.num_falar('doug', {'audio_b64': b64(900), 'modelo': 'gigante'})
    assert T._transcritor.recebidos[-1][2] is None                                             # modelo fora da lista é ignorado


@teste
def f13_entradas_invalidas_sao_recusadas():
    T = tarô_com_falso('s5')
    maus = [None, [], 'texto', {}, {'texto': 5}, {'texto': 'x' * 601}, {'audio_b64': 'não é base64!!'}, {'audio_b64': 7}, {'audio_b64': 'A' * (9 * 1024 * 1024 + 4)},
            {'texto': 'a lua', 'cartas': 'm01'}, {'texto': 'a lua', 'cartas': [{'id': 'zzz'}]}, {'texto': 'a lua', 'cartas': [{'id': 'm01'}, {'id': 'm01'}]},
            {'texto': 'a lua', 'cartas': [{'id': 'm%02d' % i} for i in range(22)] + [{'id': 'paus_01'}]}, {'texto': 'a lua', 'cartas': [None]}]
    for m in maus:
        recusa(T.num_falar, 'doug', m)
    assert not T._transcritor.recebidos


@teste
def f14_gerente_de_voz_recusa_formato_e_tamanho_sem_ligar_nada():
    t = VL.Transcritor(os.path.join(TMP, 'vz'))
    for dados, ext in ((b'x' * 500, 'exe'), (b'x' * 500, '../x'), (b'', 'wav'), (b'x' * 10, 'wav'), (b'x' * (7 * 1024 * 1024), 'wav'), ('texto', 'wav'), (None, 'wav')):
        recusa(t.transcrever, dados, ext)
    assert t.proc is None
    assert not os.path.isdir(os.path.join(TMP, 'vz')) or not os.listdir(os.path.join(TMP, 'vz'))   # nenhum arquivo ficou para trás
    t2 = VL.Transcritor(os.path.join(TMP, 'vz2'), python=os.path.join(TMP, 'nao_existe.exe'))
    ok, motivo = t2.disponivel()
    assert not ok and motivo


@teste
def f15_clique_manual_e_ordem_ate_vinte_cartas():
    T = tarô_com_falso('s6')
    todas = list(C.POR_ID)
    cartas = [{'id': i, 'invertida': k % 2 == 0} for k, i in enumerate(todas[:20])]
    r = T.num_nova('doug', {'cartas': cartas})
    v = T.num_ver('doug', r['id'])
    assert [c['id'] for c in v['cartas']] == todas[:20]                                       # a ordem do clique é a ordem da leitura
    assert [c['invertida'] for c in v['cartas']] == [k % 2 == 0 for k in range(20)]
    recusa(T.num_nova, 'doug', {'cartas': cartas + [{'id': todas[20]}]})
    recusa(T.num_nova, 'doug', {'cartas': []})
    recusa(T.num_nova, 'ana', {'cartas': cartas[:2]})


@teste
def f16_sigilo_da_finalidade_nos_arquivos_novos():
    proibidas = ('mega', 'sorteio', 'loteria', 'sena', 'lotof', 'quina', 'aposta', 'jogo de azar', 'prêmio', 'premio')
    for rel in ('web/numeros.js', 'taro/numeros.py', 'taro/fala.py', 'taro/voz_local.py', 'taro/voz_worker.py'):
        txt = open(os.path.join(PROG, rel), encoding='utf-8').read().lower()
        achou = [p for p in proibidas if p in txt]
        assert not achou, (rel, achou)


@teste
def f17_a_tela_inicial_e_o_manual_nao_citam_fala_nem_numeros():
    T = novo('s7')
    txt = json.dumps(T.inicio(), ensure_ascii=False).lower()
    assert 'num_falar' not in txt and 'numeros' not in txt
    for rel in ('web/index.html', 'web/tour_taro.js', 'taro/manual_baralho.py'):
        t = open(os.path.join(PROG, rel), encoding='utf-8').read().lower()
        linhas = [l for l in t.splitlines() if 'mkmic' in l or 'num_falar' in l or 'mkcalc' in l]
        assert not linhas, (rel, linhas[:2])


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
