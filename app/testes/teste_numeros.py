# -*- coding: utf-8 -*-
"""BANCADA de teste do modo «Números» do TARÔ (01/12/2026): defesa (a medição é justa e calibrada), ataque (entradas hostis, perfis errados,
trabalho simultâneo, arquivo estragado) e sigilo (a finalidade não aparece escrita). Milhares de cenários simulados.
Rodam isolados (pasta temporária em testes\\_tmp). Uso: python testes\\teste_numeros.py"""
import itertools
import json
import math
import os
import random
import shutil
import sys
import tempfile
import threading
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_numeros_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import cartas as C, motor as M, numeros as N  # noqa: E402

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


def recusa(fn, *a, **k):
    try:
        fn(*a, **k)
    except (ValueError, TypeError):
        return True
    raise AssertionError('devia recusar: ' + repr(a)[:120])


def fake(k, h_alvo, rng):
    """entrada sintética: o dono escolheu k números e acertou exatamente h_alvo dos 6 do correto"""
    cor = rng.sample(range(1, 61), 6)
    dentro = rng.sample(cor, h_alvo)
    fora = rng.sample([x for x in range(1, 61) if x not in cor], k - h_alvo)
    return {'escolhidos': sorted(dentro + fora), 'correto': sorted(cor), 'crus': [], 'medido_em': ''}


# ------------------------------------------------------------------ estatística
@teste
def n01_distribuicao_exata():
    for k in range(1, 31):
        p = N.pmf_acertos(k)
        assert abs(sum(p) - 1) < 1e-12, k
        media = sum(h * x for h, x in enumerate(p))
        var = sum((h - media) ** 2 * x for h, x in enumerate(p))
        assert abs(media - N.esperado(k)) < 1e-12 and abs(var - N.variancia(k)) < 1e-12, k
    # conferido por enumeração completa numa faixa pequena (faixa 12, correto 3): igual à fórmula
    faixa, nc = 12, 3
    cor = {1, 2, 3}
    for k in (1, 2, 4, 5):
        cont = [0] * (nc + 1)
        for s in itertools.combinations(range(1, faixa + 1), k):
            cont[len(cor & set(s))] += 1
        tot = sum(cont)
        assert all(abs(cont[h] / tot - N.pmf_acertos(k, nc, faixa)[h]) < 1e-12 for h in range(nc + 1)), k
    # cauda da soma: duas leituras, conferida por convolução manual
    p6, p10 = N.pmf_acertos(6), N.pmf_acertos(10)
    manual = sum(p6[a] * p10[b] for a in range(7) for b in range(7) if a + b >= 3)
    assert abs(N.cauda_soma([6, 10], 3) - manual) < 1e-12
    assert N.cauda_soma([6], 0) == 1.0 and N.cauda_soma([6], 7) == 0.0


@teste
def n02_quem_chuta_fica_no_acaso_5000_cenarios():
    """5.000 'chutadores' de 50 leituras cada (250.000 leituras): a taxa de falso alarme tem de ficar ≤ 2% e o acerto médio bate com o esperado"""
    rng = random.Random(11)
    falsos = 0
    zs = []
    for _ in range(5000):
        ent = []
        for _ in range(50):
            k = rng.choice([6, 8, 10, 12, 15])
            e = fake(k, 0, rng)
            cor = set(e['correto'])
            e['escolhidos'] = sorted(rng.sample(range(1, 61), k))
            ent.append(e)
        r = N.medir(ent)
        zs.append(r['meus']['z'])
        falsos += r['acima']
    taxa = falsos / 5000
    assert taxa <= 0.02, taxa
    media_z = sum(zs) / len(zs)
    dp_z = (sum((z - media_z) ** 2 for z in zs) / len(zs)) ** 0.5
    assert abs(media_z) < 0.08 and 0.9 < dp_z < 1.1, (media_z, dp_z)


@teste
def n03_quem_enxerga_um_pouco_e_visto():
    """se o leitor realmente acerta mais do que o acaso (2 dos 6 sempre dentro dos 10 números), o placar tem de acusar com 30 leituras"""
    rng = random.Random(5)
    ok = 0
    for _ in range(400):
        ent = [fake(10, 2, rng) for _ in range(30)]
        ok += N.medir(ent)['acima']
    assert ok / 400 >= 0.95, ok / 400
    # e um acerto fraquinho (só 1 a mais a cada 3 leituras) não deve ser vendido como certeza com 12 leituras
    fraco = sum(N.medir([fake(10, 1 if i % 3 == 0 else 0, rng) for i in range(12)])['acima'] for _ in range(300))
    assert fraco / 300 < 0.5


@teste
def n04_sem_dados_suficientes_nao_afirma_nada():
    rng = random.Random(2)
    assert N.medir([])['n_medidas'] == 0 and not N.medir([])['acima']
    r = N.medir([fake(10, 6, rng) for _ in range(N.MIN_PARA_Z - 1)])           # acerto perfeito, mas poucas leituras
    assert not r['acima'] and 'sem dados suficientes' in r['texto'] and 'sem dados suficientes' in r['tendencia']['texto']
    r = N.medir([fake(10, 3, rng) for _ in range(N.MIN_PARA_TENDENCIA - 1)])
    assert 'sem dados suficientes' in r['tendencia']['texto']


@teste
def n05_tendencia_so_com_dados_e_sem_falso_alarme_grosseiro():
    rng = random.Random(9)
    sobe = 0
    for _ in range(200):
        ent = [dict(fake(10, 0, rng), medido_em=f'2026-12-01T00:{i:02d}') for i in range(30)] + [dict(fake(10, 2, rng), medido_em=f'2026-12-01T01:{i:02d}') for i in range(30)]
        sobe += 'melhor na segunda' in N.medir(ent)['tendencia']['texto']
    assert sobe / 200 > 0.95
    parado = 0
    for _ in range(500):
        ent = [dict(fake(10, 0, rng), medido_em=f'2026-12-01T{i // 60:02d}:{i % 60:02d}') for i in range(60)]
        parado += 'melhor na segunda' in N.medir(ent)['tendencia']['texto']
    assert parado / 500 < 0.15, parado / 500


# ------------------------------------------------------------------ ataque
@teste
def n06_entradas_hostis_sao_recusadas_e_nada_estraga():
    T = novo('d1')
    e = T.num_nova('doug', {'quantidade': 3, 'semente': 7})
    base = [[], [0], [61], [-1], [1, 1], ['x'], [1.5], [True], [None], [[1]], list(range(1, 32)), 'abc', 123, {'a': 1}, ['1; DROP TABLE x'], ['<b>1</b>'], [10 ** 30], [float('nan')]]
    for ruim in base:
        recusa(T.num_escolher, 'doug', e['id'], ruim)
    for ruim in ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 6, 7], [1, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 61], 'seis', None):
        recusa(T.num_correto, 'doug', e['id'], ruim)
    for ruim in ('../x', '', None, 'n' + '9' * 500, {'a': 1}):
        recusa(T.num_ver, 'doug', ruim)
    for ruim in ({'quantidade': 0}, {'quantidade': 21}, {'quantidade': 'abc'}, {'tipo_baralho': 'inexistente'}, {'cartas': 'texto'}, {'cartas': []}, {'cartas': ['m99']},
                 {'cartas': ['m00', 'm00']}, {'cartas': [{'id': '../../x'}]}, {'cartas': [None]}, {'cartas': list(range(30))}):
        recusa(T.num_nova, 'doug', ruim)
    assert [x for x in T.num_lista('doug')['entradas']][0]['escolhidos'] is None             # nada gravado pelos lixos
    assert T.num_escolher('doug', e['id'], ['7', 12, ' 33 '])['escolhidos'] == [7, 12, 33]      # números escritos como texto valem


@teste
def n07_so_o_dono_entra():
    T = novo('d2')
    T.salvar_pessoa({'id': 'ana', 'nome': 'Ana'})
    e = T.num_nova('doug', {'quantidade': 3})
    for pf in ('visitante', 'ana', '', None, 'DOUG', 'doug ', 'admin'):
        for chamada in (lambda: T.num_nova(pf, {'quantidade': 3}), lambda: T.num_ver(pf, e['id']), lambda: T.num_lista(pf), lambda: T.num_escolher(pf, e['id'], [1, 2]),
                        lambda: T.num_correto(pf, e['id'], [1, 2, 3, 4, 5, 6]), lambda: T.num_remover(pf, e['id'], 'x')):
            recusa(chamada)
    assert len(T.num_lista('doug')['entradas']) == 1


@teste
def n08_ordem_justa_e_trava_do_correto():
    T = novo('d3')
    e = T.num_nova('doug', {'quantidade': 4, 'semente': 3})
    recusa(T.num_correto, 'doug', e['id'], [1, 2, 3, 4, 5, 6])                       # correto antes dos números: recusado
    T.num_escolher('doug', e['id'], [5, 10, 15, 20, 25, 30])
    T.num_escolher('doug', e['id'], [5, 10, 15, 20, 25, 31])                         # pode corrigir antes do correto
    r = T.num_correto('doug', e['id'], [5, 10, 40, 41, 42, 43])
    assert r['acertos'] == 2 and r['k'] == 6 and abs(r['esperado'] - 0.6) < 1e-9, r
    recusa(T.num_escolher, 'doug', e['id'], [1, 2, 3])                                # depois do correto, travado
    pub = T.num_ver('doug', e['id'])
    assert pub['escolhidos'] == [5, 10, 15, 20, 25, 31] and pub['acertos'] == 2


@teste
def n09_trabalho_simultaneo_e_arquivo_estragado():
    T = novo('d4')
    erros = []

    def trabalha(i):
        try:
            for j in range(25):
                T.num_nova('doug', {'quantidade': 3, 'semente': i * 100 + j})
        except Exception as ex:
            erros.append(repr(ex))
    ths = [threading.Thread(target=trabalha, args=(i,)) for i in range(8)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    assert not erros, erros[:2]
    ent = T.num_lista('doug')['entradas']
    assert len(ent) == 200 and len({x['id'] for x in ent}) == 200
    caminho = os.path.join(T.dados, 'numeros.json')
    with open(caminho, 'r+', encoding='utf-8') as f:                                   # estraga o arquivo (corta no meio)
        f.truncate(os.path.getsize(caminho) // 2)
    assert isinstance(T.num_lista('doug')['entradas'], list)                           # não cai: usa a cópia .bak ou começa vazio
    T.num_nova('doug', {'quantidade': 3})                                              # e continua gravando


@teste
def n10_todas_as_cartas_e_leituras_de_cartas():
    for cid, inv in itertools.product(C.POR_ID, (False, True)):
        i = N.info_carta(cid, inv)
        assert 0 <= i['red9'] <= 9 and 0 <= i['red22'] <= 22 and i['sentido'] and i['nome']
    T = novo('d5')
    a = T.num_nova('doug', {'tipo_baralho': 'completo_78', 'quantidade': 10, 'semente': 99})
    b = T.num_nova('doug', {'tipo_baralho': 'completo_78', 'quantidade': 10, 'semente': 99})
    assert [c['id'] for c in a['cartas']] == [c['id'] for c in b['cartas']] and a['id'] != b['id']       # mesma semente, mesmas cartas
    rng = random.Random(1)
    for _ in range(1500):                                                                 # leituras aleatórias de vários baralhos e tamanhos
        tipo = rng.choice(list(__import__('taro.tipos_baralho', fromlist=['x']).TIPOS))
        n = rng.randint(1, 16)
        try:
            r = T.num_nova('doug', {'tipo_baralho': tipo, 'quantidade': n, 'invertidas': rng.random() < .5})
        except ValueError:                                                                # baralho menor que o pedido: recusa, tudo bem
            continue
        assert len(r['cartas']) == n and len({c['id'] for c in r['cartas']}) == n and r['resumo']['soma'] == sum(c['valor'] for c in r['cartas'])
    m = T.num_nova('doug', {'cartas': [{'id': 'm00', 'invertida': True}, 'copas_05']})
    assert [c['id'] for c in m['cartas']] == ['m00', 'copas_05'] and m['cartas'][0]['invertida']


@teste
def n11_fluxo_completo_com_300_leituras_e_placar():
    T = novo('d6')
    rng = random.Random(4)
    for i in range(300):
        r = T.num_nova('doug', {'quantidade': rng.randint(2, 8), 'semente': i})
        k = rng.choice([6, 8, 10])
        T.num_escolher('doug', r['id'], rng.sample(range(1, 61), k))
        if i % 3:
            res = T.num_correto('doug', r['id'], rng.sample(range(1, 61), 6))
            assert 0 <= res['acertos'] <= 6
    p = T.num_lista('doug')['placar']
    assert p['n_leituras'] == 300 and p['n_medidas'] == 200 and p['aguardando'] == 100
    assert p['meus']['n'] == 200 and 'crus' in p and p['tendencia']['texto']
    assert 0 <= p['meus']['p_exato'] <= 1
    rem = T.num_lista('doug')['entradas'][0]['id']
    recusa(T.num_remover, 'doug', rem, '')
    T.num_remover('doug', rem, 'teste')
    assert len(T.num_lista('doug')['entradas']) == 299 and T._ler_arq('numeros_removidos.json', {})['removidos'][0]['motivo'] == 'teste'


# ------------------------------------------------------------------ sigilo
@teste
def n12_a_finalidade_nao_aparece_escrita():
    proibidas = ('mega', 'sorteio', 'loteria', 'sena', 'lotof', 'quina', 'aposta', 'jogo de azar', 'prêmio', 'premio')
    for rel in ('web/numeros.js', 'web/index.html', 'taro/numeros.py'):
        txt = open(os.path.join(PROG, rel), encoding='utf-8').read().lower()
        if rel.endswith('index.html'):                                                   # só as linhas desta tela (o resto da página é de antes)
            txt = ' '.join(l for l in txt.splitlines() if 'numeros' in l)
        achou = [p for p in proibidas if p in txt]
        assert not achou, (rel, achou)
    T = novo('d7')
    T.num_nova('doug', {'quantidade': 3})
    assert 'numeros' not in json.dumps(T.inicio(), ensure_ascii=False).lower()          # a tela inicial não menciona o modo
    assert not [f for f in os.listdir(T.dados) if f.endswith('.pdf')]
    saida = os.path.join(TMP, 'saida_vazia')
    assert not os.path.exists(saida)                                                    # nada vai para a pasta de saída


@teste
def n13_servidor_so_dono_e_rotas():
    import subprocess
    import time
    import urllib.request
    import socket
    _s = socket.socket(); _s.bind(("127.0.0.1", 0)); porta = _s.getsockname()[1]; _s.close()   # porta livre (outra conversa já usou a 47996)
    env = dict(os.environ, TARO_PORTA=str(porta), TARO_DADOS=os.path.join(TMP, 'srv_dados'), TARO_SAIDA=os.path.join(TMP, 'srv_saida'), NUCLEO_GEP_DIR=os.path.join(TMP, 'gep_srv'), NUCLEO_SEM_EXPLORER='1')
    p = subprocess.Popen([sys.executable, os.path.join(PROG, 'main.py'), '--sem-janela'], env=env, cwd=PROG, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def post(corpo):
        req = urllib.request.Request(f'http://127.0.0.1:{porta}/api/taro', data=json.dumps(corpo).encode(), method='POST')
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode())
    try:
        for _ in range(100):
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{porta}/api/ping', timeout=1) as r:
                    if json.loads(r.read().decode()).get('aprende'):
                        break
            except Exception:
                pass
            time.sleep(0.2)
        s, r = post({'acao': 'num_nova', 'perfil': 'doug', 'dados': {'quantidade': 3, 'semente': 5}})
        assert s == 200 and len(r['cartas']) == 3, (s, r)
        s, x = post({'acao': 'num_nova', 'perfil': 'visitante', 'dados': {'quantidade': 3}})
        assert s != 200, x
        s, x = post({'acao': 'num_lista', 'perfil': 'qualquer'})
        assert s != 200, x
        s, x = post({'acao': 'num_escolher', 'perfil': 'doug', 'id': r['id'], 'numeros': [3, 9, 27, 40, 41, 55]})
        assert s == 200
        s, x = post({'acao': 'num_correto', 'perfil': 'doug', 'id': r['id'], 'numeros': [3, 9, 1, 2, 4, 5]})
        assert s == 200 and x['acertos'] == 2, x
        s, x = post({'acao': 'num_lista', 'perfil': 'doug'})
        assert s == 200 and x['placar']['n_medidas'] == 1
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()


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
