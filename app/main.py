# -*- coding: utf-8 -*-
"""TARÔ (projeto 11) · Tiragens e treino de leitura. Abre como PROGRAMA do Windows (janela própria), na base comum _NUCLEO_ROBOS.
Escrito por Claude em 20/11/2026, seguindo o desenho V2 (..\\TELAS_V2 e a seção 11 da LISTA DESENVOLVER DOMINGO 9.00) e DESENHO.md.
Uso:  TARO.bat   |   python main.py --sem-janela   (só o servidor, para testes: http://127.0.0.1:47874/)
Grafos (contrato GEP V1, nunca no cérebro): E:\\NERAEL_GEP\\tarot.gep.sqlite e E:\\NERAEL_GEP\\motor_treino.gep.sqlite."""
import io
import json
import os
import sys
import threading

AQUI = os.path.dirname(os.path.abspath(__file__))
NUCLEO = os.environ.get('TARO_NUCLEO_DIR', os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', '_NUCLEO_ROBOS')))
sys.path.insert(0, NUCLEO)
sys.path.insert(0, AQUI)
try:
    from nucleo_app import Programa, FioGEP, preparar_saida_sem_console, ja_aberto, janela_edge
    PORTATIL = False
except ModuleNotFoundError as e:
    if e.name != 'nucleo_app': raise
    from nucleo_portatil import Programa, FioGEP, preparar_saida_sem_console, ja_aberto, janela_edge
    PORTATIL = True
from taro.motor import Taro, TIRAGENS, TIRAGENS_BARALHO, TEMAS  # noqa: E402
from taro import tipos_baralho as TB  # noqa: E402
from taro import treino as TR  # noqa: E402
from taro import baralhos as B  # noqa: E402
from taro import acervo as AC  # noqa: E402
from taro import pontos as PT  # noqa: E402
from taro import playlist as PL  # noqa: E402
from taro.biblioteca import Biblioteca  # noqa: E402
from taro.cartas import POR_ID as C_IDS  # noqa: E402

PORTA = int(os.environ.get('TARO_PORTA', '47874'))
ACOES_SO_NO_PC = {'celular_info', 'grafo_intercambio', 'cain_estudo', 'cain_estudo_responder', 'cain_estudo_feedback'}      # 07/12: pelo celular (porta de rede) voltam 403: o celular não precisa ver o PIN dele mesmo


def _abrir_manual():
    """abre o manual em documento (arquivo fixo ao lado do programa); nada de caminho vindo da tela"""
    caminho = os.path.abspath(os.path.join(AQUI, '..', 'MANUAL_TARO.docx'))
    if sys.platform=='win32' and os.path.isfile(caminho):
        os.startfile(caminho)
        return {'ok': True, 'arquivo': caminho}
    # Manual HTML integrado; o cliente abre a rota, não um aplicativo no servidor.
    return {'ok': True, 'url': 'manual.html'}


class ProgramaTaro(Programa):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if os.environ.get('TARO_DADOS'):          # só para testes isolados (não suja os dados reais)
            self.dados = os.environ['TARO_DADOS']
            os.makedirs(self.dados, exist_ok=True)
        if os.environ.get('TARO_SAIDA'):
            self.saida = os.environ['TARO_SAIDA']
            os.makedirs(self.saida, exist_ok=True)
        self.gep_treino = FioGEP('motor_treino', '1.0')     # grafo comum do motor de treino (11, 12 e 30)
        self.gep_treino.start()
        if PORTATIL:
            from taro.grafo_local import GrafoLocal
            self.gep = GrafoLocal(self.dados, 'tarot')
            self.gep_treino = GrafoLocal(self.dados, 'motor_treino')
        self.taro = Taro(self.dados, self.gep, self.gep_treino)
        if PORTATIL:
            B.PASTA = os.environ.get('TARO_BARALHOS_PASTA') or (B.PASTA if sys.platform=='win32' and os.path.isdir(B.PASTA) else os.path.join(self.dados, 'baralhos'))
            B.TRAVAS = os.path.join(self.dados, '_travas')
            os.makedirs(B.PASTA, exist_ok=True)
        B.IMPORTADOS = os.path.join(self.dados, 'baralhos_importados')
        self.biblioteca = Biblioteca(self.dados)            # 02/12: biblioteca de baralhos com OCR do manual
        self.liberados = set()      # perfis com senha já abertos nesta execução do programa (some ao fechar)

    # ------------------------------------------------------------------ imagens dos baralhos do doug (só leitura de D:\TAROT)
    def criar_servidor(self):
        srv = super().criar_servidor()
        srv.programa = self
        Base = srv.RequestHandlerClass

        class ComBaralhos(Base):
            def do_GET(self):
                from urllib.parse import unquote, urlparse
                if PORTATIL and (not self._origem() or not self._autorizado()): return super().do_GET()
                p = unquote(urlparse(self.path).path)
                if p.startswith('/musica/'):                  # 02/12: playlist de fundo (pasta MUSICAS ao lado do programa)
                    try:
                        cam, tipo = PL.caminho(self.server.programa.dados if PORTATIL else os.path.dirname(AQUI), p[len('/musica/'):])
                        return self._audio(cam, tipo)
                    except Exception:
                        return self._responder(404, {'erro': 'música não encontrada'})
                if p.startswith('/baralho/'):
                    try:
                        nome, rel = p[len('/baralho/'):].split('/', 1)
                        cam, tipo = B.caminho_imagem(nome, rel)
                        with open(cam, 'rb') as f:
                            return self._responder(200, f.read(), tipo)
                    except Exception:
                        return self._responder(404, {'erro': 'imagem não encontrada'})
                return super().do_GET()
            def _audio(self, cam, tipo):
                """áudio com pedaços (Range): o navegador precisa disso para pular direto ao início do trecho."""
                tam = os.path.getsize(cam)
                rng = self.headers.get('Range') or ''
                ini, fim = 0, tam - 1
                import re as _re
                m = _re.match(r'bytes=(\d*)-(\d*)', rng)
                if m and (m.group(1) or m.group(2)):
                    if m.group(1):
                        ini = int(m.group(1))
                        fim = int(m.group(2)) if m.group(2) else tam - 1
                    else:
                        ini = max(0, tam - int(m.group(2)))
                    fim = min(fim, tam - 1)
                    if ini > fim:
                        self.send_response(416)
                        self.send_header('Content-Range', f'bytes */{tam}')
                        self.end_headers()
                        return
                self.send_response(206 if m and (m.group(1) or m.group(2)) else 200)
                self.send_header('Content-Type', tipo)
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Content-Length', str(fim-ini+1))
                if m and (m.group(1) or m.group(2)):
                    self.send_header('Content-Range', f'bytes {ini}-{fim}/{tam}')
                self.end_headers()
                with open(cam,'rb') as f:
                    f.seek(ini);restante=fim-ini+1
                    while restante:
                        bloco=f.read(min(restante,65536))
                        if not bloco:break
                        self.wfile.write(bloco);restante-=len(bloco)
        srv.RequestHandlerClass = ComBaralhos
        if not PORTATIL and ('--celular' in sys.argv or os.environ.get('PROGRAMA_CELULAR') == '1'):        # 06/12: acesso pelo celular na rede de casa, com PIN (peça comum _COMUM\CELULAR)
            self._remoto = threading.local()
            srv.RequestHandlerClass = self._pedido_taro(srv.RequestHandlerClass)         # 07/12: marca o pedido que vem de fora do PC (painel "Celular" só no PC)
            sys.path.insert(0, os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', 'CELULAR')))
            import celular as CEL
            self.celular = CEL.ligar(srv, self.nome, self.dados, self.porta)
        return srv

    def _pedido_taro(self, base):
        """marca, em cada pedido, se veio de fora do PC (celular) e devolve 403 nas ações ACOES_SO_NO_PC por esse caminho (modelo: ASTRAL e Laboratório)."""
        prog = self

        class PedidoTaro(base):
            def do_GET(self):
                prog._remoto.fora = self.client_address[0] not in ('127.0.0.1', '::1')
                super().do_GET()

            def do_POST(self):
                prog._remoto.fora = self.client_address[0] not in ('127.0.0.1', '::1')
                if prog._remoto.fora and self.path.split('?')[0] == '/api/taro':
                    try:
                        n = int(self.headers.get('Content-Length') or 0)
                    except ValueError:
                        n = 0
                    if 0 < n <= 2 * 1024 * 1024:                       # lê o corpo, confere a ação e devolve o corpo para o servidor comum ler de novo
                        corpo = self.rfile.read(n)
                        try:
                            ac = json.loads(corpo.decode('utf-8')).get('acao')
                        except Exception:
                            ac = None
                        if isinstance(ac, str) and ac in ACOES_SO_NO_PC:
                            return self._responder(403, {'erro': 'Esta ação fica no PC (painel do celular com o PIN).'})
                        self.rfile = io.BytesIO(corpo)
                super().do_POST()
        return PedidoTaro

    def _celular_info(self):
        """painel "Celular" (só no PC): QR, endereço e PIN da vez. O acesso em si é o INICIAR_CELULAR.bat (peça comum _COMUM/CELULAR)."""
        if PORTATIL: return self._celular_info_portatil()
        sys.path.insert(0, os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', 'CELULAR')))
        import painel
        return painel.info(self.dados, self.porta)

    def _tabelas(self):
        return self.taro._ler_arq('baralhos.json', {'tabelas': {}, 'mesa': ''})

    def _mesa_com_trava(self, pf, d, fazer):
        """o baralho físico é um só: só uma sessão por vez conta o 'sem repor' (trava em _TRAVAS, vale 10 min sem sinal)."""
        sessao = str(d.get('sessao') or 'sem_sessao')[:40]
        ok, trava = B.pegar_trava({'programa': 'tarot', 'perfil': pf, 'sessao': sessao}, forcar=bool(d.get('assumir')))
        if not ok and d.get('acao') != 'mesa':
            raise ValueError('Baralho ocupado por outra sessão. Use assumir explicitamente ou aguarde.')
        r = fazer()
        r['trava'] = {'minha': ok, **({k: trava[k] for k in ('programa', 'perfil', 'desde', 'sinal')} if trava else {})}
        return r

    def api(self, rota, d):
        T = self.taro
        if rota != '/api/taro':
            return super().api(rota, d)
        ac = d.get('acao')
        if isinstance(ac, str) and ac in ACOES_SO_NO_PC:           # 07/12: só no PC (o celular já volta 403 antes, no porteiro; aqui é a segunda trava)
            if getattr(getattr(self, '_remoto', None), 'fora', False):
                raise PermissionError('Esta ação fica no PC.')
            if ac=='celular_info': return self._celular_info()
        pf = d.get('perfil') or 'doug'
        if sys.platform == 'emscripten' and isinstance(ac,str) and ac.startswith('num_'):
            raise PermissionError('Função exclusiva do programa instalado.')
        dd = d.get('dados') or {}
        sessao_perfil = str(d.get('sessao') or '')[:80]
        if not sessao_perfil: sessao_perfil = 'local-sem-sessao'
        # perfil de outra pessoa com senha: só abre depois de digitar a senha nesta execução do programa
        if ac == 'entrar_perfil':
            alvo = str(d.get('id') or '')
            if not T.conferir_senha(alvo, d.get('senha')):
                raise ValueError('Senha errada.')
            if T.tem_senha(alvo):
                self.liberados.add((sessao_perfil, alvo))
            return {'ok': True}
        if ac == 'sair_perfil':
            self.liberados.discard((sessao_perfil, str(d.get('id') or pf)))
            return {'ok': True}
        trancado = pf not in ('visitante', 'doug') and T.tem_senha(pf) and (sessao_perfil, pf) not in self.liberados
        if trancado and ac not in ('inicio', 'cartas', 'perguntas'):
            raise ValueError('Este perfil tem senha: escolha o perfil no Início e digite a senha.')
        if ac in ('cain_estudo','cain_estudo_responder','cain_estudo_feedback'):
            if sys.platform=='emscripten':raise PermissionError('Ação exclusiva do PC.')
            if pf!='visitante' and not any(p.get('id')==pf for p in T.perfis()):raise ValueError('Perfil inexistente.')
            from taro import cain_estudo as CE
            if ac=='cain_estudo':
                theme=d.get('theme','naipes');n=d.get('n',3)
                if theme not in CE.THEMES or type(n) is not int or not 1<=n<=3:raise ValueError('Opções inválidas.')
                try:rows=CE.variants(self.dados,pf,theme,n)
                except (ValueError,OSError,ImportError):rows=CE.variants(self.dados,pf,theme,1)
                return {'variants':rows}
            if ac=='cain_estudo_responder':return CE.answer(self.dados,pf,d.get('id'),d.get('picks'))
            return CE.feedback(self.dados,pf,d.get('id'),d.get('useful'))
        if ac == 'inicio':
            r = T.inicio()
            vis = pf == 'visitante' or trancado
            r['trancado'] = trancado
            r['sem_retorno'] = 0 if vis else sum(1 for l in T.historico() if (l.get('pessoa') or 'doug') == pf and not l['retorno'])
            r.update({'aprende': self.gep.ok, 'aprende_treino': self.gep_treino.ok, 'grafo_local':PORTATIL, 'perfis': T.perfis(), 'pulsos': T.pulsos(),
                      'bloco_aberto': None if vis else T.ver_bloco(pf), 'tipos': {k: {'nome': v['nome'], 'acaso': v['acaso']} for k, v in TR.TIPOS.items()},
                      'cansaco': TR.CANSACO, 'agenda': None if vis else T.agenda(pf, ''),
                      'semana': [] if vis else [s for s in T.precisao(pf) if s['n']]})
            if sys.platform == 'emscripten':
                for p in r['perfis']:
                    if p['id']=='doug' and p['nome']=='Doug':p['nome']='Meu perfil'
            return r

        def minha(lid):
            """cada perfil só vê e mexe nas próprias leituras (leituras de terceiros ficam protegidas)."""
            l = T._leitura(lid)
            if (l.get('pessoa') or 'doug') != pf:
                raise ValueError('Esta leitura é de outro perfil.')
            return lid

        def livre(pid):
            """mexer nos dados de um perfil com senha (nome, nascimento, apagar) só depois de abrir com a senha."""
            pid = str(pid or '')
            if pid and pid not in ('doug', 'visitante') and T.tem_senha(pid) and (sessao_perfil, pid) not in self.liberados:
                raise ValueError('Este perfil tem senha: abra-o no Início primeiro.')
            return True

        def meu_selado(sid):
            if not any(s['id'] == sid for s in T.selados(pf)):
                raise ValueError('Esta leitura selada é de outro perfil.')
            return sid

        def ligar():
            tb = self._tabelas()
            nome, arq, carta = str(d.get('baralho', '')), str(d.get('arquivo', '')), str(d.get('carta', ''))
            B.validar_ligacao(arq, carta)
            B.caminho_imagem(nome, arq)                     # confere que existe e é imagem
            t = tb['tabelas'].setdefault(nome, {})
            if carta:
                for a, c in list(t.items()):                # uma carta = uma imagem por baralho
                    if c == carta and a != arq:
                        del t[a]
                t[arq] = carta
            else:
                t.pop(arq, None)
            T._gravar_arq('baralhos.json', tb)
            return {'ok': True, 'ligadas': len(set(t.values()))}

        def padrao_atual():
            return self.biblioteca.padrao(pf,self._tabelas().get('mesa',''))

        def na_mesa():
            T._perfil_ok(pf)
            return self.biblioteca.definir_padrao(pf,str(d.get('baralho','')))

        def contexto_visual(nome=None):
            nome=padrao_atual() if nome is None else nome
            return self.biblioteca.contexto_baralho(nome,pf,self._tabelas()['tabelas'].get(nome,{}))

        def imagens_da_mesa():
            try:
                ctx=contexto_visual()
                return {'baralho':ctx['nome'],'baralho_titulo':ctx['titulo'],'imagens':{cid:f"/baralho/{ctx['nome']}/{c['foto']}" for cid,c in ctx['cartas'].items() if c['foto']}}
            except (ValueError,OSError):
                return {'baralho':'','baralho_titulo':'Tarô padrão (acervo indisponível)','imagens':{}}

        def tirar_com_acervo():
            nome=dd.get('acervo',None)
            if nome is not None and not isinstance(nome,str):raise ValueError('Acervo inválido')
            if nome and self.biblioteca.abrir(nome)['modelo'] not in ('tarot78','maiores22'):
                raise ValueError('Use a consulta independente do oráculo, sem misturar os arcanos clássicos.')
            try:ctx=contexto_visual(nome)
            except (ValueError,OSError):
                if nome is not None:raise
                ctx=contexto_visual('')
            return T.tirar(dict(dd,pessoa=pf,acervo_snapshot=ctx))

        from taro import evolucao as EV
        from taro import oficina_motores as OM
        oficina = OM.Oficina(T, pf)
        def comparar_historico():
            ids=d.get("ids",[])
            if not isinstance(ids,list) or len(set(ids))!=len(ids) or not 2<=len(ids)<=30:raise ValueError("Selecione 2 a 30 leituras distintas")
            return EV.comparar([T._leitura(minha(str(i))) for i in ids])
        def resultado_proprio():
            bid=str(d.get("id")); b=next((b for b in T.blocos() if b["id"]==bid and b["perfil"]==pf),None)
            if not b:raise PermissionError("Bloco de outro perfil ou inexistente")
            return T.resultado(bid)
        acoes = {
            "oficina_lista": lambda: {"objetos":list(oficina.lista().values())},
            "oficina_salvar": lambda: oficina.salvar(d.get("tipo"),d.get("objeto"),d.get("id"),d.get("rev",0)),
            "oficina_restaurar": lambda: oficina.restaurar(d.get("id"),d.get("rev"),d.get("anterior")),
            "oficina_exportar": oficina.pacote,
            "oficina_importar": lambda: oficina.importar(d.get("pacote")),
            "oficina_simbolos": lambda: {"regioes":oficina.simbolos(d.get("nome"))},
            "oficina_professor": lambda: OM.professor(T.exercicio_placar(pf)),
            "oficina_dependencias": OM.dependencias,
            "oficina_sortear": lambda: OM.sorteio(oficina.lista().get(d.get("id")),d.get("n",1),d.get("semente")),
            "oficina_cruzar_regioes": lambda: OM.cruzar_simbolos(self.biblioteca.regioes(str(d.get("baralho_a")),str(d.get("carta_a")),pf)["regioes"],self.biblioteca.regioes(str(d.get("baralho_b")),str(d.get("carta_b")),pf)["regioes"]),
            "oficina_svg": lambda: {"svg":OM.svg(OM.validar("baralho",{"nome":"Prévia","cartas":[d.get("carta")]})["cartas"][0])},
            "comparar_historico": comparar_historico,
            "comparar_escolas": lambda: EV.escolas(str(d.get("carta"))),
            "diagnostico": lambda: EV.diagnostico(self.dados),
            "grafo_intercambio": lambda: EV.exportar_grafo(self.gep._ler()) if PORTATIL else {"aviso":"Use o exportador GEP oficial"},
            'tirar': tirar_com_acervo,
            'ver': lambda: T.ver(minha(str(d.get('id')))),
            'historico': lambda: {'leituras': [l for l in T.lista() if l['perfil'] == pf]},
            'cartas': lambda: {'cartas': T.todas(pf if not trancado else 'visitante')},
            'perguntas': lambda: {'perguntas': AC.perguntas(), 'tiragens': {k: {'nome': v['nome'], 'grupo': v['grupo'], 'posicoes': v['posicoes']} for k, v in TIRAGENS.items()}},
            'retorno_itens': lambda: T.retorno_itens(minha(str(d.get('id')))),
            'gravar_retorno': lambda: T.gravar_retorno(minha(str(d.get('id'))), d.get('respostas')),
            'meu_sentido': lambda: {'ok': T.salvar_meu_sentido(str(d.get('carta')), bool(d.get('invertida')), d.get('texto', ''), pf)},
            'salvar_pessoa': lambda: {'pessoa': T.salvar_pessoa(dd) if livre(dd.get('id')) else None},
            'apagar_pessoa': lambda: {'ok': livre(d.get('id')) and T.apagar_pessoa(str(d.get('id')), d.get('motivo', ''))},
            'astral': lambda: T.astral(dd) if livre(dd.get('pessoa')) else None,
            'exportar': lambda: T.exportar(minha(str(d.get('id'))), d.get('formatos'), self.saida),
            # mesa livre (com a trava do baralho físico)
            'mesa': lambda: self._mesa_com_trava(pf, d, lambda: dict(T.mesa(pf), **imagens_da_mesa())),
            'salvar_mesa': lambda: self._mesa_com_trava(pf, d, lambda: T.salvar_mesa(pf, dd)),
            'embaralhei': lambda: self._mesa_com_trava(pf, d, lambda: T.embaralhei(pf)),
            'soltar_trava': lambda: {'ok': B.soltar_trava(str(d.get('sessao') or ''))},
            'guardar_mesa': lambda: self._mesa_com_trava(pf, d, lambda: T.guardar_mesa(pf, bool(d.get('selar')), dd)),
            'conferir': lambda: T.conferir(meu_selado(str(d.get('id'))), str(d.get('resposta'))),
            # meus baralhos (D:\TAROT só para ler)
            'baralhos': lambda: dict(B.listar(), mesa=padrao_atual()),
            'abrir_baralho': lambda: B.abrir(str(d.get('baralho', '')), self._tabelas()['tabelas'].get(str(d.get('baralho', '')), {})),
            'ligar_carta': ligar,
            'baralho_na_mesa': na_mesa,
            # treino medido e dado
            'bloco': lambda: {'bloco': T.ver_bloco(pf)},
            'iniciar_bloco': lambda: T.iniciar_bloco(pf, dd),
            'selar': lambda: T.selar(pf, dd),
            'revisar': lambda: {'ok': T.revisar(pf, d.get('n'), d.get('texto', ''))},
            'fechar_bloco': lambda: T.fechar(pf, str(d.get('cansaco'))),
            'resultado': resultado_proprio,
            'blocos': lambda: {'blocos': T.lista_blocos(pf)},
            'precisao': lambda: {'series': T.precisao(pf)},
            'agenda': lambda: T.agenda(pf, d.get('mes', '')),
            **{k: (lambda k=k: __import__('taro.agenda_notas',fromlist=['operar']).operar(T,pf,k,dd)) for k in ('agenda_notas','agenda_nota_salvar','agenda_nota_apagar')},
            'mesa_fala': lambda: __import__('taro.fala',fromlist=['interpretar']).interpretar(str(dd.get('texto',''))[:600]),
            'mesa_audio': lambda: {'texto': T._voz().transcrever(__import__('base64').b64decode(dd.get('audio_b64',''),validate=True),str(dd.get('ext','webm')))} if sys.platform!='emscripten' else (_ for _ in ()).throw(ValueError('Voz local só no computador instalado.')), 
            'pulsos': lambda: {'pulsos': T.pulsos()},
            'salvar_pulso': lambda: {'pulso': T.salvar_pulso(dd)},
            'aprendizado': lambda: self._aprendizado(),
            # 22/11: tipos de baralho, conversões, escolas e exercícios (pedido do doug)
            'tipos_baralho': lambda: {'tipos': {k: {'nome': t['nome'], 'n': t['n'], 'descricao': t['descricao'], 'meu': t['meu']} for k, t in TB.TIPOS.items()},
                                      'metodos': TB.METODOS, 'escolas': TB.ESCOLAS,
                                      'tiragens_do_tipo': {k: TB.tiragens_do_tipo(k, TIRAGENS) for k in TB.TIPOS}},
            'converter': lambda: TB.converter(str(d.get('carta', '')), str(d.get('destino', '')), str(d.get('metodo', 'numero'))),
            'converter_leitura': lambda: dict(TB.converter_varias([c['id'] for c in T._leitura(minha(str(d.get('id'))))['cartas']], str(d.get('destino', '')),
                                                                  str(d.get('metodo', 'numero'))), leitura=str(d.get('id'))),
            'escola_nome': lambda: TB.converter_escola(str(d.get('carta', '')), str(d.get('de', 'waite')), str(d.get('para', 'marselha'))),
            'escola_dif': lambda: {'diferencas': TB.diferencas_escolas(str(d.get('de', 'waite')), str(d.get('para', 'marselha')))},
            'ex_tipos': lambda: {'tipos': T.exercicio_tipos()},
            'ex_proximo': lambda: T.exercicio_proximo(pf, d.get('tipo') or None, {**TIRAGENS, **TIRAGENS_BARALHO}),
            'ex_responder': lambda: T.exercicio_responder(pf, d.get('token') or {}, d.get('escolha'), d.get('ms') or 0, {**TIRAGENS, **TIRAGENS_BARALHO}),
            'ex_placar': lambda: T.exercicio_placar(pf),
            # 22/11: sistema de aulas (contas passo a passo, técnicas e concentração)
            'aulas': lambda: {'html': T.aulas_html(pf, d.get('licao') or None)},
            'aula_passo': lambda: T.aula_passo(pf, str(d.get('licao', '')), d.get('passo', 0)),
            'aula_quiz': lambda: T.aula_quiz(pf, str(d.get('licao', '')), d.get('respostas') or []),
            'aula_foco': lambda: T.aula_foco(pf, d.get('dados') or {}),
            # 01/12: tela "Números" (só o dono; a finalidade não é descrita em lugar nenhum da tela)
            'abrir_manual': lambda: _abrir_manual(),
            'mb_ver': lambda: T.mb_ver(pf, d.get('baralho')),
            'mb_salvar': lambda: T.mb_salvar(pf, d.get('baralho'), dd),
            'mb_documento': lambda: T.mb_documento(pf, d.get('baralho'), self.saida),
            'tp_lista': lambda: T.tp_lista(pf),
            'tp_salvar': lambda: T.tp_salvar(pf, dd),
            'tp_apagar': lambda: T.tp_apagar(pf, d.get('id')),
            'num_nova': lambda: T.num_nova(pf, dd),
            'num_ver': lambda: T.num_ver(pf, d.get('id')),
            'num_escolher': lambda: T.num_escolher(pf, d.get('id'), d.get('numeros'), d.get('nota', '')),
            'num_correto': lambda: T.num_correto(pf, d.get('id'), d.get('numeros')),
            'num_lista': lambda: T.num_lista(pf),
            'num_voz_estado': lambda: T.num_voz_estado(pf),
            'num_falar': lambda: T.num_falar(pf, dd),
            'num_remover': lambda: T.num_remover(pf, d.get('id'), d.get('motivo', '')),
        }
        BI, PASTA_PROG = self.biblioteca, (self.dados if PORTATIL else os.path.dirname(AQUI))
        nb = str(d.get('baralho', ''))
        acoes.update({
            # 02/12 (feedback do doug): pontuação de jogo, biblioteca de baralhos com OCR do manual, playlist de fundo
            'pontos': lambda: PT.resumo(PT.ler(self.dados, pf)),
            'ler_mesa': lambda: self._ler_mesa(pf, dd),
            'bib_lista': lambda: dict(BI.lista(self._tabelas()['tabelas']),padrao=padrao_atual()),
            'bib_padrao': lambda: {'baralho':padrao_atual()},
            'bib_visual': imagens_da_mesa,
            'bib_padrao_salvar': na_mesa,
            'bib_simbolos_catalogo': lambda: {'categorias':__import__('taro.simbolos',fromlist=['catalogo']).catalogo()},
            'bib_simbolos_buscar': lambda: BI.pesquisar_simbolos(pf,d.get('termo','')),
            'bib_oraculo_consultar': lambda: BI.consultar_oraculo(nb,pf,d.get('cartas')), 
            'bib_legado_lista': lambda: B.listar(),
            'bib_legado_importar': lambda: BI.importar_legado(nb,self._tabelas()['tabelas'].get(nb,{})),
            'bib_catalogo': lambda: BI.editar_catalogo(nb,d.get('titulo'),d.get('nomes'),d.get('total'),d.get('classe'),d.get('manual_de')),
            'bib_manual_compilar': lambda: __import__('taro.manual_acervo',fromlist=['compilar']).compilar(BI,nb,str(d.get('destino') or nb),d.get('arquivos'),self.saida),
            'bib_manual_ordem': lambda: BI.ordenar_manual(nb,d.get('arquivos')),
            'bib_manual_pagina': lambda: __import__('taro.manual_acervo',fromlist=['ler_pagina']).ler_pagina(BI,nb,str(d.get('destino') or nb),str(d.get('arquivo'))),
            'bib_restaurar': lambda: BI.restaurar_foto(nb,str(d.get('arquivo',''))),
            'bib_separar': lambda: BI.separar(nb,str(d.get('arquivo','')),d.get('recortes'),d.get('arquivar',True)),
            'bib_pdf_manual': lambda: BI.enviar_pdf_manual(nb,d.get('arquivo'),d.get('base64','')),
            'bib_texto_manual': lambda: BI.salvar_texto_manual(nb,'texto manual',d.get('texto')),

            'bib_importar': lambda: BI.importar_carta(nb, d.get('arquivo'), d.get('base64')),
            'bib_pagina_classificar': lambda: BI.classificar_pagina(nb,str(d.get('arquivo','')),bool(d.get('manual',True))),
            'bib_arquivar': lambda: BI.arquivar_carta(nb,str(d.get('arquivo',''))),
            'bib_manual_texto_integral': lambda: BI.texto_integral(nb),
            'bib_manual_baixar': lambda: BI.baixar_anexo_manual(nb,str(d.get('arquivo',''))),
            'bib_regioes': lambda: BI.regioes(nb, str(d.get('carta','')), pf),
            'bib_regioes_salvar': lambda: BI.salvar_regioes(nb, str(d.get('carta','')), d.get('regioes'), pf),
            'bib_abrir': lambda: dict(BI.abrir(nb, self._tabelas()['tabelas'].get(nb, {})),padrao=padrao_atual()),
            'bib_modelo': lambda: BI.definir_modelo(nb, str(d.get('modelo', '')), d.get('n_livre')),
            'bib_ligar': lambda: BI.ligar(nb, str(d.get('arquivo', '')), str(d.get('carta', ''))),
            'bib_ordem': lambda: BI.ligar_em_ordem(nb),
            'bib_capa': lambda: BI.capa(nb, str(d.get('arquivo', ''))),
            'bib_significado': lambda: BI.salvar_significado(nb, str(d.get('carta', '')), d.get('texto', ''), str(d.get('fonte', 'doug'))),
            'bib_ocr': lambda: BI.ler_manual(nb, ('baralho', str(d.get('arquivo', '')))),
            'bib_foto_manual': lambda: BI.enviar_foto_manual(nb, str(d.get('arquivo', '')), str(d.get('base64', ''))),
            'bib_sugerir': lambda: {'sugestoes': BI.sugerir_significados(nb)},
            'musicas': lambda: dict(PL.listar(PASTA_PROG), lista=PL.ler_lista(self.dados)),
            'musica_enviar': lambda: PL.enviar(PASTA_PROG, d.get('arquivo', ''), str(d.get('base64', ''))),
            'playlist_salvar': lambda: PL.salvar_lista(self.dados, PASTA_PROG, dd),
        })
        if pf == 'visitante' and ac.startswith('bib_') and ac not in ('bib_lista','bib_abrir','bib_regioes','bib_sugerir','bib_legado_lista','bib_padrao','bib_visual','bib_simbolos_catalogo','bib_simbolos_buscar','bib_oraculo_consultar','bib_manual_texto_integral','bib_manual_baixar'):
            raise PermissionError('Visitante não grava.')
        if ac not in acoes:
            raise ValueError('ação desconhecida: ' + str(ac))
        if ac.startswith("oficina_"):
            with T.trava: r = acoes[ac]()
        else: r = acoes[ac]()
        if ac == 'bib_significado' and r.get('ok') and pf == 'doug':
            import hashlib
            cid=str(d.get('carta','')); fonte=str(d.get('fonte','manual'))[:150]; texto=str(d.get('texto',''))
            uid=hashlib.sha256((nb+'|'+cid+'|'+fonte+'|'+texto).encode()).hexdigest()[:24]
            T._gep({'acao':'episodio','origem':'uso_programa','entrada':'significado cadastrado e aprovado; fonte interpretativa, não evidência experimental','nos':[{'nome':cid,'texto':cid,'camada':'cartas'},{'nome':'manual_'+uid,'texto':(fonte+' | '+texto)[:600],'camada':'manuais'}]})
        if ac == 'bib_regioes_salvar' and r.get('ok') and pf == 'doug':
            import hashlib
            for reg in r.get('regioes',[]):
                cid=str(d.get('carta',''))
                uid=hashlib.sha256((nb+'|'+cid+'|'+str([reg[k] for k in ('x','y','w','h')])).encode()).hexdigest()[:24]
                texto=' | '.join(x for x in (reg['nome'],reg.get('identidade',''),reg.get('descricao',''),reg.get('tradicao',''),reg.get('fonte','')) if x)
                T._gep({'acao':'episodio','origem':'uso_programa','entrada':'observação simbólica do usuário; interpretação não validada', 'nos':[{'nome':cid,'texto':cid,'camada':'cartas'},{'nome':'regiao_'+uid,'texto':texto[:600],'camada':'regioes'}]})
        try:
            r = self._com_pontos(ac, pf, r, dd)
        except OSError as e:                                   # pontos nunca derrubam o treino
            print('aviso: pontos não gravados:', e, flush=True)
        return r

    def _ler_mesa(self, pf, dd=None):
        """leitura carta por carta da mesa livre (na ordem em que saíram) e o resumo final da tiragem inteira."""
        from taro.motor import _resumo_tiragem
        T = self.taro
        m = dd if (dd or {}).get('cartas') else T.mesa(pf)      # a tela manda a mesa que está vendo (visitante não grava)
        if any(str(c.get('id')) not in C_IDS for c in m.get('cartas') or []):
            raise ValueError('carta desconhecida na mesa')
        cartas = sorted(m.get('cartas') or [], key=lambda c: c.get('ordem', 0))
        if not cartas:
            raise ValueError('A mesa está vazia: ponha as cartas antes de ler.')
        tir = TIRAGENS.get(m.get('tiragem') or '') or TIRAGENS_BARALHO.get(m.get('tiragem') or '')
        tb = self._tabelas()
        bar = self.biblioteca.padrao(pf,tb.get('mesa',''))
        sig_manual = {}
        simbolos = {}
        if bar:
            try:
                simbolos = self.biblioteca.contexto_baralho(bar,pf,tb['tabelas'].get(bar,{}))['cartas']
                sig_manual = {cid:c['manual'] for cid,c in simbolos.items() if c['manual']}
            except Exception as e:
                print('aviso: significados do manual não lidos:', e, flush=True)
        stats = T.estatisticas().get('por_carta', {}) if pf == 'doug' else {}
        meus = T.meus_sentidos(pf)
        lista = []
        from taro.mesa_semantica import estado, resposta
        for i, c in enumerate(cartas):
            regra = estado(c)
            v = T._carta_vista(c['id'], regra['invertida'], stats if isinstance(stats, dict) else {}, meus)
            v.pop('svg', None)
            v.update(regra)
            v['sentido_tradicional'] = v['sentido']
            if v.get('meu_sentido'): v['sentido'] = v['meu_sentido']
            pos = tir['posicoes'][i] if tir and i < len(tir['posicoes']) else f'Carta {i + 1}'
            v.update({'ordem': i + 1, 'posicao': pos, 'tags': c.get('tags') or [], 'nota': c.get('nota') or '', 'pulso': c.get('pulso') or '',
                      'brilho': c.get('brilho') or '', 'intensidade': c.get('intensidade') or 0, 'gif': c.get('gif') or '', 'manual': sig_manual.get(c['id'], ''), 'regioes_simbolicas':simbolos.get(c['id'],{}).get('regioes',[])})
            lista.append(v)
        from taro.relacoes import relacoes
        pares = relacoes(lista)
        resumo = _resumo_tiragem(lista)
        resumo.extend(f"{p['cartas'][0]} ↔ {p['cartas'][1]}: {'; '.join(p['motivos'])}" for p in pares[:12])
        sn = resposta(lista)
        maiores = [c['nome'] for c in lista if c['escopo']=='geral']
        menores = [c['nome'] for c in lista if c['escopo']=='especifico']
        if maiores: resumo.append('Abrangência geral (todos os aspectos da questão): '+', '.join(maiores))
        if menores: resumo.append('Detalhes específicos da questão: '+', '.join(menores))
        if len(lista) == 1:
            sintese = f"Uma carta só: {lista[0]['nome']}{' invertida' if lista[0]['invertida'] else ''} responde direto: {lista[0]['sentido']}."
        else:
            a, z = lista[0], lista[-1]
            meio = lista[1:-1]
            sintese = (f"Começa com {a['nome']}{' invertida' if a['invertida'] else ''} ({a['sentido']})"
                       + (f", passa por {', '.join(x['nome'] for x in meio)}" if meio else '')
                       + f" e termina em {z['nome']}{' invertida' if z['invertida'] else ''} ({z['sentido']}).")
        from taro.evolucao import integrar_marcacoes
        if maiores: sintese += ' Panorama geral: '+', '.join(maiores)+'.'
        if menores: sintese += ' Especificações: '+', '.join(menores)+'.'
        marcacoes=integrar_marcacoes(lista,T.pulsos())
        if marcacoes['texto']:sintese += ' '+marcacoes['texto']
        termos=[f"{c['nome']}: "+', '.join(r['nome']+(' — '+r['identidade'] if r.get('identidade') else '') for r in c['regioes_simbolicas'][:12]) for c in lista if c['regioes_simbolicas']]
        if termos:sintese += ' Elementos anotados para reflexão: '+'; '.join(termos)+'.' 
        return {'marcacoes':marcacoes,'pergunta': m.get('pergunta') or '', 'tiragem': tir['nome'] if tir else 'Mesa livre', 'cartas': lista, 'resumo': resumo,
                'sim_nao': sn, 'sintese': sintese, 'baralho': bar, 'relacoes': pares, 'contexto_relacional': __import__('taro.evolucao',fromlist=['contexto']).contexto(lista,m.get('tema','geral'),m.get('pergunta',''))}

    def _com_pontos(self, ac, pf, r, dd):
        if pf == 'visitante' or not isinstance(r, dict):
            return r
        ev = None
        if ac == 'selar' and r.get('tentativa'):
            ev = PT.registrar(self.dados, pf, 'tentativa', {'tipo': (r.get('bloco') or {}).get('tipo'), 'acertou': r['tentativa'].get('acertou'), 'acaso': r.get('acaso')})
        elif ac == 'fechar_bloco':
            ev = PT.registrar(self.dados, pf, 'bloco', r)
        elif ac == 'ex_responder' and r.get('gravado') is not False:
            ev = PT.registrar(self.dados, pf, 'exercicio', r)
        elif ac == 'guardar_mesa':
            ev = PT.registrar(self.dados, pf, 'selada' if (dd or {}).get('conferir_em') else 'leitura', {})
        if ev:
            r = dict(r, pontos=ev)
        return r

    def _aprendizado(self):
        T = self.taro
        out = {'aprende': self.gep.ok, 'erro_gep': self.gep.erro or T.aviso_gep, 'estatistica': T.estatisticas()['geral'], 'grafos': []}
        for nome, fio in (('tarot', self.gep), ('motor_treino', self.gep_treino)):
            if not fio.ok:
                out['grafos'].append({'nome': nome, 'erro': fio.erro or 'desligado'})
                continue
            try:
                info = fio.pedir({'acao': 'resumo'})
                info.update({'nome': nome, 'ligacoes': info.get('ligacoes',[]) if getattr(fio,'local',False) else ligacoes_aprendidas(info['arquivo'])})
                out['grafos'].append(info)
            except Exception as e:
                out['grafos'].append({'nome': nome, 'erro': str(e)})
        return out


def ligacoes_aprendidas(arquivo, limite=15):
    """lê (só leitura) as ligações que o uso e o retorno do doug mais reforçaram ou enfraqueceram."""
    import sqlite3
    from pathlib import Path
    con = sqlite3.connect(Path(os.path.abspath(arquivo)).as_uri() + '?mode=ro', uri=True)
    try:
        nomes = dict(con.execute('SELECT id, texto FROM gep_nos').fetchall())
        linhas = con.execute("SELECT de, para, peso, usos, sucessos, falhas FROM gep_arestas WHERE tipo='coativacao' AND (sucessos+falhas)>0 "
                             "AND de NOT LIKE '%:tiragem_%' AND para NOT LIKE '%:tiragem_%' "
                             "ORDER BY ABS(sucessos-falhas) DESC, usos DESC LIMIT ?", (limite,)).fetchall()
    finally:
        con.close()
    return [{'de': nomes.get(a, a)[:70], 'para': nomes.get(b, b)[:70], 'peso': round(p, 3), 'usos': u, 'sucessos': s, 'falhas': f}
            for a, b, p, u, s, f in linhas]


def semear_grafo():
    try:
        from taro.gep_taro import semear
        semear(TIRAGENS, list(TEMAS))
    except Exception as e:
        print('aviso: grafo GEP não semeado:', e, flush=True)


if __name__ == '__main__':
    preparar_saida_sem_console('tarot')
    if ja_aberto(PORTA, 'tarot') and '--celular' in sys.argv:
        print('O Tarô já está aberto sem o acesso do celular. Feche-o e abra de novo por INICIAR_CELULAR.bat.', flush=True)
        sys.exit(1)
    if ja_aberto(PORTA, 'tarot') and '--sem-janela' not in sys.argv:
        if PORTATIL and sys.platform=='win32':
            from nucleo_portatil import erro_desktop
            erro_desktop('O TARÔ já está aberto. Use a janela existente.')
        else: janela_edge(f'http://127.0.0.1:{PORTA}/', 'tarot')
        sys.exit(0)
    if not PORTATIL: semear_grafo()    # estrutura do grafo (cartas, pulsos, tiragens, regras) uma vez, antes de a janela abrir
    ProgramaTaro('tarot', 'Tarô · Treino de Leitura', AQUI, PORTA, versao='1.0').rodar(sem_janela='--sem-janela' in sys.argv)
