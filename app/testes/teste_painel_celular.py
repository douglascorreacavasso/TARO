# -*- coding: utf-8 -*-
"""Testes do botão "📱 Celular" (painel com QR, endereço e PIN) do TARÔ (07/12/2026). Sobe o programa de verdade em portas livres e com dados temporários.
Uso: python testes\\teste_painel_celular.py   (qualquer Python 3; o programa sobe com o Python do _NUCLEO_ROBOS)"""
import hashlib
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
COMUM = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', 'CELULAR'))
PY = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS', '.venv', 'Scripts', 'python.exe'))
sys.path.insert(0, COMUM)
import rede_local  # noqa: E402

RESULT = []
TMP = tempfile.mkdtemp(prefix='taro_painel_cel_')


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def porta_livre():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def pedido(host, porta, metodo, caminho, corpo=None, cookie=None, ctype='application/x-www-form-urlencoded'):
    c = http.client.HTTPConnection(host, porta, timeout=10)
    h = {}
    if cookie:
        h['Cookie'] = cookie
    if corpo is not None:
        h['Content-Type'] = ctype
    c.request(metodo, caminho, body=corpo, headers=h)
    r = c.getresponse()
    d = r.read().decode('utf-8', 'replace')
    return r.status, dict(r.getheaders()), d


def api_taro(host, porta, acao, cookie=None, **extra):
    s, _, d = pedido(host, porta, 'POST', '/api/taro', json.dumps(dict({'acao': acao, 'perfil': 'doug'}, **extra)), cookie=cookie, ctype='application/json')
    try:
        return s, json.loads(d)
    except ValueError:
        return s, {'bruto': d}


def subir(nome, dados, celular=True):
    """sobe o Tarô em portas livres, com dados e grafo temporários; devolve (processo, porta, porta_do_celular)"""
    porta, cel = porta_livre(), porta_livre()
    env = dict(os.environ, NUCLEO_SEM_EXPLORER='1', TARO_PORTA=str(porta), CELULAR_PORTA=str(cel), TARO_DADOS=dados,
               TARO_SAIDA=os.path.join(TMP, 'saida_' + nome), NUCLEO_GEP_DIR=os.path.join(TMP, 'gep_' + nome))
    cmd = [PY, '-X', 'utf8', os.path.join(PROG, 'main.py'), '--sem-janela'] + (['--celular'] if celular else [])
    p = subprocess.Popen(cmd, env=env, cwd=PROG, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for _ in range(200):
        try:
            c = http.client.HTTPConnection('127.0.0.1', porta, timeout=1)
            c.request('GET', '/api/ping')
            if c.getresponse().status == 200:
                return p, porta, cel
        except OSError:
            time.sleep(0.2)
    p.kill()
    raise AssertionError('o Tarô não subiu: ' + nome)


def fim(p):
    p.terminate()
    try:
        p.wait(10)
    except Exception:
        p.kill()


def pin_gravado(dados):
    return json.load(open(os.path.join(dados, '_celular.json'), encoding='utf-8'))['pin']


@teste
def p01_arquivos_e_botao_na_tela():
    h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    assert h(os.path.join(COMUM, 'painel_celular.js')) == h(os.path.join(PROG, 'web', 'painel_celular.js')), 'web\\painel_celular.js difere da peça comum'
    html = open(os.path.join(PROG, 'web', 'index.html'), encoding='utf-8').read()
    assert 'id="bCelular"' in html and 'Celular' in html and html.index('app.js') < html.index('painel_celular.js')
    assert 'hidden' in html[html.index('id="bCelular"') - 20:html.index('id="bCelular"') + 80], 'o botão precisa nascer escondido (só aparece no PC)'
    js = open(os.path.join(PROG, 'web', 'app.js'), encoding='utf-8').read()
    assert 'montarPainelCelular' in js and "acao: 'celular_info'" in js and 'b.hidden = true' in js and 'caixaCelular' in js
    css = open(os.path.join(PROG, 'web', 'estilo.css'), encoding='utf-8').read() + open(os.path.join(PROG, 'web', 'celular.css'), encoding='utf-8').read()
    assert '#caixaCelular' in css
    main = open(os.path.join(PROG, 'main.py'), encoding='utf-8').read()
    assert "ACOES_SO_NO_PC = {'celular_info'}" in main and "painel.info(self.dados, self.porta)" in main
    bloco = css[css.index('painel "📱 Celular"'):]
    for ref in ('text-shadow', 'drop-shadow', 'box-shadow:0 0 1'):
        assert ref not in bloco, 'visual suave: sem brilho no painel (' + ref + ')'


@teste
def p02_acao_responde_no_pc_com_celular_ligado():
    dados = os.path.join(TMP, 'dados_a')
    p, porta, cel = subir('a', dados)
    try:
        s, r = api_taro('127.0.0.1', porta, 'celular_info')
        assert s == 200, (s, r)
        assert r['ligado'] is True and r['porta'] == cel, r
        assert r['pin'] == pin_gravado(dados) and len(r['pin']) == 6 and r['pin'].isdigit()
        assert r['qr_svg'] and r['qr_svg'].lstrip().startswith('<svg')
        assert r['enderecos'] and all(u.endswith(f':{cel}/') for u in r['enderecos']), r['enderecos']
        assert r['avisos'] and 'como_ligar' in r
        s, r2 = api_taro('127.0.0.1', porta, 'inicio')                     # o resto do programa continua igual
        assert s == 200 and 'tiragens' in r2
    finally:
        fim(p)


@teste
def p03_sem_acesso_do_celular_o_painel_diz_como_ligar():
    dados = os.path.join(TMP, 'dados_b')
    p, porta, cel = subir('b', dados, celular=False)
    try:
        s, r = api_taro('127.0.0.1', porta, 'celular_info')
        assert s == 200, (s, r)
        assert r['ligado'] is False and r['pin'] is None and r['qr_svg'] is None, r
        assert 'INICIAR_CELULAR.bat' in r['como_ligar']
        assert not os.path.exists(os.path.join(dados, '_celular.json')), 'sem --celular não pode criar PIN'
    finally:
        fim(p)


@teste
def p04_pedido_vindo_de_ip_de_rede_volta_403():
    ips = rede_local.ips_da_rede()
    if not ips:
        RESULT.append(('p04_(pulado: este PC não tem endereço de rede privado)', 'ok', ''))
        return
    dados = os.path.join(TMP, 'dados_c')
    p, porta, cel = subir('c', dados)
    try:
        pin = pin_gravado(dados)
        s, h, _ = pedido(ips[0], cel, 'POST', '/entrar', f'pin={pin}')
        assert s == 302 and 'Set-Cookie' in h, (s, ips[0])
        ck = h['Set-Cookie'].split(';')[0]
        s, r = api_taro(ips[0], cel, 'inicio', cookie=ck)                  # controle: pelo celular o programa responde
        assert s == 200 and 'tiragens' in r, (s, r)
        s, r = api_taro(ips[0], cel, 'celular_info', cookie=ck)            # a ação do painel não: 403, e sem vazar o PIN
        assert s == 403, (s, r)
        assert pin not in json.dumps(r), 'o 403 não pode trazer o PIN'
        s, r = api_taro('127.0.0.1', cel, 'celular_info', cookie=ck)       # pelo próprio PC (mesmo na porta do celular) continua valendo
        assert s == 200 and r['pin'] == pin, (s, r)
        s, r = api_taro('127.0.0.1', porta, 'celular_info')
        assert s == 200 and r['pin'] == pin
    finally:
        fim(p)


@teste
def p05_pin_muda_a_cada_abertura():
    dados = os.path.join(TMP, 'dados_d')
    vistos = []
    for _ in range(3):
        p, porta, cel = subir('d', dados)
        try:
            s, r = api_taro('127.0.0.1', porta, 'celular_info')
            assert s == 200 and r['pin'] == pin_gravado(dados), (s, r)
            assert r['pin'] not in vistos, 'PIN repetido entre aberturas: ' + r['pin']
            vistos.append(r['pin'])
        finally:
            fim(p)
    assert len(set(vistos)) == 3


if __name__ == '__main__':
    ok = sum(1 for r in RESULT if r[1] == 'ok')
    for nome, st, det in RESULT:
        print(f'{st:7} {nome}')
        if det:
            print('        ' + det.replace('\n', '\n        '))
    print(f'\n{ok} de {len(RESULT)} testes passaram.')
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0 if ok == len(RESULT) else 1)
