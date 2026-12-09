# -*- coding: utf-8 -*-
"""TARÔ · MANUAL DO BARALHO do doug (item 09 da lista de domingo; Claude, 06/12/2026).

Cada baralho da pasta D:\\TAROT (que o programa só LÊ) ganha um manual escrito pelo doug: de que tipo é (78, 22, 56…), de que escola (Waite, Marselha, Thoth),
uma descrição, como ele lê com esse baralho, observações gerais e uma nota para cada carta («como ESTE baralho mostra esta carta»). O manual fica em
manuais_baralho.json, na pasta DADOS, por perfil (o Visitante não grava), e pode virar um documento (.docx, ou .md se o Word não estiver disponível) na pasta SAIDA.
Nada aqui altera a pasta dos baralhos nem as imagens: só guarda texto do doug e confere que o nome do baralho existe na pasta."""
import datetime
import os
import re

from . import baralhos as B
from . import cartas as C
from . import tipos_baralho as TB

MAX_DESC, MAX_REGRAS, MAX_NOTAS, MAX_CARTA = 500, 1500, 3000, 300


def _texto(v, rotulo, maximo):
    if v is None:
        v = ""
    if not isinstance(v, str):
        raise ValueError(f"{rotulo}: escreva texto.")
    v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", v).strip()          # mantém quebras de linha e tabulação
    if len(v) > maximo:
        raise ValueError(f"{rotulo}: no máximo {maximo} caracteres.")
    return v


def _nome_seguro(nome):
    s = re.sub(r"[^\w\-]+", "_", nome, flags=re.UNICODE).strip("_")[:60] or "baralho"
    return "baralho_" + s if s.upper() in ("CON", "PRN", "AUX", "NUL") else s


class ManualBaralhoAPI:
    def _mb_arq(self):
        d = self._ler_arq("manuais_baralho.json", {"perfis": {}})
        if not isinstance(d, dict) or not isinstance(d.get("perfis"), dict):
            d = {"perfis": {}}
        return d

    @staticmethod
    def _mb_existe(nome):
        if not isinstance(nome, str) or not nome or len(nome) > 200:
            raise ValueError("Baralho inválido.")
        lista = B.listar()
        if not lista.get("existe") or nome not in {b["nome"] for b in lista["baralhos"]}:
            raise ValueError("Esse baralho não está na pasta dos baralhos.")
        return next(b for b in lista["baralhos"] if b["nome"] == nome)

    def mb_ver(self, pf, nome):
        info = self._mb_existe(nome)
        m = self._mb_arq()["perfis"].get(pf, {}).get(nome, {})
        base = {"descricao": "", "regras": "", "notas": "", "tipo": "", "escola": "", "cartas": {}, "atualizado": ""}
        base.update(m)
        return dict(base, nome=nome, imagens=info["imagens"], tipo_sugerido=info.get("tipo_sugerido") or [],
                    tipos={k: t["nome"] for k, t in TB.TIPOS.items()}, escolas=list(TB.ESCOLAS), anotadas=sum(1 for v in base["cartas"].values() if v.strip()))

    def mb_salvar(self, pf, nome, d):
        self._perfil_ok(pf)                                            # Visitante não grava
        self._mb_existe(nome)
        if not isinstance(d, dict):
            raise ValueError("Dados inválidos.")
        tipo = str(d.get("tipo") or "")
        escola = str(d.get("escola") or "")
        if tipo and tipo not in TB.TIPOS:
            raise ValueError("Tipo de baralho desconhecido.")
        if escola and escola not in TB.ESCOLAS:
            raise ValueError("Escola desconhecida.")
        cartas = d.get("cartas") or {}
        if not isinstance(cartas, dict) or len(cartas) > 78:
            raise ValueError("Notas das cartas inválidas.")
        limpas = {}
        for cid, nota in cartas.items():
            if cid not in C.POR_ID:
                raise ValueError("Carta desconhecida: " + str(cid)[:20])
            nota = _texto(nota, f"Nota de {C.POR_ID[cid]['nome']}", MAX_CARTA)
            if nota:
                limpas[cid] = nota
        novo = {"descricao": _texto(d.get("descricao"), "Descrição", MAX_DESC), "regras": _texto(d.get("regras"), "Como eu leio", MAX_REGRAS), "notas": _texto(d.get("notas"), "Observações", MAX_NOTAS),
                "tipo": tipo, "escola": escola, "cartas": limpas, "atualizado": datetime.datetime.now().isoformat(timespec="seconds")}
        with self.trava:
            dados = self._mb_arq()
            dados["perfis"].setdefault(pf, {})[nome] = novo
            self._gravar_arq("manuais_baralho.json", dados)
        return {"ok": True, "anotadas": len(limpas), "atualizado": novo["atualizado"]}

    def mb_documento(self, pf, nome, pasta_saida):
        """grava o manual deste baralho como documento na pasta SAIDA e devolve o caminho"""
        m = self.mb_ver(pf, nome)
        if not (m["descricao"] or m["regras"] or m["notas"] or m["anotadas"]):
            raise ValueError("O manual deste baralho ainda está vazio: escreva algo e salve antes de gerar o documento.")
        pasta = os.path.join(pasta_saida, "manuais_baralho")
        os.makedirs(pasta, exist_ok=True)
        base = os.path.join(pasta, _nome_seguro(nome))
        tipo = TB.TIPOS[m["tipo"]]["nome"] if m["tipo"] else "não informado"
        linhas = [(c, C.sentido(C.POR_ID[c], False), C.sentido(C.POR_ID[c], True), m["cartas"][c]) for c in C.POR_ID if c in m["cartas"]]
        try:
            import docx
        except ModuleNotFoundError:
            docx = None
        if docx:
            d = docx.Document()
            d.add_heading(f"Manual do baralho: {nome}", 0)
            d.add_paragraph(f"Tipo: {tipo} · Escola: {m['escola'] or 'não informada'} · {m['imagens']} imagens · atualizado em {m['atualizado'][:16].replace('T', ' ')}")
            for tit, txt in (("Descrição", m["descricao"]), ("Como eu leio com este baralho", m["regras"]), ("Observações", m["notas"])):
                if txt:
                    d.add_heading(tit, 1)
                    d.add_paragraph(txt)
            d.add_heading(f"Cartas anotadas ({len(linhas)} de 78)", 1)
            if linhas:
                t = d.add_table(rows=1, cols=4)
                for i, h in enumerate(("Carta", "Sentido no programa (em pé)", "Em pé invertida", "Nota deste baralho")):
                    t.rows[0].cells[i].text = h
                for cid, a, b, nota in linhas:
                    cel = t.add_row().cells
                    for i, v in enumerate((C.POR_ID[cid]["nome"], a, b, nota)):
                        cel[i].text = v
            caminho = base + ".docx"
            d.save(caminho)
        else:
            md = [f"# Manual do baralho: {nome}", "", f"Tipo: {tipo} · Escola: {m['escola'] or 'não informada'} · {m['imagens']} imagens", ""]
            for tit, txt in (("Descrição", m["descricao"]), ("Como eu leio com este baralho", m["regras"]), ("Observações", m["notas"])):
                if txt:
                    md += [f"## {tit}", "", txt, ""]
            md += [f"## Cartas anotadas ({len(linhas)} de 78)", ""]
            md += [f"- **{C.POR_ID[cid]['nome']}**: {nota}  (programa: {a})" for cid, a, b, nota in linhas]
            caminho = base + ".md"
            with open(caminho, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(md) + "\n")
        return {"arquivo": caminho, "formato": os.path.splitext(caminho)[1][1:]}
