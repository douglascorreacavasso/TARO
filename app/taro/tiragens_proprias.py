# -*- coding: utf-8 -*-
"""TARÔ · EDITOR DE TIRAGENS PRÓPRIAS (item 14 da lista de domingo; Claude, 01/12/2026).

O doug cria tiragens suas: escolhe o nome, escreve as posições, muda a ordem, duplica uma tiragem do acervo e ajusta. A tiragem criada entra na lista
«Tiragem» do programa (grupo «Minhas tiragens») e funciona como qualquer outra: sorteio com semente, retorno, histórico, exportação e exercícios.
Regras:
  • as tiragens do acervo (32) e as de cada tipo de baralho (11) nunca são alteradas: o editor só cria, edita e apaga as dele;
  • apagar não destrói: a tiragem some da lista mas fica guardada, para as leituras antigas continuarem abrindo;
  • tamanho limitado (nome até 60 caracteres, posição até 60, de 1 a 12 posições, até 60 tiragens próprias); texto sem caracteres de controle;
  • o Visitante vê mas não grava."""
import datetime
import re
import secrets

MAX_TIRAGENS, MAX_POS, MAX_NOME, MAX_TEXTO = 60, 12, 60, 60
GRUPO = "Minhas tiragens"
_CHAVE = re.compile(r"^[a-z0-9]{4,12}$")


def _texto(v, rotulo, maximo, obrigatorio=True):
    if v is None:
        v = ""
    if not isinstance(v, str):
        raise ValueError(f"{rotulo}: escreva texto.")
    v = re.sub(r"[\x00-\x1f\x7f]", " ", v)
    v = re.sub(r"\s+", " ", v).strip()
    if obrigatorio and not v:
        raise ValueError(f"{rotulo}: não pode ficar vazio.")
    if len(v) > maximo:
        raise ValueError(f"{rotulo}: no máximo {maximo} caracteres.")
    return v


class TiragensPropriasAPI:
    def _tp_arq(self):
        d = self._ler_arq("tiragens_proprias.json", {"tiragens": []})
        if not isinstance(d, dict) or not isinstance(d.get("tiragens"), list):
            d = {"tiragens": []}
        return d

    def _tp_registrar(self, t):
        """põe a tiragem no dicionário do programa (as chaves próprias começam com u_)"""
        alvo = self._tiragens_dict()
        alvo["u_" + t["id"]] = {"nome": t["nome"], "grupo": GRUPO, "posicoes": list(t["posicoes"]), "oculta": bool(t.get("apagada"))}

    def tp_carregar(self):
        for t in self._tp_arq()["tiragens"]:
            if _CHAVE.match(str(t.get("id", ""))):
                self._tp_registrar(t)

    @staticmethod
    def _tp_publica(t):
        return {"id": t["id"], "chave": "u_" + t["id"], "nome": t["nome"], "posicoes": t["posicoes"], "criada": t.get("criada", ""), "editada": t.get("editada", "")}

    def tp_lista(self, pf):
        return {"tiragens": [self._tp_publica(t) for t in self._tp_arq()["tiragens"] if not t.get("apagada")],
                "limites": {"max_tiragens": MAX_TIRAGENS, "max_posicoes": MAX_POS, "max_nome": MAX_NOME, "max_texto": MAX_TEXTO}}

    def tp_salvar(self, pf, d):
        """cria ou edita; d = {id?, nome, posicoes:[texto,...]}"""
        self._perfil_ok(pf)                                          # Visitante não grava
        nome = _texto(d.get("nome"), "Nome da tiragem", MAX_NOME)
        pos = d.get("posicoes")
        if not isinstance(pos, list) or not 1 <= len(pos) <= MAX_POS:
            raise ValueError(f"A tiragem precisa de 1 a {MAX_POS} posições.")
        pos = [_texto(p, f"Posição {i + 1}", MAX_TEXTO) for i, p in enumerate(pos)]
        agora = datetime.datetime.now().isoformat(timespec="seconds")
        with self.trava:
            dados = self._tp_arq()
            tid = str(d.get("id") or "")
            if tid:
                t = next((x for x in dados["tiragens"] if x.get("id") == tid and not x.get("apagada")), None)
                if t is None:
                    raise ValueError("Tiragem própria não encontrada.")
                t.update(nome=nome, posicoes=pos, editada=agora)
            else:
                if sum(1 for x in dados["tiragens"] if not x.get("apagada")) >= MAX_TIRAGENS:
                    raise ValueError(f"Limite de {MAX_TIRAGENS} tiragens próprias: apague alguma antes.")
                tid = secrets.token_hex(4)
                t = {"id": tid, "nome": nome, "posicoes": pos, "criada": agora}
                dados["tiragens"].append(t)
            self._gravar_arq("tiragens_proprias.json", dados)
            self._tp_registrar(t)
        return self._tp_publica(t)

    def tp_apagar(self, pf, tid):
        self._perfil_ok(pf)
        with self.trava:
            dados = self._tp_arq()
            t = next((x for x in dados["tiragens"] if x.get("id") == str(tid) and not x.get("apagada")), None)
            if t is None:
                raise ValueError("Tiragem própria não encontrada.")
            t["apagada"] = datetime.datetime.now().isoformat(timespec="seconds")
            self._gravar_arq("tiragens_proprias.json", dados)
            self._tp_registrar(t)                                      # continua existindo (oculta) para as leituras antigas
        return {"ok": True}
