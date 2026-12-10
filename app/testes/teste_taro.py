# -*- coding: utf-8 -*-
"""Testes automáticos (críticos) do TARÔ. Rodam isolados: pasta temporária para DADOS, SAIDA e o grafo GEP
(nunca tocam E:\\NERAEL_GEP\\taro.gep.sqlite nem os dados reais). Claude, 20/11/2026.
Uso:  ..\\..\\..\\_NUCLEO_ROBOS\\.venv\\Scripts\\python.exe testes\\teste_taro.py"""
import collections
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
import xml.etree.ElementTree as ET

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)              # temporários no E:, nunca no C:
TMP = tempfile.mkdtemp(prefix='taro_teste_', dir=os.path.join(AQUI, '_tmp'))
os.environ['NUCLEO_GEP_DIR'] = os.path.join(TMP, 'gep')          # antes de importar o núcleo
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)

from taro import cartas as C, motor as M, desenho as D, astral_ponte as A, gep_taro as G  # noqa: E402
import nucleo_app  # noqa: E402

RESULT = []


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


@teste
def t01_banco_78_cartas():
    assert len(C.CARTAS) == 78
    assert len({c['id'] for c in C.CARTAS}) == 78 and len({c['nome'] for c in C.CARTAS}) == 78
    cont = collections.Counter(c['naipe'] for c in C.CARTAS)
    assert cont == {'maiores': 22, 'paus': 14, 'copas': 14, 'espadas': 14, 'ouros': 14}, cont
    for c in C.CARTAS:
        assert c['normal'].strip() and c['invertido'].strip() and c['normal'] != c['invertido'], c['id']
        assert c['sim_nao'] in ('sim', 'nao', 'talvez'), c['id']
    assert sum(1 for c in C.CARTAS if c['astro']) == 22 + 4 * 10       # maiores + ás e 2..10 de cada naipe


@teste
def t02_tabela_igual_a_do_astral():
    assert A.astral_ligado(), 'ASTRAL não carregou: ' + A.ERRO_ASTRAL
    assert C.DECANATOS == A._T.DEC, 'decanatos diferentes do ASTRAL'
    for s, mid in enumerate(C.MAIOR_DO_SIGNO):
        assert A._T.MAIORES[s][0] == C.POR_ID[mid]['nome'], (s, mid)
    for cid, (pl_nome, _) in {'mer': ('O Mago', 'I'), 'ven': ('A Imperatriz', 'III'), 'sol': ('O Sol', 'XIX')}.items():
        assert A._T.PLANETA_MAIOR[cid][0] == pl_nome


@teste
def t03_sorteio_repetivel_e_sem_repeticao():
    for s in (0, 1, 42, 999_999_999, 123456789012 % 10 ** 12):
        a = M.sortear(s, 10)
        b = M.sortear(s, 10)
        assert a == b, 'mesma semente deu cartas diferentes'
        ids = [c['id'] for c in a[0]]
        assert len(set(ids)) == 10
        assert a[1]['id'] not in ids and 0 <= a[1]['ordem'] <= 10
    assert M.sortear(1, 3) != M.sortear(2, 3)
    assert all(not c['invertida'] for c in M.sortear(5, 10, invertidas=False)[0])


@teste
def t04_sorteio_justo():
    n = 30000
    cont = collections.Counter()
    inv = 0
    for s in range(n):
        cs, _ = M.sortear(s, 1)
        cont[cs[0]['id']] += 1
        inv += cs[0]['invertida']
    esperado = n / 78
    qui = sum((cont[c['id']] - esperado) ** 2 / esperado for c in C.CARTAS)
    assert qui < 130, f'qui-quadrado alto demais: {qui:.1f} (77 graus de liberdade; 130 ≈ p<0,0002)'
    assert abs(inv / n - 0.5) < 0.02, inv / n


@teste
def t05_sim_nao():
    sol, lua, sac = C.POR_ID['m19'], C.POR_ID['m18'], C.POR_ID['m02']
    assert C.resposta_sim_nao(sol, False) == 'sim' and C.resposta_sim_nao(sol, True) == 'talvez'
    assert C.resposta_sim_nao(lua, False) == 'nao' and C.resposta_sim_nao(lua, True) == 'nao'
    assert C.resposta_sim_nao(sac, False) == 'talvez' and C.resposta_sim_nao(sac, True) == 'nao'
    r = M.Taro._sim_nao([{'id': 'm19', 'invertida': False}, {'id': 'm17', 'invertida': False}, {'id': 'm18', 'invertida': False}])
    assert r['resposta'] == 'sim', r
    r = M.Taro._sim_nao([{'id': 'm19', 'invertida': False}, {'id': 'm18', 'invertida': False}, {'id': 'm02', 'invertida': False}])
    assert r['resposta'] == 'talvez', r


@teste
def t06_desenhos_validos():
    for c in C.CARTAS:
        ET.fromstring(D.svg_carta(c['id']))
    ET.fromstring(D.svg_verso())


class FalsoGEP:
    """faz o papel do fio GEP do núcleo e guarda os pedidos (para conferir o que o motor mandaria aprender)."""
    def __init__(self):
        self.pedidos = []

    def pedir(self, p):
        self.pedidos.append(p)
        return {'episodio': f'taro:ep_{len(self.pedidos)}', 'nos': []} if p['acao'] == 'episodio' else {'feito': True}


@teste
def t07_motor_tiragem_historico_semente():
    T = M.Taro(os.path.join(TMP, 'd07'), FalsoGEP())
    for t, n in (('uma', 1), ('tres', 3), ('cruz_celta', 10), ('sim_nao', 3)):
        v = T.tirar({'tiragem': t, 'pergunta': 'Teste?', 'tema': 'amor'})
        assert len(v['cartas']) == n and 'controle' not in v, t
        assert all(c['svg'].startswith('<svg') and c['posicao'] for c in v['cartas'])
    v1 = T.tirar({'tiragem': 'cruz_celta', 'semente': '777'})
    v2 = T.tirar({'tiragem': 'cruz_celta', 'semente': 777, 'repete': v1['id']})
    assert [(c['id'], c['invertida']) for c in v1['cartas']] == [(c['id'], c['invertida']) for c in v2['cartas']]
    assert v2['repete'] == v1['id'] and v1['id'] != v2['id']
    assert len(T.lista()) == 6
    for ruim in ({'tiragem': 'nada'}, {'tiragem': 'uma', 'semente': 'abc'}, {'tiragem': 'uma', 'semente': -1}):
        try:
            T.tirar(ruim)
            raise AssertionError('aceitou entrada ruim: %r' % ruim)
        except ValueError:
            pass


@teste
def t08_carta_do_dia_uma_por_dia_e_pessoa():
    T = M.Taro(os.path.join(TMP, 'd08'))
    a = T.tirar({'tiragem': 'do_dia'})
    b = T.tirar({'tiragem': 'do_dia'})
    assert a['id'] == b['id'] and len(T.historico()) == 1
    pid = T.salvar_pessoa({'nome': 'Ana', 'nascimento': '1990-04-15'})
    c = T.tirar({'tiragem': 'do_dia', 'pessoa': pid})
    assert c['id'] != a['id'] and c['semente'] == M.semente_do_dia(pid, datetime.date.today().isoformat())


@teste
def t09_retorno_com_controle():
    g = FalsoGEP()
    T = M.Taro(os.path.join(TMP, 'd09'), g)
    v = T.tirar({'tiragem': 'tres', 'semente': 4242, 'tema': 'trabalho'})
    it = T.retorno_itens(v['id'])
    assert len(it['itens']) == 4 and not it['ja_respondido']
    _, ctrl = M.sortear(4242, 3)
    textos = [i['texto'] for i in it['itens']]
    assert textos[ctrl['ordem']] == C.sentido(C.POR_ID[ctrl['id']], ctrl['invertida'])
    for ruim in (['sim'] * 3, ['sim', 'talvez', 'nao', 'sim'], 'sim'):
        try:
            T.gravar_retorno(v['id'], ruim)
            raise AssertionError('aceitou retorno ruim')
        except ValueError:
            pass
    resp = ['nao'] * 4
    resp[ctrl['ordem']] = 'sim'                                     # só o controle "fez sentido"
    n_antes = len(g.pedidos)
    r = T.gravar_retorno(v['id'], resp)
    assert r['controle']['nome'] == C.POR_ID[ctrl['id']]['nome'] and r['controle']['resposta'] == 'sim'
    assert r['nota'] == 0.0
    st = T.estatisticas()['geral']
    assert st['retornos'] == 1 and st['taxa_reais'] == 0.0 and st['taxa_controle'] == 1.0
    novos = g.pedidos[n_antes:]
    assert sum(1 for p in novos if p['acao'] == 'feedback') == 5        # 3 cartas + controle + leitura
    assert all(p['origem'] == 'douglas_feedback' for p in novos)
    assert 'controle' in T.ver(v['id'])
    try:
        T.gravar_retorno(v['id'], resp)
        raise AssertionError('deixou responder duas vezes')
    except ValueError:
        pass


@teste
def t10_astral_ligacao():
    r = A.cartas_do_sol('1990-04-15', '12:00')
    assert r['signo'] == 'Áries' and r['decanato'] == 3 and r['menor'] == 'paus_04' and r['maior'] == 'm04', r
    r = A.cartas_do_sol('1985-08-10')
    assert r['signo'] == 'Leão' and r['decanato'] == 2 and r['menor'] == 'paus_06' and r['maior'] == 'm08', r
    # a conta própria (reserva) e a do ASTRAL concordam
    d = datetime.date(1950, 1, 1)
    pior = 0
    while d.year < 2045:
        jd = A._jd(d.year, d.month, d.day, 15.0)
        pior = max(pior, abs(((A._sol_proprio(jd) - A._E.posicoes(jd)['sol'][0]) + 180) % 360 - 180))
        d += datetime.timedelta(days=97)
    assert pior < 0.03, f'diferença {pior:.4f}°'
    T = M.Taro(os.path.join(TMP, 'd10'))
    pid = T.salvar_pessoa({'nome': 'Doug teste', 'nascimento': '1990-04-15', 'hora': '08:30'})
    x = T.astral({'pessoa': pid})
    assert x['maior']['nome'] == 'O Imperador' and x['menor']['nome'] == '4 de Paus' and x['astral_ligado']
    for ruim in ({'nome': '', 'nascimento': '1990-01-01'}, {'nome': 'X', 'nascimento': '15/04/1990'}, {'nome': 'X', 'nascimento': '1990-01-01', 'hora': '25:00'}):
        try:
            T.salvar_pessoa(ruim)
            raise AssertionError('aceitou pessoa ruim')
        except ValueError:
            pass


@teste
def t11_exportar():
    T = M.Taro(os.path.join(TMP, 'd11'))
    T.salvar_meu_sentido('m19', False, 'meu sol: dia bom')
    v = T.tirar({'tiragem': 'cruz_celta', 'semente': 19, 'pergunta': 'Mudo de emprego & <cidade>?'})
    r = T.exportar(v['id'], None, os.path.join(TMP, 'saida11'))
    assert sorted(r['arquivos']) == ['leitura.json', 'leitura.svg', 'leitura.txt', 'whatsapp.txt']
    p = r['pasta']
    j = json.load(open(os.path.join(p, 'leitura.json'), encoding='utf-8'))
    assert j['semente'] == 19 and len(j['cartas']) == 10 and 'controle' not in j
    ET.parse(os.path.join(p, 'leitura.svg'))
    zap = open(os.path.join(p, 'whatsapp.txt'), encoding='utf-8').read()
    assert all(c['nome'] in zap for c in v['cartas'])
    txt = open(os.path.join(p, 'leitura.txt'), encoding='utf-8').read()
    assert 'Semente: 19' in txt and '<cidade>' in txt
    r2 = T.exportar(v['id'], ['texto'], os.path.join(TMP, 'saida11b'))
    assert r2['arquivos'] == ['leitura.txt']


@teste
def t12_arquivo_estragado_usa_copia():
    pasta = os.path.join(TMP, 'd12')
    T = M.Taro(pasta)
    T.tirar({'tiragem': 'uma', 'semente': 1})
    T.tirar({'tiragem': 'uma', 'semente': 2})
    with open(os.path.join(pasta, 'historico.json'), 'w', encoding='utf-8') as f:
        f.write('{quebrado')
    assert len(T.historico()) == 1           # volta para a cópia .bak (a gravação anterior)


@teste
def t13_grafo_gep_contrato():
    from taro.motor import TIRAGENS, TEMAS
    assert G.semear(TIRAGENS, list(TEMAS)) is True
    assert G.semear(TIRAGENS, list(TEMAS)) is False                   # não duplica
    fio = nucleo_app.FioGEP('tarot', 'V1')
    fio.start()
    for _ in range(50):
        if fio.ok or fio.erro:
            break
        time.sleep(0.1)
    assert fio.ok, fio.erro
    T = M.Taro(os.path.join(TMP, 'd13'), fio)
    v = T.tirar({'tiragem': 'tres', 'semente': 31, 'tema': 'amor'})
    assert v['episodio'], 'leitura não virou episódio'
    T.gravar_retorno(v['id'], ['sim', 'sim', 'sim', 'nao'])
    fio.fila.put((None, None))
    fio.join(5)
    import sqlite3
    arq = G.caminho()
    con = sqlite3.connect(arq)
    n_cartas = con.execute("SELECT COUNT(*) FROM gep_nos WHERE camada='cartas'").fetchone()[0]
    reforco = con.execute("SELECT COUNT(*) FROM gep_arestas WHERE tipo='coativacao' AND sucessos>0 AND "
                          "(de IN (SELECT id FROM gep_nos WHERE camada='cartas') OR para IN (SELECT id FROM gep_nos WHERE camada='cartas'))").fetchone()[0]
    origens = {o for (o,) in con.execute('SELECT DISTINCT origem FROM gep_episodios')}
    con.close()
    assert n_cartas == 78 and reforco > 0 and origens <= {'uso_programa', 'douglas_feedback'}, (n_cartas, reforco, origens)
    sys.path.insert(0, G.GEP_DIR)
    val = subprocess.run([sys.executable, os.path.join(G.GEP_DIR, 'validar_gep.py'), arq], capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert 'PASSOU' in val.stdout.strip().splitlines()[-1], val.stdout[-800:] + val.stderr[-800:]


from taro import treino as TR  # noqa: E402


@teste
def t15_bloco_trancado_equilibrado():
    import random
    b = TR.novo_bloco('doug', 'sim_nao', 20, 'normal')
    alvos = [t['alvo'] for t in b['tentativas']]
    assert alvos.count('sim') == 10 and alvos.count('nao') == 10
    v = TR.vista_bloco(b)
    assert all('alvo' not in t and 'sal' not in t for t in v['tentativas']) and 'semente_alvos' not in v['contrato']
    for t in b['tentativas']:
        assert TR.impressao(b['id'], t['n'], t['alvo'], t['sal']) == t['impressao']
    for ruim in ((2, 'sim', 3), (1, 'talvez', 3), (1, 'sim', 9)):
        try:
            TR.selar_palpite(b, ruim[0], ruim[1], ruim[2], '', 3, 0, [])
            raise AssertionError('aceitou %r' % (ruim,))
        except ValueError:
            pass
    t = TR.selar_palpite(b, 1, 'sim', 4, 'nota', 3.5, 0, [{'id': 'm02', 'invertida': True, 'pulso': 'vermelho', 'intensidade': 4}])
    assert t['acertou'] == (t['alvo'] == 'sim') and t['cartas'][0]['intensidade'] == 4
    try:
        TR.selar_palpite(b, 1, 'nao', 4, '', 3, 0, [])
        raise AssertionError('deixou trocar o palpite selado')
    except ValueError:
        pass
    r = TR.fechar_bloco(b, 'cansado')
    assert r['estado'] == 'incompleto' and r['feitas'] == 1
    d = TR.novo_bloco('doug', 'dado', 30, 'descansado')
    assert collections.Counter(t['alvo'] for t in d['tentativas']) == {str(i): 5 for i in range(1, 7)}
    for tipo, n in (('naipe', 20), ('arcano', 22), ('carta', 10)):
        x = TR.novo_bloco('doug', tipo, n, 'normal')
        assert all(t['alvo'] in TR.TIPOS[tipo]['opcoes'] for t in x['tentativas'])


@teste
def t16_teste_de_honestidade_chute():
    """10.000 blocos de chute puro: o programa precisa dizer 'igual ao acaso' em pelo menos 95% (regra do desenho)."""
    import random
    rng = random.Random(2026)
    dentro = 0
    N = 10000
    for _ in range(N):
        alvos = ['sim'] * 10 + ['nao'] * 10
        rng.shuffle(alvos)
        k = sum(1 for a in alvos if rng.choice(('sim', 'nao')) == a)
        lo, hi = TR.faixa95(20, 0.5)
        dentro += lo <= k <= hi
    assert dentro / N >= 0.95, dentro / N
    assert abs(TR.p_valor_binomial(0, 20, 0.5) - 1.0) < 1e-12 and abs(TR.p_valor_binomial(20, 20, 0.5) - 0.5 ** 20) < 1e-15
    assert abs(TR.nota_pelo_acaso(True, 0.5) - 0.75) < 1e-9 and abs(TR.nota_pelo_acaso(False, 1 / 6) - (0.5 - 1 / 12)) < 1e-9


@teste
def t17_sem_repor_conta():
    c = TR.chances_sem_repor([])
    assert c['restam'] == 78 and abs(c['prox_maior'] - 22 / 78) < 1e-4
    fora = ['m00', 'm01', 'copas_01', 'copas_02']
    c = TR.chances_sem_repor(fora)
    assert c['restam'] == 74 and abs(c['prox_maior'] - 20 / 74) < 1e-4
    import math
    assert abs(c['copas_em_2'] - (1 - math.comb(74 - 12, 2) / math.comb(74, 2))) < 1e-4
    # simulação: a conta bate com o sorteio de verdade
    import random
    rng = random.Random(7)
    resto = [x['id'] for x in C.CARTAS if x['id'] not in fora]
    hits = sum(1 for _ in range(40000) if any(C.POR_ID[y]['naipe'] == 'copas' for y in rng.sample(resto, 2)))
    assert abs(hits / 40000 - c['copas_em_2']) < 0.01


@teste
def t18_mesa_livre_selar_conferir_e_visitante():
    T = M.Taro(os.path.join(TMP, 'd18'), FalsoGEP())
    m = T.salvar_mesa('doug', {'pergunta': 'Vou receber a resposta até sexta?', 'cartas': [
        {'id': 'm06', 'x': 10, 'y': 20, 'pulso': 'claro'}, {'id': 'ouros_05', 'x': 150, 'y': 20, 'pulso': 'escuro'},
        {'id': 'm16', 'invertida': True, 'giro': 90, 'pulso': 'vermelho', 'intensidade': 4, 'nota': 'aperto no peito'}]})
    assert m['chances']['restam'] == 75 and len(T.mesa('doug')['cartas']) == 3
    e = T.embaralhei('doug')
    assert e['chances']['restam'] == 75                     # as 3 da mesa continuam fora
    for ruim in ({'palpite': 'talvez', 'conferir_em': datetime.date.today().isoformat()}, {'palpite': 'sim', 'conferir_em': '2000-01-01'}):
        try:
            T.guardar_mesa('doug', True, ruim)
            raise AssertionError('selou com dado ruim')
        except ValueError:
            pass
    s = T.guardar_mesa('doug', True, {'palpite': 'sim', 'conferir_em': datetime.date.today().isoformat()})
    assert s['impressao'] and s['selado']
    amanha = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    s2 = T.guardar_mesa('doug', True, {'palpite': 'nao', 'conferir_em': amanha})
    try:
        T.conferir(s2['id'], 'caiu')
        raise AssertionError('conferiu antes da data')
    except ValueError:
        pass
    T.conferir(s['id'], 'caiu')
    pr = {x['serie']: x for x in T.precisao('doug')}
    assert pr['vida']['n'] == 1 and pr['vida']['acertos'] == 1
    ag = T.agenda('doug', '')
    assert len(ag['pendentes']) == 1 and ag['pendentes'][0]['id'] == s2['id'] and not ag['pendentes'][0]['pode']
    T.guardar_mesa('doug', False, {})
    assert len(T._ler_arq('diario.json', {'diario': []})['diario']) == 1
    # visitante: vê, mas não grava
    v = T.tirar({'tiragem': 'tres', 'pessoa': 'visitante'})
    assert v['visitante'] and all(l['id'] != v['id'] for l in T.historico())
    for f in (lambda: T.iniciar_bloco('visitante', {'tipo': 'sim_nao', 'cansaco': 'normal'}), lambda: T.guardar_mesa('visitante', False, {})):
        try:
            f()
            raise AssertionError('visitante gravou')
        except ValueError:
            pass
    assert not os.path.exists(os.path.join(TMP, 'd18', 'mesa_visitante.json'))


@teste
def t19_bloco_pelo_motor_e_grafo_do_treino():
    g = FalsoGEP()
    T = M.Taro(os.path.join(TMP, 'd19'), FalsoGEP(), g)
    b = T.iniciar_bloco('doug', {'tipo': 'dado', 'tamanho': 6, 'cansaco': 'normal'})
    try:
        T.iniciar_bloco('doug', {'tipo': 'sim_nao', 'cansaco': 'normal'})
        raise AssertionError('abriu dois blocos ao mesmo tempo')
    except ValueError:
        pass
    for n in range(1, 4):
        r = T.selar('doug', {'n': n, 'palpite': '3', 'confianca': 2, 'tempo_s': 2})
    fb = [p for p in g.pedidos if p['acao'] == 'feedback']
    assert len(fb) == 3 and all(abs(p['nota'] - TR.nota_pelo_acaso(p['texto'].startswith('acertou'), 1 / 6)) < 1e-9 for p in fb)
    assert T.ver_bloco('doug')['feitas'] == 3           # retomada: o bloco aberto continua de onde parou
    r = T.fechar('doug', 'normal')
    assert r['estado'] == 'incompleto' and r['feitas'] == 3
    assert T.ver_bloco('doug') is None and len(T.lista_blocos('doug')) == 1


from taro import acervo as AC, baralhos as BR  # noqa: E402


@teste
def t20_acervo_tiragens_areas_perguntas():
    assert len(AC.TIRAGENS) == 31 and len([k for k in M.TIRAGENS if not k.startswith("exp_")]) == 32
    assert all(len(set(p)) == len(p) and p for _, _, p in AC.TIRAGENS.values())
    for c in C.CARTAS:
        for inv in (False, True):
            a = AC.sentidos_area(c['id'], inv)
            assert all(a[k].strip() for k in ('geral', 'amor', 'trabalho', 'dinheiro', 'bem_estar', 'espiritual')), c['id']
    ps = AC.perguntas()
    assert len(ps) >= 40 and len({p['id'] for p in ps}) == len(ps)
    T = M.Taro(os.path.join(TMP, 'd20'))
    for k in AC.TIRAGENS:                                   # todas as 31 tiragens sorteiam e exportam imagem válida
        v = T.tirar({'tiragem': k, 'semente': 7})
        assert len(v['cartas']) == len(AC.TIRAGENS[k][2]) and v['cartas'][0]['areas']['amor']
        ET.fromstring(T.svg_tiragem(v['id']))
    b = TR.novo_bloco('doug', 'zener', 25, 'normal')
    assert collections.Counter(t['alvo'] for t in b['tentativas']) == {z: 5 for z in TR.TIPOS['zener']['opcoes']}
    assert TR.novo_bloco('doug', 'dezena', 10, 'normal')['acaso'] == 1 / 60


@teste
def t21_baralhos_so_leitura_e_trava():
    pasta = os.path.join(TMP, 'baralhos')
    os.makedirs(os.path.join(pasta, 'Meu Deck', 'sub'))
    jpg = b'\xff\xd8\xff\xe0' + b'0' * 100
    open(os.path.join(pasta, 'Meu Deck', 'a.jpg'), 'wb').write(jpg)
    open(os.path.join(pasta, 'Meu Deck', 'sub', 'b copia.jpg'), 'wb').write(jpg)
    open(os.path.join(pasta, 'Meu Deck', 'falso.png'), 'wb').write(b'nao sou imagem')
    open(os.path.join(pasta, 'Meu Deck', 'c.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + b'1' * 50)
    antes = {f: os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(pasta) for f in fs}
    BR.PASTA = pasta
    lst = BR.listar()
    assert lst['existe'] and lst['baralhos'][0]['imagens'] == 4
    ab = BR.abrir('Meu Deck', {'c.png': 'm19'})
    assert len(ab['arquivos']) == 3 and ab['nao_imagem'] == ['falso.png'] and len(ab['copias']) == 1 and ab['ligadas'] == 1 and len(ab['faltam']) == 77
    for ruim in (('..', 'x.jpg'), ('Meu Deck', '../../segredo.txt'), ('Meu Deck', 'falso.png')):
        try:
            BR.caminho_imagem(*ruim)
            raise AssertionError('serviu caminho ruim %r' % (ruim,))
        except ValueError:
            pass
    assert antes == {f: os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(pasta) for f in fs}   # nada mudou na pasta
    BR.TRAVAS = os.path.join(TMP, 'travas')
    ok1, _ = BR.pegar_trava({'programa': 'tarot', 'perfil': 'doug', 'sessao': 'A'})
    ok2, t2 = BR.pegar_trava({'programa': 'lab30', 'perfil': 'doug', 'sessao': 'B'})
    assert ok1 and not ok2 and t2['sessao'] == 'A'
    ok3, _ = BR.pegar_trava({'programa': 'tarot', 'perfil': 'doug', 'sessao': 'A'})        # a mesma sessão renova
    ok4, t4 = BR.pegar_trava({'programa': 'lab30', 'perfil': 'doug', 'sessao': 'B'}, forcar=True)
    assert ok3 and ok4 and t4['sessao'] == 'B'
    j = json.load(open(BR._arq_trava(), encoding='utf-8'))
    j['sinal'] = '2000-01-01T00:00:00'
    json.dump(j, open(BR._arq_trava(), 'w', encoding='utf-8'))
    assert BR.ler_trava() is None                                                           # trava velha não vale
    assert BR.soltar_trava('B') is False


@teste
def t22_senha_de_perfil():
    T = M.Taro(os.path.join(TMP, 'd22'))
    pid = T.salvar_pessoa({'nome': 'M.', 'senha': 'lua123'})
    bruto = open(os.path.join(TMP, 'd22', 'pessoas.json'), encoding='utf-8').read()
    assert 'lua123' not in bruto and T.tem_senha(pid)
    assert T.conferir_senha(pid, 'lua123') and not T.conferir_senha(pid, 'errada')
    assert all('senha' not in p for p in T.perfis()) and next(p for p in T.perfis() if p['id'] == pid)['protegido']
    T.salvar_pessoa({'id': pid, 'nome': 'M. renomeada'})                                   # editar sem senha mantém a senha
    assert T.conferir_senha(pid, 'lua123')
    try:
        T.salvar_pessoa({'nome': 'X', 'senha': '12'})
        raise AssertionError('aceitou senha curta')
    except ValueError:
        pass
    for ruim in ((pid, ''), ('doug', 'qualquer')):
        try:
            T.apagar_pessoa(*ruim)
            raise AssertionError('apagou sem motivo ou o dono')
        except ValueError:
            pass
    T.apagar_pessoa(pid, 'teste')
    assert json.load(open(os.path.join(TMP, 'd22', 'perfis_apagados.json'), encoding='utf-8'))['apagados'][0]['motivo'] == 'teste'


def _post(porta, rota, corpo):
    req = urllib.request.Request(f'http://127.0.0.1:{porta}{rota}', data=json.dumps(corpo).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or '{}')


@teste
def t14_programa_servidor_ponta_a_ponta():
    porta = 47994
    env = dict(os.environ, TARO_PORTA=str(porta), TARO_DADOS=os.path.join(TMP, 'srv_dados'), TARO_SAIDA=os.path.join(TMP, 'srv_saida'),
               NUCLEO_GEP_DIR=os.path.join(TMP, 'gep_srv'), NUCLEO_SEM_EXPLORER='1')
    p = subprocess.Popen([sys.executable, os.path.join(PROG, 'main.py'), '--sem-janela'], env=env, cwd=PROG,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{porta}/api/ping', timeout=1) as r:
                    ping = json.loads(r.read().decode())
                if ping.get('aprende'):
                    break
            except Exception:
                pass
            time.sleep(0.2)
        assert ping['app'] == 'tarot' and ping['aprende'], ping
        with urllib.request.urlopen(f'http://127.0.0.1:{porta}/', timeout=5) as r:
            assert 'TARÔ' in r.read().decode('utf-8')
        for arq in ('app.js', 'estilo.css'):
            with urllib.request.urlopen(f'http://127.0.0.1:{porta}/{arq}', timeout=5) as r:
                assert r.status == 200
        s, ini = _post(porta, '/api/taro', {'acao': 'inicio'})
        assert s == 200 and len([k for k in ini['tiragens'] if not k.startswith('exp_')]) == 32 and ini['astral_ligado'], ini.get('erro_astral')
        s, v = _post(porta, '/api/taro', {'acao': 'tirar', 'dados': {'tiragem': 'tres', 'semente': 5, 'pergunta': 'Vai dar certo?'}})
        assert s == 200 and len(v['cartas']) == 3
        s, it = _post(porta, '/api/taro', {'acao': 'retorno_itens', 'id': v['id']})
        s, r = _post(porta, '/api/taro', {'acao': 'gravar_retorno', 'id': v['id'], 'respostas': ['sim', 'parte', 'nao', 'sim']})
        assert s == 200 and r['controle']['nome'], r
        s, ap = _post(porta, '/api/taro', {'acao': 'aprendizado'})
        g0 = ap['grafos'][0]
        assert s == 200 and ap['aprende'] and g0['nome'] == 'tarot' and g0['nos'] >= 78 and ap['estatistica']['retornos'] == 1, ap
        assert g0['ligacoes'], 'nenhuma ligação reforçada apareceu'
        # treino medido de ponta a ponta pelo servidor
        s, b = _post(porta, '/api/taro', {'acao': 'iniciar_bloco', 'dados': {'tipo': 'sim_nao', 'tamanho': 6, 'cansaco': 'normal'}})
        assert s == 200 and b['proxima'] == 1 and 'alvo' not in b['tentativas'][0], b
        for n in range(1, 7):
            s, r = _post(porta, '/api/taro', {'acao': 'selar', 'dados': {'n': n, 'palpite': 'sim', 'confianca': 3, 'tempo_s': 4.2,
                                                                         'cartas': [{'id': 'm19', 'pulso': 'claro'}]}})
            assert s == 200 and r['tentativa']['alvo'] in ('sim', 'nao'), r
        s, fim = _post(porta, '/api/taro', {'acao': 'fechar_bloco', 'cansaco': 'cansado'})
        assert s == 200 and fim['estado'] == 'completo' and fim['acertos'] == 3, fim      # 3 SIM e 3 NÃO: chutar só SIM acerta 3
        s, ap = _post(porta, '/api/taro', {'acao': 'aprendizado'})
        g1 = ap['grafos'][1]
        assert g1['nome'] == 'motor_treino' and g1['episodios'] == 6 and g1['ligacoes'], g1
        s, pr = _post(porta, '/api/taro', {'acao': 'precisao'})
        assert any(x['serie'] == 'sim_nao' and x['n'] == 6 for x in pr['series'])
        s, e = _post(porta, '/api/taro', {'acao': 'iniciar_bloco', 'perfil': 'visitante', 'dados': {'tipo': 'dado', 'cansaco': 'normal'}})
        assert s == 400
        s, ex = _post(porta, '/api/taro', {'acao': 'exportar', 'id': v['id']})
        assert s == 200 and len(ex['arquivos']) == 4 and os.path.isdir(ex['pasta'])
        s, sv = _post(porta, '/api/salvar', {'caminho': ex['pasta_rel'] + '/leitura.png', 'base64': 'iVBORw0KGgo='})
        assert s == 200, sv
        s, ct = _post(porta, '/api/taro', {'acao': 'cartas'})
        assert s == 200 and len(ct['cartas']) == 78
        s, e = _post(porta, '/api/taro', {'acao': 'tirar', 'dados': {'tiragem': 'xx'}})
        assert s == 400 and 'erro' in e
        s, e = _post(porta, '/api/taro', {'acao': 'gravar_retorno', 'id': 'naoexiste', 'respostas': []})
        assert s == 400
        s, e = _post(porta, '/api/salvar', {'caminho': '../fora.txt', 'texto': 'x'})
        assert s == 400
        try:
            urllib.request.urlopen(f'http://127.0.0.1:{porta}/..%2f..%2fmain.py', timeout=5)
            raise AssertionError('serviu arquivo fora da pasta web')
        except urllib.error.HTTPError as e2:
            assert e2.code == 404
    finally:
        p.terminate()
        try:
            p.wait(5)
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
