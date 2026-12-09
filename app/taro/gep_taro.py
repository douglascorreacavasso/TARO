# -*- coding: utf-8 -*-
"""TARÔ · estrutura do grafo de aprendizado (CONTRATO GEP V1). Usa a biblioteca única gep.py da FORJA, sem formato próprio.
Arquivo: E:\\NERAEL_GEP\\tarot.gep.sqlite (NUCLEO_GEP_DIR muda a pasta só em teste). O programa NUNCA escreve no cérebro (.ngb).

Aqui só se SEMEIA a estrutura (origem 'claude_infraestrutura', não é aprendizado): 78 cartas, naipes, signos/planetas
(Golden Dawn), tiragens e suas posições, regras. O aprendizado de verdade entra durante o uso, pelo fio GEP do núcleo
(_NUCLEO_ROBOS/nucleo_app.py): cada leitura é um episódio (uso_programa) e cada "fez sentido / não" é um episódio com
feedback (douglas_feedback), que reforça ou enfraquece as ligações carta–sentido–posição–assunto. Claude, 20/11/2026."""
import os
import sys

GEP_DIR = os.environ.get("TARO_GEP_DIR", r"C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\CONTRATO_GRAFO_PROGRAMAS")


def caminho():
    return os.path.join(os.environ.get("NUCLEO_GEP_DIR", r"E:\NERAEL_GEP"), "tarot.gep.sqlite")


def semear(tiragens, temas):
    if GEP_DIR not in sys.path:
        sys.path.insert(0, GEP_DIR)
    from gep import GEP
    from . import cartas as C
    g = GEP("tarot", caminho(), versao_programa="V1", autor="tarot")
    try:
        if g.con.execute("SELECT 1 FROM gep_nos WHERE id='tarot:regra_controle'").fetchone():
            return False                                     # já semeado
        ci = "claude_infraestrutura"
        with g.lote():
            g.no("arcanos_maiores", "os 22 arcanos maiores", camada="naipes", origem=ci)
            for nk, (nome, elem) in C.NAIPES.items():
                g.no(f"naipe_{nk}", f"naipe de {nome} ({elem})", camada="naipes", fatos={"elemento": elem}, origem=ci)
            for i, s in enumerate(C.SIGNOS):
                g.no(f"signo_{i}", s, camada="signos", origem=ci)
            g.no("sentido_normal", "carta em pé", camada="sentidos", origem=ci)
            g.no("sentido_invertido", "carta invertida", camada="sentidos", origem=ci)
            g.aresta("tarot:sentido_normal", "tarot:sentido_invertido", "oposto_de", 1.0, origem=ci)
            from .treino_api import PULSOS_PADRAO
            for p in PULSOS_PADRAO:
                g.no(f"pulso_{p['id']}", f"pulso {p['nome']} ({p['letra']}): {p['sentido']}", camada="pulsos", origem=ci)
            g.aresta("tarot:pulso_claro", "tarot:pulso_escuro", "oposto_de", 1.0, origem=ci)
            for c in C.CARTAS:
                nid = g.no(c["id"], f"{c['nome']}: {c['normal']}", camada="cartas",
                           fatos={"naipe": c["naipe"], "numero": c["numero"], "astro": c["astro"], "sim_nao": c["sim_nao"]}, origem=ci)
                g.aresta(nid, "tarot:arcanos_maiores" if c["naipe"] == "maiores" else f"tarot:naipe_{c['naipe']}", "parte_de", 1.0, origem=ci)
            for s, mid in enumerate(C.MAIOR_DO_SIGNO):
                g.aresta(f"tarot:{mid}", f"tarot:signo_{s}", "similar_a", 1.0, fatos={"tradicao": "Golden Dawn"}, origem=ci)
            for k, (menor, _reg) in enumerate(C.DECANATOS):
                g.aresta(f"tarot:{C.POR_NOME[menor]['id']}", f"tarot:signo_{k // 3}", "similar_a", 0.6,
                         fatos={"decanato": k % 3 + 1, "tradicao": "Golden Dawn"}, origem=ci)
            for tid, t in tiragens.items():
                rid = g.no(f"tiragem_{tid}", t["nome"], tipo="receita", camada="tiragens", fatos={"cartas": len(t["posicoes"])}, origem=ci)
                ant = None
                for i, p in enumerate(t["posicoes"]):
                    pid = g.no(f"pos_{tid}_{i + 1}", f"{t['nome']}, posição {i + 1}: {p}", camada="posicoes", origem=ci)
                    g.aresta(pid, rid, "parte_de", 1.0, origem=ci)
                    if ant:
                        g.aresta(ant, pid, "antes_de", 1.0, origem=ci)
                    ant = pid
            for t in temas:
                g.no(f"tema_{t}", f"assunto da pergunta: {t}", camada="temas", origem=ci)
            g.no("controle", "carta de controle (sorteada fora da leitura, para comparar com o acaso)", camada="controle", origem=ci)
            g.no("regra_semente", "todo sorteio usa uma semente gravada; a mesma semente repete as mesmas cartas", tipo="regra", camada="regras", origem=ci)
            g.no("regra_sim_nao", "em pé vale a tendência da carta; invertida: sim→talvez, talvez→não, não→não", tipo="regra", camada="regras", origem=ci)
            g.no("regra_controle", "o retorno mistura uma carta de fora da leitura; ela só é revelada depois", tipo="regra", camada="regras", origem=ci)
            g.no("regra_tom_honesto", "o texto é reflexão, nunca certeza; acerto sempre comparado com o controle", tipo="regra", camada="regras", origem=ci)
            g.variavel("chance_invertida", 0.5, 0.0, 1.0, "proporção", origem=ci)
        return True
    finally:
        g.fechar()
