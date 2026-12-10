# -*- coding: utf-8 -*-
"""TARÔ · Biblioteca de baralhos (feedback do doug, 02/12/2026). Claude.

Cada pasta de D:\\TAROT (só leitura, nada é movido) vira um baralho da biblioteca com:
- um MODELO (que cartas ele tem): tarô de 78, só maiores (22), cigano/Lenormand (36), baralho comum de 52, baralho de 55
  (52 + 3 extras: dois curingas e a carta extra), ou livre (N cartas numeradas);
- a foto de cada carta ligada à carta do modelo (o doug liga; o programa só sugere pela ordem dos arquivos);
- o significado de cada carta, escrito pelo doug ou EXTRAÍDO DO MANUAL EM FOTO (OCR com o Tesseract instalado no PC,
  português + inglês). O texto lido é cortado em pedaços pelos nomes das cartas e cada pedaço vira sugestão para conferir.
Fotos do manual enviadas pela tela ficam em DADOS\\manual_fotos\\<baralho>\\. Nada sai do PC."""
import base64
import json
import os
import re
import subprocess
import shutil
import sys
import threading
import unicodedata

from . import baralhos as B
from . import cartas as C

TESSERACT = os.environ.get("TARO_TESSERACT") or shutil.which("tesseract") or (r"C:\Program Files\Tesseract-OCR\tesseract.exe" if sys.platform=="win32" else "")
IDIOMAS_OCR = "por+eng"
TEMPO_OCR_S = 120
LIMITE_FOTO = 15 * 1024 * 1024
SIGNIFICADO_MAX = 4000

NAIPES_COMUNS = [("paus", "Paus", "♣"), ("copas", "Copas", "♥"), ("espadas", "Espadas", "♠"), ("ouros", "Ouros", "♦")]
VALORES_COMUNS = ["Ás", "2", "3", "4", "5", "6", "7", "8", "9", "10", "Valete", "Dama", "Rei"]
CIGANO = ["Cavaleiro", "Trevo", "Navio", "Casa", "Árvore", "Nuvens", "Serpente", "Caixão", "Buquê", "Foice", "Chicote", "Pássaros",
          "Criança", "Raposa", "Urso", "Estrela", "Cegonha", "Cachorro", "Torre", "Jardim", "Montanha", "Caminhos", "Ratos", "Coração",
          "Anel", "Livro", "Carta", "Homem", "Mulher", "Lírios", "Sol", "Lua", "Chave", "Peixes", "Âncora", "Cruz"]
SIMBOLO_TAROT = {"maiores": "✦", "paus": "♣", "copas": "♥", "espadas": "♠", "ouros": "♦"}


def _comum(n_extras):
    out = []
    for nk, nn, s in NAIPES_COMUNS:
        for i, v in enumerate(VALORES_COMUNS):
            out.append({"id": f"c_{nk}_{i + 1:02d}", "nome": f"{v} de {nn}", "numero": v, "naipe": nk, "simbolo": s})
    extras = [("c_curinga_1", "Curinga 1", "🃏"), ("c_curinga_2", "Curinga 2", "🃏"), ("c_extra", "Carta extra", "✧")][:n_extras]
    out += [{"id": i, "nome": n, "numero": "", "naipe": "extra", "simbolo": s} for i, n, s in extras]
    return out


def _tarot(so_maiores=False):
    return [{"id": c["id"], "nome": c["nome"], "numero": c["numero"], "naipe": c["naipe"], "simbolo": SIMBOLO_TAROT.get(c["naipe"], "✦")}
            for c in C.CARTAS if not so_maiores or c["naipe"] == "maiores"]


MODELOS = {
    "tarot78": {"nome": "Tarô completo (78)", "cartas": _tarot()},
    "maiores22": {"nome": "Só arcanos maiores (22)", "cartas": _tarot(True)},
    "cigano36": {"nome": "Cigano / Lenormand (36)", "cartas": [{"id": f"l_{i + 1:02d}", "nome": n, "numero": str(i + 1), "naipe": "cigano", "simbolo": "✧"}
                                                             for i, n in enumerate(CIGANO)]},
    "comum52": {"nome": "Baralho comum (52)", "cartas": _comum(0)},
    "comum55": {"nome": "Baralho de 55 (52 + 2 curingas + 1 extra)", "cartas": _comum(3)},
}
for _m in MODELOS.values():
    _m["n"] = len(_m["cartas"])
    _m["por_id"] = {c["id"]: c for c in _m["cartas"]}


def modelo_livre(n):
    n = max(1, min(200, int(n or 1)))
    return [{"id": f"x_{i + 1:03d}", "nome": f"Carta {i + 1}", "numero": str(i + 1), "naipe": "livre", "simbolo": "✧"} for i in range(n)]


def sugerir_modelo(n_imagens, nome=""):
    """pelo nome da pasta e pelo número de imagens; o doug confirma."""
    nm = _sem_acento(nome or "")
    if "cigano" in nm or "lenormand" in nm:
        return "cigano36"
    if "taro" in nm or "tarot" in nm:
        return "tarot78"
    return "tarot78"  # quantidade de fotos não determina a tradição nem a completude


def _sem_acento(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(ch) != "Mn")


def separar_paginas(arquivos, info):
    """Partição estável: páginas não voltam à galeria ao importar cartas novas."""
    paginas=set(info.get('manual_paginas', []))
    arquivadas=set(info.get('arquivadas', []))
    livres = [a for a in arquivos if a not in paginas and a not in arquivadas]
    manual = [a for a in arquivos if a in paginas and a not in arquivadas]
    ordem = info.get('manual_ordem', [])
    if ordem:
        validos = set(manual)
        manual = list(dict.fromkeys([a for a in ordem if a in validos] + manual))
    return livres, manual

class Biblioteca:
    def __init__(self, pasta_dados):
        self.dados = pasta_dados
        self.arq = os.path.join(pasta_dados, "biblioteca.json")
        self.trava = threading.Lock()

    # ------------------------------------------------------------------ guardar
    def _ler(self):
        try:
            with open(self.arq, encoding="utf-8") as f:
                d=json.load(f)
                if not isinstance(d,dict) or not isinstance(d.get("baralhos"),dict):raise ValueError("Estrutura inválida")
                return d
        except FileNotFoundError:
            return {"baralhos": {}}
        except (OSError, ValueError) as e:
            raise ValueError("Biblioteca não pôde ser lida. Preserve biblioteca.json e confira o backup antes de editar.") from e

    def _gravar(self, d):
        tmp = self.arq + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        if os.path.isfile(self.arq):
            shutil.copy2(self.arq, self.arq+".bak.tmp")
            os.replace(self.arq+".bak.tmp",self.arq+".bak")
        os.replace(tmp, self.arq)

    def _cartas_do(self, info):
        m = info.get("modelo") or "livre"
        return MODELOS[m]["cartas"] if m in MODELOS else [dict(c,nome=info.get("nomes_livres",{}).get(c["id"],c["nome"])) for c in modelo_livre(info.get("n_livre") or 1)]

    def _migrar_manual(self, nome, arquivos):
        with self.trava:
            d=self._ler(); info=d['baralhos'].get(nome,{})
            if info.get('classe')=='manual' and 'manual_paginas' not in info:
                info['manual_paginas']=[a for a in arquivos if a not in info.get('arquivadas', [])]
                # Preserve vínculos e textos antigos no backup e no registro, sem alterar arquivos.
                self._gravar(d)
            return info

    def guardar_volume(self,nome,arquivo,paginas,origem):
        with self.trava:
            d=self._ler();info=d['baralhos'].setdefault(nome,{})
            volumes=info.setdefault('manual_volumes',[])
            if not any(v['arquivo']==arquivo for v in volumes):
                volumes.append({'arquivo':arquivo,'paginas':paginas,'origem':origem});self._gravar(d)

    def importar_carta(self,nome,arquivo,bruto):
        try: aberto=B.abrir(nome,{})
        except ValueError: aberto=None
        if aberto is not None:self._migrar_manual(nome,[a['arquivo'] for a in aberto['arquivos']])
        r=B.importar(nome,arquivo,bruto)
        return r

    def classificar_pagina(self,nome,arquivo,manual=True):
        B.caminho_imagem(nome,arquivo)
        self._migrar_manual(nome,[a['arquivo'] for a in B.abrir(nome,{})['arquivos']])
        with self.trava:
            d=self._ler();info=d['baralhos'].setdefault(nome,{})
            p=info.setdefault('manual_paginas',[])
            if manual and arquivo not in p:p.append(arquivo)
            if not manual and arquivo in p:p.remove(arquivo)
            self._gravar(d)
        return {'ok':True}

    def ordenar_manual(self,nome,arquivos):
        if not isinstance(arquivos,list) or not all(isinstance(a,str) for a in arquivos):
            raise ValueError('Lista de páginas inválida')
        atuais=self.abrir(nome)['manual_paginas']
        if len(arquivos)!=len(atuais) or set(arquivos)!=set(atuais):
            raise ValueError('A lista mudou; reabra o manual antes de ordenar')
        with self.trava:
            d=self._ler();d['baralhos'][nome]['manual_ordem']=list(arquivos);self._gravar(d)
        return {'ok':True}

    def arquivar_carta(self,nome,arquivo):
        B.caminho_imagem(nome,arquivo)
        with self.trava:
            d=self._ler();info=d['baralhos'].setdefault(nome,{})
            if arquivo in info.get('manual_paginas',[]):raise ValueError('A imagem pertence ao manual.')
            if arquivo not in info.setdefault('arquivadas',[]):info['arquivadas'].append(arquivo)
            self._gravar(d)
        return {'ok':True}

    def anexos_manual(self,nome):
        B._dentro(nome)
        from pathlib import Path
        pasta=Path(self._pasta_fotos(nome))
        return [{'arquivo':p.name,'bytes':p.stat().st_size} for p in sorted(pasta.iterdir()) if p.is_file() and not p.is_symlink() and p.suffix.lower() in ('.pdf','.jpg','.jpeg','.png','.webp','.bmp','.tif','.tiff')]

    def baixar_anexo_manual(self,nome,arquivo):
        from pathlib import Path
        import mimetypes
        if not isinstance(arquivo,str) or Path(arquivo).name!=arquivo or '/' in arquivo or '\\' in arquivo:raise ValueError('Nome inválido')
        if arquivo not in {a['arquivo'] for a in self.anexos_manual(nome)}:raise ValueError('Anexo não encontrado')
        p=Path(self._pasta_fotos(nome))/arquivo
        if p.stat().st_size>64*1024*1024:raise ValueError('Anexo excede 64 MB')
        return {'arquivo':arquivo,'mime':mimetypes.guess_type(arquivo)[0] or 'application/octet-stream','base64':base64.b64encode(p.read_bytes()).decode()}

    def texto_integral(self,nome):
        b=self.abrir(nome)
        return {'texto':'\n\n'.join('--- '+str(m.get('arquivo',''))+' ---\n'+str(m.get('texto','')) for m in b['manual']), 'paginas':len(b['manual'])}

    # ------------------------------------------------------------------ consultar
    def lista(self, tabelas=None):
        base = B.listar(interno=True)
        d = self._ler()["baralhos"]
        out = []
        conhecidos={b['nome'] for b in base['baralhos']}
        for nome in sorted(set(d)|set(tabelas or {})):
            if nome not in conhecidos:
                base['baralhos'].append({'nome':nome,'imagens':len((tabelas or {}).get(nome,{})), 'legado':True})
        for b in base["baralhos"]:
            info = d.get(b["nome"], {})
            ligadas = len({v.get("carta") for a,v in info.get("cartas", {}).items() if v.get("carta") and a not in info.get("manual_paginas",[]) and a not in info.get("arquivadas",[])})
            if info.get("classe")=="manual" and "manual_paginas" not in info:ligadas=0
            sig = sum(1 for v in info.get("significados", {}).values() if v.get("texto"))
            modelo = info.get("modelo") or sugerir_modelo(b["imagens"], b["nome"])
            manual_paginas = info.get("manual_paginas", [])
            capa = info.get("capa") or (manual_paginas[0] if manual_paginas else "") or next(iter((tabelas or {}).get(b["nome"],{})), "")
            out.append({"nome": b["nome"], "titulo": info.get("titulo",b["nome"]), "imagens": b["imagens"], "modelo": modelo, "modelo_confirmado": bool(info.get("modelo")),
                        "modelo_nome": MODELOS[modelo]["nome"] if modelo in MODELOS else f"Livre ({info.get('n_livre') or b['imagens']})",
                        "ligadas": ligadas, "significados": sig, "capa": capa,
                        "legado": b.get("legado",False), "classe":info.get("classe","baralho"), "total":info.get("total"), "paginas_manual":len(manual_paginas) if "manual_paginas" in info else (b["imagens"] if info.get("classe")=="manual" else 0), "imagens_cartas":max(0,b["imagens"]-len(manual_paginas)) if "manual_paginas" in info else (0 if info.get("classe")=="manual" else b["imagens"])})
        return {"pasta": base["pasta"], "existe": base["existe"], "baralhos": out,
                "modelos": {k: {"nome": v["nome"], "n": v["n"]} for k, v in MODELOS.items()}, "ocr": os.path.isfile(TESSERACT)}

    def abrir(self, nome, tabela_antiga=None):
        info = self._ler()["baralhos"].get(nome, {})
        aberto = B.abrir(nome, {})
        info = self._migrar_manual(nome,[a["arquivo"] for a in aberto["arquivos"]])
        livres,paginas = separar_paginas([a["arquivo"] for a in aberto["arquivos"]],info)
        modelo = info.get("modelo") or sugerir_modelo(len(livres), nome)
        if modelo == "livre" and not info.get("n_livre"):
            info["n_livre"] = len(aberto["arquivos"])
        cartas = self._cartas_do(dict(info, modelo=modelo))
        lig = {a: v.get("carta", "") for a, v in info.get("cartas", {}).items()}
        if modelo in ("tarot78", "maiores22") and tabela_antiga and not info.get("legado_migrado"):
            for a, c in tabela_antiga.items():           # o que o doug já ligou na aba Baralhos antiga vale aqui também
                lig.setdefault(a, c)
        por_carta = {}
        arquivos_validos=set(livres)
        for a, c in lig.items():
            if c and a in arquivos_validos:
                por_carta[c] = a
        sig = info.get("significados", {})
        return {"baralho": nome, "titulo": info.get("titulo",nome), "modelo": modelo, "modelo_confirmado": bool(info.get("modelo")), "n_livre": info.get("n_livre"),
                "modelos": {k: {"nome": v["nome"], "n": v["n"]} for k, v in MODELOS.items()},
                "arquivos": [{"arquivo": a["arquivo"], "carta": lig.get(a["arquivo"], "")} for a in aberto["arquivos"] if a["arquivo"] in arquivos_validos],
                "manual_paginas":paginas, "manual_volumes":info.get("manual_volumes",[]), "manual_anexos":self.anexos_manual(nome),
                "cartas": [dict(c, foto=por_carta.get(c["id"], ""), significado=(sig.get(c["id"]) or {}).get("texto", ""),
                                fonte=(sig.get(c["id"]) or {}).get("fonte", "")) for c in cartas],
                "arquivadas": info.get("arquivadas", []), "manual": info.get("manual", []), "capa": info.get("capa") or (paginas[0] if paginas else ""), "copias": aberto["copias"],
                "uso": aberto["uso"], "ocr": os.path.isfile(TESSERACT), "classe":info.get("classe","baralho"), "total":info.get("total"), "manual_de":info.get("manual_de", "")}

    # ------------------------------------------------------------------ mudar
    def definir_modelo(self, nome, modelo, n_livre=None):
        B.abrir(nome, {})
        if modelo not in MODELOS and modelo != "livre":
            raise ValueError("modelo desconhecido")
        with self.trava:
            d = self._ler()
            info = d["baralhos"].setdefault(nome, {})
            info["modelo"] = modelo
            if modelo == "livre":
                info["n_livre"] = max(1, min(200, int(n_livre or info.get("n_livre") or 1)))
            self._gravar(d)
        return {"ok": True}

    def ligar(self, nome, arquivo, carta):
        B.validar_ligacao(arquivo, "")
        B.caminho_imagem(nome, arquivo)
        with self.trava:
            d = self._ler()
            info = d["baralhos"].setdefault(nome, {})
            if arquivo in info.get("manual_paginas",[]):raise ValueError("Esta imagem pertence ao manual")
            ids = {c["id"] for c in self._cartas_do(info)} if info.get("modelo") else None
            if carta and ids is not None and carta not in ids:
                raise ValueError("essa carta não existe no modelo deste baralho")
            cs = info.setdefault("cartas", {})
            if carta:
                for a, v in list(cs.items()):
                    if v.get("carta") == carta and a != arquivo:
                        del cs[a]
                cs[arquivo] = {"carta": carta}
            else:
                cs.pop(arquivo, None)
            self._gravar(d)
        return {"ok": True}

    def ligar_em_ordem(self, nome):
        """liga as fotos às cartas na ordem dos arquivos (atalho; o doug confere e corrige uma a uma)."""
        aberto = B.abrir(nome, {})
        with self.trava:
            d = self._ler()
            info = d["baralhos"].setdefault(nome, {})
            if not info.get("modelo"):
                info["modelo"] = sugerir_modelo(len(aberto["arquivos"]), nome)
                if info["modelo"] == "livre":
                    info["n_livre"] = len(aberto["arquivos"])
            cartas = self._cartas_do(info)
            livres,_=separar_paginas([a["arquivo"] for a in aberto["arquivos"]],info)
            info["cartas"] = {a: {"carta": c["id"]} for a, c in zip(livres, cartas)}
            self._gravar(d)
        return {"ok": True, "ligadas": min(len(livres), len(cartas))}

    def capa(self, nome, arquivo):
        B.caminho_imagem(nome, arquivo)
        with self.trava:
            d = self._ler()
            d["baralhos"].setdefault(nome, {})["capa"] = arquivo
            self._gravar(d)
        return {"ok": True}

    def salvar_significado(self, nome, carta, texto, fonte="doug"):
        B.abrir(nome, {})
        texto = str(texto or "").strip()[:SIGNIFICADO_MAX]
        with self.trava:
            d = self._ler()
            info = d["baralhos"].setdefault(nome, {})
            sig = info.setdefault("significados", {})
            if texto:
                sig[str(carta)[:40]] = {"texto": texto, "fonte": fonte if fonte in ("doug", "manual (OCR)") else "doug"}
            else:
                sig.pop(str(carta), None)
            self._gravar(d)
        return {"ok": True}

    # ------------------------------------------------------------------ manual em foto (OCR)
    def _pasta_fotos(self, nome):
        seguro = re.sub(r"[^A-Za-z0-9_\- ]", "_", nome)[:80] or "baralho"
        p = os.path.join(self.dados, "manual_fotos", seguro)
        os.makedirs(p, exist_ok=True)
        return p

    def enviar_foto_manual(self, nome, arquivo, b64):
        B.abrir(nome, {})
        ext = os.path.splitext(str(arquivo or ""))[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"):
            raise ValueError("A foto do manual tem de ser imagem (jpg, png, webp, bmp ou tif).")
        if "," in (b64 or "")[:100]:
            b64 = b64.split(",", 1)[1]
        try:
            dados = base64.b64decode(b64 or "", validate=True)
        except Exception:
            raise ValueError("foto corrompida no envio")
        if not dados or len(dados) > LIMITE_FOTO:
            raise ValueError("foto vazia ou maior que 15 MB")
        p = self._pasta_fotos(nome)
        n = len([f for f in os.listdir(p) if not f.endswith(".txt")]) + 1
        cam = os.path.join(p, f"pagina_{n:03d}{ext}")
        with open(cam, "wb") as f:
            f.write(dados)
        return self.ler_manual(nome, ("enviada", os.path.basename(cam)))

    def ler_manual(self, nome, origem):
        """origem = ('baralho', arquivo dentro da pasta do baralho) ou ('enviada', arquivo em DADOS\\manual_fotos)."""
        if not os.path.isfile(TESSERACT):
            raise RuntimeError("O Tesseract (leitor de texto em imagem) não foi achado em " + TESSERACT)
        tipo, arq = origem
        if tipo == "baralho":
            cam, _ = B.caminho_imagem(nome, arq)
        else:
            p = os.path.realpath(self._pasta_fotos(nome))
            cam = os.path.realpath(os.path.join(p, os.path.basename(arq)))
            if not cam.startswith(p + os.sep) or not os.path.isfile(cam):
                raise ValueError("foto do manual não encontrada")
        r = subprocess.run([TESSERACT, cam, "stdout", "-l", IDIOMAS_OCR, "--psm", "3"], capture_output=True, timeout=TEMPO_OCR_S,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        texto = r.stdout.decode("utf-8", "replace").strip()
        if r.returncode != 0 and not texto:
            raise RuntimeError("O OCR não conseguiu ler esta foto: " + r.stderr.decode("utf-8", "replace")[-300:])
        with self.trava:
            d = self._ler()
            info = d["baralhos"].setdefault(nome, {})
            man = [m for m in info.get("manual", []) if not (m["origem"] == tipo and m["arquivo"] == arq)]
            man.append({"origem": tipo, "arquivo": arq, "texto": texto[:60000]})
            info["manual"] = man
            self._gravar(d)
        return {"ok": True, "texto": texto, "sugestoes": self.sugerir_significados(nome, texto)}

    def sugerir_significados(self, nome, texto=None):
        """corta o texto do manual pelos nomes das cartas: o pedaço depois de cada nome vira a sugestão daquela carta."""
        info = self._ler()["baralhos"].get(nome, {})
        if texto is None:
            texto = "\n".join(m["texto"] for m in info.get("manual", []))
        if not info.get("modelo"):
            n = len(B.abrir(nome, {})["arquivos"])
            info = dict(info, modelo=sugerir_modelo(n, nome), n_livre=info.get("n_livre") or n)
        cartas = self._cartas_do(info)
        texto = unicodedata.normalize("NFC", texto)
        plano = _sem_acento(texto)
        if len(plano) != len(texto):                       # posições têm de bater com o texto original
            plano = "".join(_sem_acento(ch)[:1] or " " for ch in texto)
        achados = []
        for c in cartas:
            nomes = {_sem_acento(c["nome"])}
            if c.get('naipe')=='maiores' and c['id'].startswith('m'):
                ingles=['the fool','the magician','the high priestess','the empress','the emperor','the hierophant','the lovers','the chariot','strength','the hermit','wheel of fortune','justice','the hanged man','death','temperance','the devil','the tower','the star','the moon','the sun','judgement','the world']
                nomes.add(ingles[int(c['id'][1:])])
            elif c.get('naipe') in ('paus','copas','espadas','ouros') and c['id'].split('_')[-1].isdigit():
                i=int(c['id'].split('_')[-1]); ranks=['ace','two','three','four','five','six','seven','eight','nine','ten','page','knight','queen','king']
                if 1<=i<=14: nomes.add(ranks[i-1]+' of '+{'paus':'wands','copas':'cups','espadas':'swords','ouros':'pentacles'}[c['naipe']])
            if c.get("naipe") == "maiores":
                nomes.add(_sem_acento(re.sub(r"^(o|a|os|as) ", "", c["nome"].lower())))
            melhor = None
            for nm in nomes:
                if len(nm) < 3:
                    continue
                for m in re.finditer(r"(?:^|\n)[^\n]{0,12}" + re.escape(nm) + r"\b", plano):
                    melhor = m.start() if melhor is None else min(melhor, m.start())
            if melhor is not None:
                achados.append((melhor, c))
        achados.sort(key=lambda x: x[0])
        out = []
        for i, (ini, c) in enumerate(achados):
            fim = achados[i + 1][0] if i + 1 < len(achados) else len(texto)
            pedaco = texto[ini:fim].strip()
            primeira = pedaco.split("\n", 1)
            corpo = primeira[1].strip() if len(primeira) > 1 and len(primeira[0]) < 60 else pedaco
            if len(corpo) >= 8:
                out.append({"carta": c["id"], "nome": c["nome"], "texto": re.sub(r"[ \t]+", " ", corpo)[:SIGNIFICADO_MAX]})
        return out

    def regioes(self, nome, carta, perfil="doug"):
        self.abrir(nome)
        return {'regioes':[r for r in self._ler()['baralhos'].get(nome,{}).get('regioes',{}).get(carta,[]) if r.get('perfil','doug') == perfil]}

    def salvar_regioes(self, nome, carta, regioes, perfil):
        import math
        if carta not in {c['id'] for c in self.abrir(nome)['cartas']}:raise ValueError('Carta inválida')
        if not isinstance(regioes,list) or len(regioes)>100:raise ValueError('Máximo de 100 regiões')
        limpas=[]
        for r in regioes:
            x,y,w,h=(float(r[k]) for k in ('x','y','w','h'))
            if not all(math.isfinite(v) for v in (x,y,w,h)) or min(x,y)<0 or min(w,h)<=0 or x+w>1.000001 or y+h>1.000001:raise ValueError('Região fora da imagem')
            titulo=str(r.get('nome','')).strip()[:80]
            if not titulo:raise ValueError('Dê um nome à região')
            from .simbolos import associar
            identidade=str(r.get('identidade','')).strip()[:120]
            palavras=r.get('etiquetas',[])
            if not isinstance(palavras,list):raise ValueError('Etiquetas inválidas')
            limpas.append(dict(x=x,y=y,w=w,h=h,nome=titulo,identidade=identidade,descricao=str(r.get('descricao',''))[:1000],nota=str(r.get('nota',''))[:1000],fonte=str(r.get('fonte','pessoal'))[:150],tradicao=str(r.get('tradicao',''))[:120],etiquetas=list(dict.fromkeys(str(t).strip()[:80] for t in palavras if str(t).strip()))[:20],perfil=perfil,**associar(titulo,identidade)))
        with self.trava:
            d=self._ler(); por_carta=d['baralhos'].setdefault(nome,{}).setdefault('regioes',{}); por_carta[carta]=[r for r in por_carta.get(carta,[]) if r.get('perfil','doug') != perfil]+limpas; self._gravar(d)
        return {'ok':True,'regioes':limpas}

    def padrao(self, perfil, legado=''):
        if perfil=='visitante':return ''
        return self._ler().get('padroes_visuais',{}).get(perfil,legado if perfil=='doug' else '')

    def definir_padrao(self, perfil, nome):
        if perfil=='visitante':raise PermissionError('Visitante não grava.')
        if nome and (self.abrir(nome)['modelo'] not in ('tarot78','maiores22') or self.abrir(nome).get('classe') not in ('baralho','manual')):
            raise ValueError('Para a mesa clássica, escolha um baralho de tarô com equivalências de arcanos. Oráculos independentes não têm equivalência automática.')
        with self.trava:
            d=self._ler();d.setdefault('padroes_visuais',{})[perfil]=nome;self._gravar(d)
        return {'ok':True,'baralho':nome}

    def contexto_baralho(self, nome, perfil, tabela=None):
        if not nome:return {'nome':'','titulo':'Tarô padrão','cartas':{}}
        b=self.abrir(nome,tabela)
        if b.get('classe') not in ('baralho','manual'):return {'nome':'','titulo':'Tarô padrão','cartas':{}}
        regs=self._ler()['baralhos'].get(nome,{}).get('regioes',{})
        return {'nome':nome,'titulo':b['titulo'],'cartas':{c['id']:{'foto':c['foto'],'manual':c['significado'],'fonte_manual':c['fonte'],'regioes':[r for r in regs.get(c['id'],[]) if r.get('perfil','doug')==perfil]} for c in b['cartas']}}

    def consultar_oraculo(self,nome,perfil,ids):
        if not isinstance(ids,list) or not 1<=len(ids)<=30 or len(set(ids))!=len(ids):raise ValueError('Escolha de 1 a 30 cartas distintas')
        b=self.abrir(nome)
        ctx=self.contexto_baralho(nome,perfil)
        por_id={c['id']:c for c in b['cartas']}
        if any(cid not in por_id for cid in ids):raise ValueError('Carta não pertence ao baralho')
        return {'titulo':b['titulo'],'cartas':[{**por_id[cid],**ctx['cartas'][cid]} for cid in ids]}

    def pesquisar_simbolos(self, perfil, termo):
        from .simbolos import normal
        termo=normal(termo)[:120];out=[]
        if not termo:return {'resultados':[]}
        for nome,info in self._ler()['baralhos'].items():
            cartas={c['id']:c['nome'] for c in self._cartas_do(dict(info,modelo=info.get('modelo') or sugerir_modelo(0,nome)))}
            for cid,regs in info.get('regioes',{}).items():
                for r in regs:
                    if r.get('perfil','doug')!=perfil:continue
                    if termo in normal(' '.join(str(r.get(k,'')) for k in ('nome','identidade','descricao','nota','etiquetas','categoria','tradicao'))):
                        out.append({'baralho':nome,'titulo':info.get('titulo',nome),'carta':cid,'nome_carta':cartas.get(cid,cid),'regiao':r})
                        if len(out)>=250:return {'resultados':out,'limitado':True}
        return {'resultados':out}

    def editar_catalogo(self,nome,titulo=None,nomes=None,total=None,classe=None,manual_de=None):
        B.abrir(nome,{})
        with self.trava:
            d=self._ler(); info=d['baralhos'].setdefault(nome,{})
            if titulo is not None:
                titulo=str(titulo).strip()[:120]
                if not titulo: raise ValueError('Informe o nome do baralho')
                info['titulo']=titulo
            if total is not None:
                total=int(total)
                if not 1<=total<=200: raise ValueError('Quantidade deve estar entre 1 e 200')
                info['total']=total
                if info.get('modelo')=='livre': info['n_livre']=total
            if classe is not None:
                if classe not in ('baralho','manual','outros'): raise ValueError('Classificação inválida')
                if classe=='manual' and info.get('classe')!='manual':
                    arquivos=[a['arquivo'] for a in B.abrir(nome,{})['arquivos']]
                    info['manual_paginas']=list(dict.fromkeys(info.get('manual_paginas',[])+[a for a in arquivos if a not in info.get('arquivadas',[])]))
                info['classe']=classe
            if manual_de is not None: info['manual_de']=str(manual_de)[:120]
            if nomes is not None:
                if info.get('modelo')!='livre': raise ValueError('Use o modelo livre para nomes próprios')
                validos={c['id'] for c in self._cartas_do(info)}
                info.setdefault('nomes_livres',{}).update({k:str(v).strip()[:100] for k,v in nomes.items() if k in validos and str(v).strip()})
            self._gravar(d)
        return {'ok':True}

    def importar_legado(self,nome,tabela=None):
        # Somente ação expressa. Copia arquivos conhecidos, nunca modifica a origem.
        from pathlib import Path
        base=Path(B.PASTA).resolve(); origem=(base/nome).resolve()
        if not origem.is_relative_to(base) or not origem.is_dir() or origem==base: raise ValueError('Pasta legada não encontrada')
        destino=(Path(B.IMPORTADOS)/nome).resolve()
        if not destino.is_relative_to(Path(B.IMPORTADOS).resolve()) or destino==Path(B.IMPORTADOS).resolve(): raise ValueError('Nome inválido')
        if destino==origem: return {'ok':True,'copiados':0}
        n=0
        for f in origem.rglob('*'):
            if not f.is_file() or not f.resolve().is_relative_to(origem) or f.suffix.lower() not in B.EXT or not B._tipo_real(str(f)): continue
            out=destino/f.relative_to(origem)
            if not out.resolve().is_relative_to(destino): raise ValueError('Destino inválido')
            if not out.exists():
                out.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(f,out); n+=1
        with self.trava:
            d=self._ler();info=d['baralhos'].setdefault(nome,{})
            if not info.get('legado_migrado'):
                cs=info.setdefault('cartas',{})
                for arquivo,carta in (tabela or {}).items():
                    if arquivo not in info.get('arquivadas',[]) and arquivo not in info.get('manual_paginas',[]) and arquivo not in cs and not any(v.get('carta')==carta for v in cs.values()):
                        cs[arquivo]={'carta':carta}
                info['legado_migrado']=True
                self._gravar(d)
        return {'ok':True,'copiados':n}

    def separar(self,nome,origem,recortes,arquivar=True):
        from pathlib import Path
        pasta=Path(B.IMPORTADOS).resolve()/nome
        if not pasta.is_dir(): raise ValueError('Copie o baralho para o acervo interno antes de editar')
        B.caminho_imagem(nome,origem)
        if not isinstance(recortes,list) or not 1<=len(recortes)<=20: raise ValueError('Marque de 1 a 20 recortes')
        atual=self.abrir(nome)
        if origem in atual.get('manual_paginas',[]):raise ValueError('Mova a página para cartas antes de recortar')
        if origem in atual['arquivadas']:raise ValueError('Restaure a foto arquivada antes de recortar novamente')
        ids={c['id'] for c in atual['cartas']}; escolhidos=[r.get('carta') for r in recortes]
        if any(c and c not in ids for c in escolhidos) or len(set(c for c in escolhidos if c))!=len([c for c in escolhidos if c]): raise ValueError('Escolha cartas distintas do modelo')
        novos=[]
        try:
            for rec in recortes:
                x=B.importar(nome,origem,rec['base64']); novos.append((x['arquivo'],rec['carta']))
            with self.trava:
                d=self._ler(); info=d['baralhos'].setdefault(nome,{})
                info.setdefault('modelo',atual['modelo']); info.setdefault('n_livre',atual.get('n_livre'))
                cs=info.setdefault('cartas',{})
                for arq,carta in novos:
                    if carta:
                        for k,v in list(cs.items()):
                            if v.get('carta')==carta: del cs[k]
                    cs[arq]={'carta':carta}
                if arquivar:
                    info.setdefault('arquivadas',[]).append(origem); cs.pop(origem,None)
                if info.get('capa')==origem: info['capa']=novos[0][0]
                self._gravar(d)
        except Exception:
            for arq,_ in novos:
                try: (pasta/arq).unlink()
                except OSError: pass
            raise
        return {'ok':True,'novas':len(novos),'arquivos':[a for a,_ in novos]}

    def enviar_pdf_manual(self,nome,arquivo,b64):
        import tempfile
        if sys.platform=='emscripten': raise RuntimeError('PDF com OCR requer o aplicativo instalado; use texto do manual no navegador.')
        B.abrir(nome,{})
        raw=base64.b64decode(b64.split(',',1)[-1],validate=True)
        if not raw.startswith(b'%PDF-') or len(raw)>LIMITE_FOTO: raise ValueError('PDF inválido ou maior que 15 MB')
        import hashlib
        arq='manual_'+hashlib.sha256(raw).hexdigest()[:16]+'.pdf'
        cam=os.path.join(self._pasta_fotos(nome),arq)
        with open(cam,'wb') as f:f.write(raw)
        try:
            import pypdf
            doc=pypdf.PdfReader(cam)
            if len(doc.pages)>100: raise ValueError('Limite de 100 páginas por PDF')
            paginas=[p.extract_text() or '' for p in doc.pages]
        except ImportError:
            exe=shutil.which('pdftotext')
            if not exe: raise RuntimeError('Instale pypdf ou Poppler para ler PDFs')
            rr=subprocess.run([exe,'-f','1','-l','100','-layout',cam,'-'],capture_output=True,timeout=120,check=True)
            paginas=rr.stdout.decode('utf-8','replace').split('\f')
        if not any(p.strip() for p in paginas):
            exe=shutil.which('pdftoppm')
            if not exe or not os.path.isfile(TESSERACT): raise RuntimeError('PDF digitalizado: requer Poppler e Tesseract no computador')
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run([exe,'-f','1','-l','100','-scale-to','1800','-png',cam,os.path.join(tmp,'pg')],check=True,timeout=180,capture_output=True)
                paginas=[subprocess.run([TESSERACT,os.path.join(tmp,p),'stdout','-l',IDIOMAS_OCR],capture_output=True,check=True,timeout=TEMPO_OCR_S).stdout.decode('utf-8','replace') for p in sorted(os.listdir(tmp)) if p.endswith('.png')]
        texto='\n'.join(paginas)[:400000]
        return self.salvar_texto_manual(nome,arq,texto,'pdf')

    def salvar_texto_manual(self,nome,arquivo,texto,origem='texto'):
        B.abrir(nome,{})
        texto=str(texto or '').strip()[:400000]
        if not texto: raise ValueError('Nenhum texto reconhecido')
        with self.trava:
            d=self._ler();info=d['baralhos'].setdefault(nome,{})
            man=[m for m in info.get('manual',[]) if not(m.get('origem')==origem and m.get('arquivo')==arquivo)]
            man.append({'origem':origem,'arquivo':str(arquivo)[:160],'texto':texto});info['manual']=man;self._gravar(d)
        return {'ok':True,'texto':texto,'sugestoes':self.sugerir_significados(nome,texto)}

    def restaurar_foto(self,nome,arquivo):
        B.caminho_imagem(nome,arquivo)
        with self.trava:
            d=self._ler(); info=d['baralhos'].setdefault(nome,{})
            info['arquivadas']=[a for a in info.get('arquivadas',[]) if a!=arquivo]; self._gravar(d)
        return {'ok':True}
