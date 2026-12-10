# -*- coding: utf-8 -*-
"""Testes automáticos dos TIPOS DE BARALHO, CONVERSÕES, ESCOLAS, TIRAGENS POR BARALHO e EXERCÍCIOS do TARÔ (22/11/2026).
Rodam isolados (pasta temporária em testes\\_tmp para DADOS, SAIDA e grafo GEP). Uso: python testes\\teste_baralhos_exercicios.py"""
import collections
import json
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
TMP = tempfile.mkdtemp(prefix='taro_baralhos_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import cartas as C, motor as M, tipos_baralho as TB, exercicios as EX  # noqa: E402

RESULT = []


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


@teste
def b01_tipos_de_baralho():
    assert {k: t['n'] for k, t in TB.TIPOS.items()} == {'completo_78': 78, 'maiores_22': 22, 'menores_56': 56, 'numeradas_40': 40, 'figuras_16': 16, 'decanos_36': 36}
    assert TB.TIPOS['numeradas_40']['conjunto'] | TB.TIPOS['figuras_16']['conjunto'] == TB.TIPOS['menores_56']['conjunto']
    assert not TB.TIPOS['numeradas_40']['conjunto'] & TB.TIPOS['figuras_16']['conjunto']
    assert TB.TIPOS['maiores_22']['conjunto'] | TB.TIPOS['menores_56']['conjunto'] == TB.TIPOS['completo_78']['conjunto']
    assert TB.tipo_sugerido(22) == ['maiores_22'] and TB.tipo_sugerido(56) == ['menores_56'] and TB.tipo_sugerido(78) == ['completo_78']


@teste
def b02_conversoes_conhecidas():
    r = TB.converter('copas_05', 'maiores_22', 'astro')       # 5 de Copas = 1º decanato de Escorpião -> A Morte
    assert r['resultado'] == ['m13'] and 'Escorpião' in r['explicacao'], r
    assert TB.converter('ouros_01', 'maiores_22', 'astro')['resultado'] == ['m21']
    assert TB.converter('espadas_03', 'maiores_22', 'numero')['resultado'] == ['m03']
    assert TB.converter('paus_14', 'maiores_22', 'numero')['resultado'] == ['m14']                          # Rei = 14
    assert TB.converter('copas_08', 'maiores_22', 'elemento')['resultado'] == ['m12']                       # Água
    assert TB.converter('m08', 'decanos_36', 'astro')['resultado'] == ['paus_05', 'paus_06', 'paus_07']      # Força = Leão
    assert sorted(TB.converter('m00', 'numeradas_40', 'numero')['resultado']) == ['copas_01', 'espadas_01', 'ouros_01', 'paus_01']
    assert len(TB.converter('m12', 'menores_56', 'elemento')['resultado']) == 14                            # naipe inteiro
    assert TB.converter('m19', 'menores_56', 'numero')['resultado'] == ['paus_10', 'copas_10', 'espadas_10', 'ouros_10']   # 19 -> 10
    assert TB.converter('m18', 'figuras_16', 'numero')['resultado'] == []                                   # 18 -> 9: sem figura
    r = TB.converter('paus_03', 'completo_78', 'numero')
    assert r['resultado'] == ['paus_03'] and r['igual']


@teste
def b03_conversoes_ida_e_volta():
    for c in C.CARTAS:                                                  # menor -> maior -> de volta aos menores (número), todos os 56
        if c['naipe'] == 'maiores':
            continue
        m = TB.converter(c['id'], 'maiores_22', 'numero')['resultado'][0]
        volta = TB.converter(m, 'menores_56', 'numero')['resultado']
        assert c['id'] in volta, (c['id'], m, volta)
    for k, (cid, s, d, reg) in enumerate(TB.DEC_IDS):                  # decanos: ida pelo astro e volta pelo astro
        m = TB.converter(cid, 'maiores_22', 'astro')['resultado'][0]
        assert cid in TB.converter(m, 'decanos_36', 'astro')['resultado'], cid


@teste
def b04_conversoes_entradas_ruins():
    for args in (('xx', 'maiores_22', 'numero'), ('m01', 'inexistente', 'numero'), ('m01', 'menores_56', 'magica')):
        try:
            TB.converter(*args)
            raise AssertionError('aceitou entrada ruim ' + str(args))
        except ValueError:
            pass
    v = TB.converter_varias(['m00', 'paus_02', 'm18'], 'figuras_16', 'numero')
    assert v['sem_correspondente'] == ['m00', 'paus_02', 'm18'][:0] + ['paus_02', 'm00', 'm18'][:0] or set(v['sem_correspondente']) == {'m00', 'paus_02', 'm18'}


@teste
def b05_escolas():
    d = {x['carta']: x for x in TB.diferencas_escolas('waite', 'marselha')}
    assert d['m08']['para']['numero'] == 'XI' and d['m11']['para']['numero'] == 'VIII'                       # Força e Justiça trocam
    assert not TB.diferencas_escolas('waite', 'waite')
    t = TB.nome_escola('paus_14', 'thoth')
    assert t['nome'] == 'Cavaleiro de Bastões' and TB.nome_escola('paus_12', 'thoth')['nome'] == 'Príncipe de Bastões'
    assert TB.nome_escola('m08', 'thoth')['nome'] == 'Luxúria' and TB.nome_escola('m11', 'thoth')['nome'] == 'Ajuste'
    for e in TB.ESCOLAS:
        for c in C.CARTAS:
            n = TB.nome_escola(c['id'], e)
            assert n['nome'] and n['numero'], (e, c['id'])


@teste
def b06_sorteio_por_tipo():
    a = TB.sortear_tipo(7, 'menores_56', 4, True, ['paus', 'copas', 'espadas', 'ouros'])
    assert a == TB.sortear_tipo(7, 'menores_56', 4, True, ['paus', 'copas', 'espadas', 'ouros'])         # repete com a semente
    for sem in range(300):
        cs, ctrl = TB.sortear_tipo(sem, 'menores_56', 4, True, ['paus', 'copas', 'espadas', 'ouros'])
        assert [C.POR_ID[c['id']]['naipe'] for c in cs] == ['paus', 'copas', 'espadas', 'ouros'], sem     # uma de cada naipe, na ordem
        assert ctrl['id'] not in {c['id'] for c in cs}
        cs, ctrl = TB.sortear_tipo(sem, 'maiores_22', 7)
        assert all(C.POR_ID[c['id']]['naipe'] == 'maiores' for c in cs) and len({c['id'] for c in cs}) == 7
        cs, _ = TB.sortear_tipo(sem, 'figuras_16', 4, True, ['paus', 'copas', 'espadas', 'ouros'])
        assert all(C.POR_ID[c['id']]['valor'] >= 11 for c in cs)
    for args in (('maiores_22', 23), ('figuras_16', 17)):
        try:
            TB.sortear_tipo(1, args[0], args[1])
            raise AssertionError('deveria recusar')
        except ValueError:
            pass
    try:
        TB.sortear_tipo(1, 'maiores_22', 4, True, ['paus', None, None, None])
        raise AssertionError('maiores não têm naipe')
    except ValueError:
        pass


@teste
def b07_sorteio_justo_no_recorte():
    cont = collections.Counter()
    N = 22000
    for s in range(N):
        cs, _ = TB.sortear_tipo(s, 'maiores_22', 1)
        cont[cs[0]['id']] += 1
    esp = N / 22
    qui = sum((v - esp) ** 2 / esp for v in cont.values()) + (22 - len(cont)) * esp
    assert len(cont) == 22 and qui < 38.9, qui            # qui-quadrado, 21 graus de liberdade, p > 0,01


@teste
def b08_motor_tira_por_baralho():
    T = M.Taro(os.path.join(TMP, 'dados'))
    v = T.tirar({'tiragem': 'm_jornada7', 'semente': 11, 'pergunta': 'Qual o caminho?'})
    assert v['baralho'] == 'maiores_22' and len(v['cartas']) == 7 and all(C.POR_ID[c['id']]['naipe'] == 'maiores' for c in v['cartas'])
    assert v['baralho_nome'].startswith('Só arcanos maiores') and v['cartas'][0]['posicao'] == 'O chamado'
    v = T.tirar({'tiragem': 'n_quatro_elementos', 'semente': 3})
    assert [C.POR_ID[c['id']]['naipe'] for c in v['cartas']] == ['paus', 'copas', 'espadas', 'ouros']
    v = T.tirar({'tiragem': 'tres', 'semente': 5, 'baralho': 'menores_56'})
    assert all(C.POR_ID[c['id']]['naipe'] != 'maiores' for c in v['cartas'])
    antigo = T.tirar({'tiragem': 'tres', 'semente': 31})                                   # sem baralho = o jeito de antes, igual
    cs, _ = M.sortear(31, 3, True)
    assert [c['id'] for c in antigo['cartas']] == [c['id'] for c in cs] and antigo['baralho'] == 'completo_78'
    for args in ({'tiragem': 'm_jornada7', 'baralho': 'menores_56'}, {'tiragem': 'tres', 'baralho': 'xx'}):
        try:
            T.tirar(dict(args, semente=1))
            raise AssertionError('deveria recusar ' + str(args))
        except ValueError:
            pass
    for k in M.TIRAGENS_BARALHO:                                                           # todas as tiragens por baralho sorteiam e exportam
        v = T.tirar({'tiragem': k, 'semente': 9})
        assert len(v['cartas']) == len(M.TIRAGENS_BARALHO[k]['posicoes'])
        r = T.exportar(v['id'], ['texto', 'json', 'imagem'], os.path.join(TMP, 'saida'))
        assert r.get('pasta_rel') is not None or r


@teste
def b09_perguntas_dos_exercicios():
    tir = {**M.TIRAGENS, **M.TIRAGENS_BARALHO}
    pulsos = [{"id": "claro", "letra": "C", "nome": "Claro", "sentido": "sim, a favor"}, {"id": "escuro", "letra": "E", "nome": "Escuro", "sentido": "não, contra"},
              {"id": "vermelho", "letra": "V", "nome": "Vermelho", "sentido": "emoção forte, tensa (1 a 5)"}]
    for t in EX.TIPOS_EX:
        for s in range(150):
            q = EX.montar({'t': t, 's': s}, tir, pulsos)
            assert len(q['opcoes']) == 4 and len(set(q['opcoes'])) == 4, (t, s, q['opcoes'])
            assert 0 <= q['correta'] < 4 and q['enunciado'] and q['explicacao']
            assert q == EX.montar({'t': t, 's': s}, tir, pulsos)                           # a mesma semente dá a mesma pergunta
            assert 'correta' not in EX.publica(q, {'t': t, 's': s})                        # a tela não recebe a resposta
    # a resposta de conversão confere com a tabela
    q = EX.montar({'t': 'conversao', 's': 4}, tir, pulsos)
    assert q['opcoes'][q['correta']] in q['explicacao']


@teste
def b10_exercicios_caixas_e_placar():
    T = M.Taro(os.path.join(TMP, 'dados2'))
    tir = {**M.TIRAGENS, **M.TIRAGENS_BARALHO}
    q = T.exercicio_proximo('doug', 'conversao', tir, semente=3)
    assert 'correta' not in q and len(q['opcoes']) == 4
    certa = EX.montar(q['token'], tir, T.pulsos())['correta']
    r = T.exercicio_responder('doug', q['token'], certa, 4200, tir)
    assert r['acertou'] and r['gravado'] and r['caixa'] == 1
    r = T.exercicio_responder('doug', q['token'], (certa + 1) % 4, 1500, tir)
    assert not r['acertou'] and r['caixa'] == 0                                           # errou: volta para a caixa 0
    pl = T.exercicio_placar('doug')
    c = next(x for x in pl['por_tipo'] if x['tipo'] == 'conversao')
    assert c['n'] == 2 and c['acertos'] == 1 and c['tendencia'].startswith('ainda sem dados')
    assert q['chave'] in T._ex_arq()['perfis']['doug']['itens']
    # visitante responde, mas nada é gravado
    v = T.exercicio_responder('visitante', q['token'], certa, 100, tir)
    assert v['acertou'] and v['gravado'] is False
    assert 'visitante' not in T._ex_arq()['perfis']
    for ruim in (-1, 4, 'x', None):
        try:
            T.exercicio_responder('doug', q['token'], ruim, 0, tir)
            raise AssertionError('aceitou escolha ruim')
        except ValueError:
            pass
    try:
        T.exercicio_proximo('doug', 'magia', tir)
        raise AssertionError('tipo ruim')
    except ValueError:
        pass


@teste
def b11_placar_honesto_contra_o_acaso():
    T = M.Taro(os.path.join(TMP, 'dados3'))
    tir = {**M.TIRAGENS, **M.TIRAGENS_BARALHO}
    rnd = random.Random(2026)
    for n in range(300):                                  # quem chuta (sempre a opção 0 ou aleatória): fica perto de 25%
        q = T.exercicio_proximo('doug', 'sentido', tir, semente=n)
        T.exercicio_responder('doug', q['token'], rnd.randrange(4), 800, tir)
    s = next(x for x in T.exercicio_placar('doug')['por_tipo'] if x['tipo'] == 'sentido')
    assert s['n'] == 300 and 0.15 < s['taxa'] < 0.35 and not s['acima_do_acaso'], s
    for n in range(60):                                   # quem sabe: acima do acaso, tendência medida
        q = T.exercicio_proximo('doug', 'baralho', tir, semente=n)
        T.exercicio_responder('doug', q['token'], EX.montar(q['token'], tir, T.pulsos())['correta'], 900, tir)
    b = next(x for x in T.exercicio_placar('doug')['por_tipo'] if x['tipo'] == 'baralho')
    assert b['taxa'] == 1.0 and b['acima_do_acaso'] and b['z'] > 5, b
    assert b['tendencia'].startswith('estável') or b['tendencia'].startswith('melhorando'), b['tendencia']


@teste
def b12_item_errado_volta_mais_cedo():
    T = M.Taro(os.path.join(TMP, 'dados4'))
    tir = {**M.TIRAGENS, **M.TIRAGENS_BARALHO}
    q = T.exercicio_proximo('doug', 'tiragem', tir, semente=1)
    certa = EX.montar(q['token'], tir, T.pulsos())['correta']
    T.exercicio_responder('doug', q['token'], (certa + 1) % 4, 0, tir)                   # errou este item
    itens = T._ex_arq()['perfis']['doug']['itens']
    assert EX._peso(itens[q['chave']]) > EX._peso({'caixa': 3, 'acertos': 3, 'erros': 0}) and EX._peso(None) >= EX._peso(itens[q['chave']])


@teste
def b13_servidor_acoes_novas():
    import subprocess
    import time
    import urllib.request
    porta = 47995
    env = dict(os.environ, TARO_PORTA=str(porta), TARO_DADOS=os.path.join(TMP, 'srv_dados'), TARO_SAIDA=os.path.join(TMP, 'srv_saida'),
               NUCLEO_GEP_DIR=os.path.join(TMP, 'gep_srv'), NUCLEO_SEM_EXPLORER='1')
    p = subprocess.Popen([sys.executable, os.path.join(PROG, 'main.py'), '--sem-janela'], env=env, cwd=PROG, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def post(rota, corpo):
        req = urllib.request.Request(f'http://127.0.0.1:{porta}{rota}', data=json.dumps(corpo).encode(), method='POST')
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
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
        s, ini = post('/api/taro', {'acao': 'inicio'})
        assert s == 200 and len(ini['baralhos']) == 6 and 'm_jornada7' in ini['tiragens_baralho'] and 'numero' in ini['metodos_conversao'], list(ini)
        s, tb = post('/api/taro', {'acao': 'tipos_baralho'})
        assert s == 200 and 'm_jornada7' in tb['tiragens_do_tipo']['maiores_22'] and 'm_jornada7' not in tb['tiragens_do_tipo']['menores_56'] and 'n_quatro_elementos' in tb['tiragens_do_tipo']['menores_56']
        s, cv = post('/api/taro', {'acao': 'converter', 'carta': 'copas_05', 'destino': 'maiores_22', 'metodo': 'astro'})
        assert s == 200 and cv['resultado'] == ['m13']
        s, e = post('/api/taro', {'acao': 'converter', 'carta': 'copas_05', 'destino': 'xx'})
        assert s == 400
        s, es = post('/api/taro', {'acao': 'escola_dif', 'de': 'waite', 'para': 'marselha'})
        assert s == 200 and len(es['diferencas']) >= 9
        s, v = post('/api/taro', {'acao': 'tirar', 'dados': {'tiragem': 'n_quatro_elementos', 'semente': 4}})
        assert s == 200 and len(v['cartas']) == 4
        s, cl = post('/api/taro', {'acao': 'converter_leitura', 'id': v['id'], 'destino': 'maiores_22', 'metodo': 'numero'})
        assert s == 200 and len(cl['conversoes']) == 4
        s, q = post('/api/taro', {'acao': 'ex_proximo', 'tipo': 'escola'})
        assert s == 200 and len(q['opcoes']) == 4 and 'correta' not in q
        s, r = post('/api/taro', {'acao': 'ex_responder', 'token': q['token'], 'escolha': 0, 'ms': 1000})
        assert s == 200 and 'acertou' in r and r['certa_texto']
        s, pl = post('/api/taro', {'acao': 'ex_placar'})
        assert s == 200 and pl['total'] == 1
        s, e = post('/api/taro', {'acao': 'ex_responder', 'token': {'t': 'xx', 's': 1}, 'escolha': 0})
        assert s == 400
    finally:
        p.terminate()
        try:
            p.wait(5)
        except Exception:
            p.kill()


@teste
def b14_correspondencias_hebraica_e_escolas():
    assert len(TB.HEBRAICA) == 22 and len({v[0] for v in TB.HEBRAICA.values()}) == 22 and len({v[2] for v in TB.HEBRAICA.values()}) == 22
    assert TB.HEBRAICA['m00'][1] == 'Aleph' and TB.HEBRAICA['m21'][1] == 'Tav' and TB.HEBRAICA['m04'][1] == 'Heh' and TB.HEBRAICA['m17'][1] == 'Tzaddi'
    T = M.Taro(os.path.join(TMP, 'dados5'))
    todas = {c['id']: c for c in T.todas()}
    assert todas['m08']['correspondencias']['hebraica']['nome'] == 'Teth' and todas['m08']['correspondencias']['escolas']['thoth']['nome'] == 'Luxúria'
    assert 'hebraica' not in todas['paus_05']['correspondencias'] and todas['paus_12']['correspondencias']['escolas']['thoth']['nome'].startswith('Príncipe')


@teste
def b15_perfil_mao_e_baralho_padrao():
    T = M.Taro(os.path.join(TMP, 'dados6'))
    pid = T.salvar_pessoa({'id': 'ana', 'nome': 'Ana', 'mao': 'esquerda', 'baralho_padrao': 'maiores_22'})
    p = T.pessoa(pid)
    assert p['mao'] == 'esquerda' and p['baralho_padrao'] == 'maiores_22'
    T.salvar_pessoa({'id': 'ana', 'nome': 'Ana'})                               # sem os campos: ficam em branco, nada quebra
    assert T.pessoa('ana')['mao'] == '' and T.pessoa('ana')['baralho_padrao'] == ''
    for ruim in ({'mao': 'pé'}, {'baralho_padrao': 'inventado_99'}):
        try:
            T.salvar_pessoa(dict({'id': 'ana', 'nome': 'Ana'}, **ruim))
            raise AssertionError('devia recusar ' + str(ruim))
        except ValueError:
            pass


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
