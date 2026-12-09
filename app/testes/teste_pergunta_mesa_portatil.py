# -*- coding: utf-8 -*-
"""Teste de REGRESSÃO da pergunta que vira mesa (06/12/2026). Feedback do doug: mandou "Eu devo transar hoje?" na abertura,
"deu erro" e a mesa para colocar as cartas não apareceu. Aqui: servidor isolado (porta livre, dados e saída em pasta temporária,
nada do disco real), perguntas de todo jeito (curta, com acento, sensível, longa, vazia, com símbolos), a mesa abrindo e salvando
com a pergunta, e conferência do código da tela (campo de digitar sempre visível, pergunta nova substitui a velha).
Uso: python testes\\teste_pergunta_mesa.py"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
os.makedirs(os.path.join(AQUI, '_tmp'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='taro_pergunta_', dir=os.path.join(AQUI, '_tmp'))
RESULT = []
SRV = {}

PERGUNTAS = ['Eu devo transar hoje?', 'devo transar hoje', 'Ele me ama? 💔', 'Será que vou ganhar na mega?', 'Devo ir?', 'ç' * 300,
             'a' * 301, 'é ' * 600, '<script>alert(1)</script>', "d'água \"aspas\" \\ barra", 'sim ou não?', '', '   ', '\n\n', 'ação não é coração']


def teste(f):
    try:
        f()
        RESULT.append((f.__name__, 'ok', ''))
    except Exception as e:
        RESULT.append((f.__name__, 'FALHOU', f'{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}'))
    return f


def ler(rel):
    return open(os.path.join(PROG, rel), encoding='utf-8').read()


def api(acao, **k):
    corpo = dict(acao=acao, perfil='doug', sessao='regressao'); corpo.update(k)
    rq = urllib.request.Request(f"http://127.0.0.1:{SRV['porta']}/api/taro", data=json.dumps(corpo).encode(), method='POST')
    try:
        with urllib.request.urlopen(rq, timeout=90) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')


def subir():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); porta = s.getsockname()[1]; s.close()
    env = dict(os.environ, TARO_PORTA=str(porta), TARO_DADOS=os.path.join(TMP, 'dados'), TARO_SAIDA=os.path.join(TMP, 'saida'),
               NUCLEO_GEP_DIR=os.path.join(TMP, 'gep'), PYTHONIOENCODING='utf-8')
    SRV['log'] = open(os.path.join(TMP, 'srv.log'), 'wb')
    SRV['p'] = subprocess.Popen([sys.executable, os.path.join(PROG, 'main.py'), '--sem-janela'], cwd=PROG, env=env,
                                stdout=SRV['log'], stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    SRV['porta'] = porta
    for _ in range(120):
        try:
            urllib.request.urlopen(f'http://127.0.0.1:{porta}/', timeout=2).read(); return
        except Exception:
            if SRV['p'].poll() is not None:
                raise RuntimeError('o servidor do Tarô não subiu (ver srv.log em ' + TMP + ')')
            time.sleep(0.5)
    raise RuntimeError('o servidor do Tarô demorou demais para subir')


def parar():
    p = SRV.get('p')
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()
    if SRV.get('log'):
        SRV['log'].close()


@teste
def t01_servidor_isolado_sobe_e_inicio_responde():
    subir()
    st, ini = api('inicio')
    assert st == 200 and isinstance(ini, dict) and ini.get('tiragens'), (st, str(ini)[:200])


@teste
def t02_tirar_com_qualquer_pergunta_nao_da_erro():
    st, ini = api('inicio')
    for t in list(ini['tiragens'])[:12]:
        for p in PERGUNTAS:
            st, r = api('tirar', dados=dict(tiragem=t, tema='geral', pergunta=p, semente='', invertidas=True, baralho=''))
            assert st == 200, (st, t, repr(p[:30]), str(r)[:200])


@teste
def t03_mesa_abre_e_guarda_com_qualquer_pergunta():
    st, m = api('mesa')
    assert st == 200 and isinstance(m, dict), (st, str(m)[:200])
    for p in PERGUNTAS:
        st, m = api("mesa")
        st, r = api('salvar_mesa', dados=dict(m, pergunta=p))
        assert st == 200, ('salvar_mesa', st, repr(p[:30]), str(r)[:200])
        st, r = api('guardar_mesa', selar=False, dados=dict(m, pergunta=p))
        assert st == 400 and 'vazia' in json.dumps(r, ensure_ascii=False), ('mesa vazia devia avisar com clareza', st, str(r)[:200])
        st, m = api("mesa")
        cartas = [dict(id='m18', x=120, y=80), dict(id='m05', x=300, y=80, invertida=True)]
        st, r = api('salvar_mesa', dados=dict(m, pergunta=p, cartas=cartas))
        assert st == 200, ('salvar_mesa com cartas', st, repr(p[:30]), str(r)[:200])
        st, r = api('guardar_mesa', selar=False, dados=dict(m, pergunta=p, cartas=cartas))
        assert st == 200, ('guardar_mesa', st, repr(p[:30]), str(r)[:300])
        st, m = api('mesa')
        st, r = api('salvar_mesa', dados=dict(m, pergunta=p, cartas=[]))
        assert st == 200              # limpa a mesa para a próxima rodada


@teste
def t04_pergunta_sensivel_volta_igual_na_mesa():
    pergunta = 'Eu devo transar hoje?'
    st, m = api('mesa')
    st, r = api('salvar_mesa', dados=dict(m, pergunta=pergunta))
    assert st == 200
    st, m2 = api('mesa')
    assert st == 200 and pergunta in json.dumps(m2, ensure_ascii=False), 'a pergunta não voltou na mesa'


@teste
def t05_mesa_sem_pergunta_continua_funcionando_depois_de_outras():
    st, m = api('mesa')
    st, _ = api('salvar_mesa', dados=dict(m, pergunta=''))
    assert st == 200
    st, m2 = api('mesa')
    assert st == 200


@teste
def t06_baralhos_lista_sem_erro():
    import base64
    from PIL import Image
    from io import BytesIO
    img=BytesIO();Image.new('RGB',(32,48),'white').save(img,format='PNG')
    st, imp=api('bib_importar',baralho='Regressao',arquivo='carta.png',base64=base64.b64encode(img.getvalue()).decode())
    assert st==200, imp
    st, r = api('baralhos')
    assert any(b['nome']=='Regressao' for b in r['baralhos'])
    assert st == 200 and 'baralhos' in r, (st, str(r)[:200])
    if r.get('existe') and r['baralhos']:
        assert r['baralhos']
        st, b = api('bib_lista')
        assert st == 200 and b.get('baralhos'), (st, str(b)[:200])


@teste
def t07_tela_campo_de_digitar_fica_acima_do_feltro_e_pergunta_nova_vale():
    js = ler('web/mesa.js')
    assert js.index('class="linha digitar"') < js.index('id="feltro"'), 'o campo de digitar voltou para baixo do feltro (some em tela baixa)'
    assert re.search(r"if \(APP\.perguntaInicial\) \{ MESA\.m\.pergunta = APP\.perguntaInicial", js), 'a pergunta nova da abertura não substitui a antiga'
    ab = ler('web/abertura.js')
    assert "APP.perguntaInicial = pergunta" in ab


@teste
def t08_tela_sem_bolhas_e_sem_corte_do_menu():
    css = ler('web/v2.css') + ler('web/celular.css')
    assert re.search(r'#bolinhas\s*\{[^}]*overflow\s*:\s*visible', css), 'o menu de esferas voltou a cortar o brilho'
    js = ler('web/bolinhas.js')
    assert 'class="est' in js and 'class="bolha' not in js, 'as bolhas laterais voltaram'
    html = ler('web/index.html')
    assert 'vento_cis.js' in html and 'efeitos.js' in html


if __name__ == '__main__':
    parar()                      # os testes já rodaram ao serem definidos (mesmo padrão dos outros)
    shutil.rmtree(TMP, ignore_errors=True)
    falhas = [r for r in RESULT if r[1] != 'ok']
    for nome, st, msg in RESULT:
        print(f'{st:7} {nome}' + (f'\n        {msg}' if msg else ''))
    print(f'\n{len(RESULT) - len(falhas)}/{len(RESULT)} ok')
    sys.exit(1 if falhas else 0)
