# -*- coding: utf-8 -*-
"""TARÔ · Playlist de fundo com corte e colagem simples de trechos (feedback do doug, 02/12/2026). Claude.

- As músicas ficam na pasta MUSICAS ao lado do programa (o doug põe os arquivos lá, ou envia pela tela).
- Um "trecho" é: arquivo + início + fim (segundos) + volume. A playlist é a sequência de trechos (colagem):
  toca um trecho, depois o próximo, e repete do começo se "repetir" estiver ligado.
- Nada é recortado no arquivo original: o corte é só onde começa e onde termina na hora de tocar."""
import base64
import json
import os
import re

EXT_AUDIO = {".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".wav": "audio/wav", ".m4a": "audio/mp4", ".webm": "audio/webm", ".flac": "audio/flac"}
LIMITE_ENVIO = 30 * 1024 * 1024
NOME_OK = re.compile(r"^[^<>:\"/\\|?*\x00-\x1f]{1,150}$")
TRECHOS_MAX = 200


def pasta_musicas(pasta_programa):
    p = os.path.join(pasta_programa, "MUSICAS")
    os.makedirs(p, exist_ok=True)
    return p


def listar(pasta_programa):
    p = pasta_musicas(pasta_programa)
    out = []
    for f in sorted(os.listdir(p), key=str.lower):
        ext = os.path.splitext(f)[1].lower()
        if ext in EXT_AUDIO and os.path.isfile(os.path.join(p, f)):
            out.append({"arquivo": f, "bytes": os.path.getsize(os.path.join(p, f))})
    return {"pasta": p, "musicas": out}


def caminho(pasta_programa, nome):
    if not NOME_OK.match(nome or "") or nome in (".", ".."):
        raise ValueError("nome de música inválido")
    p = os.path.realpath(pasta_musicas(pasta_programa))
    cam = os.path.realpath(os.path.join(p, nome))
    ext = os.path.splitext(cam)[1].lower()
    if not cam.startswith(p + os.sep) or not os.path.isfile(cam) or ext not in EXT_AUDIO:
        raise ValueError("música não encontrada")
    return cam, EXT_AUDIO[ext]


def enviar(pasta_programa, nome, b64):
    nome = os.path.basename(str(nome or ""))
    ext = os.path.splitext(nome)[1].lower()
    if ext not in EXT_AUDIO or not NOME_OK.match(nome):
        raise ValueError("Só arquivos de áudio: " + ", ".join(sorted(EXT_AUDIO)))
    if "," in (b64 or "")[:100]:
        b64 = b64.split(",", 1)[1]
    try:
        dados = base64.b64decode(b64 or "", validate=True)
    except Exception:
        raise ValueError("arquivo corrompido no envio")
    if not dados or len(dados) > LIMITE_ENVIO:
        raise ValueError("arquivo vazio ou maior que 30 MB")
    p = pasta_musicas(pasta_programa)
    cam = os.path.join(p, nome)
    base, n = os.path.splitext(nome)[0], 2
    while os.path.exists(cam):
        cam = os.path.join(p, f"{base} ({n}){ext}")
        n += 1
    with open(cam, "wb") as f:
        f.write(dados)
    return {"ok": True, "arquivo": os.path.basename(cam)}


def _arq_lista(pasta_dados):
    return os.path.join(pasta_dados, "playlist.json")


def ler_lista(pasta_dados):
    try:
        with open(_arq_lista(pasta_dados), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    return {"trechos": d.get("trechos", []), "repetir": d.get("repetir", True), "volume": d.get("volume", 0.5),
            "ligada": d.get("ligada", False)}


def salvar_lista(pasta_dados, pasta_programa, d):
    trechos = []
    nomes = {m["arquivo"] for m in listar(pasta_programa)["musicas"]}
    for t in (d.get("trechos") or [])[:TRECHOS_MAX]:
        arq = str(t.get("arquivo", ""))
        if arq not in nomes:
            continue
        ini = max(0.0, float(t.get("inicio") or 0))
        fim = t.get("fim")
        fim = None if fim in (None, "", 0) else max(ini + 0.5, float(fim))
        vol = min(1.0, max(0.0, float(t.get("volume", 1) if t.get("volume") is not None else 1)))
        trechos.append({"arquivo": arq, "inicio": round(ini, 2), "fim": None if fim is None else round(fim, 2), "volume": round(vol, 2),
                        "nome": str(t.get("nome") or "")[:60]})
    out = {"trechos": trechos, "repetir": bool(d.get("repetir", True)), "volume": min(1.0, max(0.0, float(d.get("volume", 0.5)))),
           "ligada": bool(d.get("ligada", False))}
    tmp = _arq_lista(pasta_dados) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _arq_lista(pasta_dados))
    return out
