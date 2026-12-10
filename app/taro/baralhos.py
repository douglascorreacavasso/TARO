# -*- coding: utf-8 -*-
"""TARÔ · Meus baralhos (tela 10 do desenho) e trava do baralho físico. Claude, 21/11/2026.

Baralhos: lê D:\\TAROT SÓ PARA LER (nada é movido, renomeado ou apagado). Um baralho por vez; cada arquivo é conferido pelos
primeiros bytes (só entra o que é imagem de verdade), as cópias iguais são apontadas pelo sha256, e a tabela imagem → carta é
feita pelo doug (o programa nunca adivinha pelo nome do arquivo). Imagem de terceiros fica marcada como uso pessoal e não vai
para a exportação.

Trava: o baralho físico é um só. Se duas janelas (ou o Tarô e o Laboratório 30) contarem "sem repor" ao mesmo tempo, as chances
ficam erradas. A trava é um arquivo pequeno com quem está usando e um sinal de vida; vale 10 minutos sem sinal."""
import datetime
import hashlib
import json
import os
import re
from collections import OrderedDict
from threading import RLock

_HASHES=OrderedDict()
_HASH_LOCK=RLock()
def _hash_imagem(cam):
    st=os.stat(cam); chave=(os.path.realpath(cam),st.st_size,st.st_mtime_ns,st.st_ctime_ns)
    with _HASH_LOCK:
        if chave in _HASHES:
            _HASHES.move_to_end(chave);return _HASHES[chave]
    h=hashlib.sha256()
    with open(cam,"rb") as fh:
        for bloco in iter(lambda:fh.read(1<<20),b""):h.update(bloco)
    sha=h.hexdigest()
    with _HASH_LOCK:
        _HASHES[chave]=sha
        while len(_HASHES)>8192:_HASHES.popitem(last=False)
    return sha

from . import cartas as C
from . import tipos_baralho as TB

PASTA = os.environ.get("TARO_BARALHOS_PASTA", r"D:\TAROT")
TRAVAS = os.environ.get("TARO_TRAVAS_PASTA", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "_TRAVAS")))
IMPORTADOS = None
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VALIDADE_TRAVA_S = 600


def _tipo_real(caminho):
    try:
        with open(caminho, "rb") as f:
            b = f.read(12)
    except OSError:
        return None
    if b[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "image/webp"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return None


def listar(interno=False):
    out = []; nomes = set(); raizes = [p for p in ((IMPORTADOS,) if interno else (IMPORTADOS, PASTA)) if p and os.path.isdir(p)]
    for raiz in raizes:
        for nome in sorted(os.listdir(raiz), key=str.lower):
            cam = os.path.join(raiz,nome)
            if nome not in nomes and os.path.isdir(cam) and not nome.lower().endswith('_files'):
                n = sum(1 for r, _, fs in os.walk(cam) for f in fs if os.path.splitext(f)[1].lower() in EXT)
                out.append({'nome':nome,'imagens':n,'tipo_sugerido':TB.tipo_sugerido(n)});nomes.add(nome)
    return {'pasta':PASTA,'existe':bool(raizes),'baralhos':out}


def _dentro(baralho):
    for raiz in (IMPORTADOS, PASTA):
        if not raiz: continue
        base=os.path.realpath(raiz);cam=os.path.realpath(os.path.join(base,baralho))
        if cam.startswith(base+os.sep) and os.path.isdir(cam):return cam
    raise ValueError('baralho não encontrado')


def importar(nome, arquivo, bruto):
    import base64, secrets
    if not IMPORTADOS:raise ValueError('Importação não configurada')
    if not isinstance(nome,str) or not re.fullmatch(r'[\w .-]{1,80}',nome) or nome in ('.','..') or nome.endswith('.') or nome.startswith('.') or nome.upper().split('.')[0] in ('CON','PRN','AUX','NUL','COM1','LPT1'):
        raise ValueError('Nome de baralho inválido')
    if os.path.isdir(os.path.join(PASTA,nome)) and not os.path.isdir(os.path.join(IMPORTADOS,nome)):raise ValueError("Importe o acervo legado para a biblioteca antes de editá-lo.")
    if not isinstance(bruto,str) or len(bruto)>16*1024*1024:raise ValueError('Imagem grande demais')
    try:data=base64.b64decode(bruto.split(',',1)[-1],validate=True)
    except Exception:raise ValueError('Imagem inválida')
    if not data:raise ValueError('Imagem vazia')
    if data[:8]==b'\x89PNG\r\n\x1a\n':ext='.png'
    elif data[:3]==b'\xff\xd8\xff':ext='.jpg'
    elif data[:4]==b'RIFF' and data[8:12]==b'WEBP':ext='.webp'
    else:raise ValueError('Use PNG, JPEG ou WebP')
    # Desktop: decode and verify; in the browser the canvas already decodes/reencodes.
    try:
        from PIL import Image
    except ImportError:
        Image=None
    if Image is not None:
        import io
        try:
            with Image.open(io.BytesIO(data)) as im:
                if im.width*im.height>30_000_000 or im.width<1 or im.height<1:raise ValueError('Imagem excede 30 megapixels')
                if {'PNG':'.png','JPEG':'.jpg','WEBP':'.webp'}.get(im.format)!=ext:raise ValueError('Formato incorreto')
                im.verify()
        except Exception as e:raise ValueError('Imagem inválida ou corrompida') from e
    elif ext=='.png' and (len(data)<45 or data[-12:]!=b'\x00\x00\x00\x00IEND\xaeB`\x82'):
        raise ValueError('PNG incompleto')
    elif ext=='.jpg' and (len(data)<16 or not data.endswith(b'\xff\xd9')):
        raise ValueError('JPEG incompleto')
    elif ext=='.webp' and (len(data)<20 or int.from_bytes(data[4:8],'little')+8!=len(data)):
        raise ValueError('WebP incompleto')
    raiz=os.path.realpath(IMPORTADOS);pasta=os.path.realpath(os.path.join(raiz,nome))
    if not pasta.startswith(raiz+os.sep):raise ValueError('Pasta inválida')
    os.makedirs(pasta,exist_ok=True)
    if len(os.listdir(pasta))>=300:raise ValueError('Limite de 300 imagens por baralho importado')
    nomearq=secrets.token_hex(8)+ext
    with open(os.path.join(pasta,nomearq),'xb') as f:f.write(data)
    return {'ok':True,'baralho':nome,'arquivo':nomearq}


def abrir(baralho, tabela):
    """lista as imagens de UM baralho, conferidas pelos primeiros bytes, com cópias e cartas que faltam."""
    raiz = _dentro(baralho)
    arquivos, ruins, por_sha = [], [], {}
    for r, _, fs in os.walk(raiz):
        for f in sorted(fs, key=str.lower):
            cam = os.path.join(r, f)
            rel = os.path.relpath(cam, raiz).replace("\\", "/")
            if os.path.splitext(f)[1].lower() not in EXT:
                continue
            tipo = _tipo_real(cam)
            if not tipo:
                ruins.append(rel)
                continue
            if not os.path.realpath(cam).startswith(os.path.realpath(raiz)+os.sep):
                ruins.append(rel);continue
            try: sha = _hash_imagem(cam)
            except OSError: ruins.append(rel);continue
            por_sha.setdefault(sha, []).append(rel)
            arquivos.append({"arquivo": rel, "tipo": tipo, "bytes": os.path.getsize(cam), "sha": sha[:16], "carta": tabela.get(rel, "")})
    copias = [v for v in por_sha.values() if len(v) > 1]
    ligadas = {a["carta"] for a in arquivos if a["carta"]}
    faltam = [c["id"] for c in C.CARTAS if c["id"] not in ligadas]
    return {"baralho": baralho, "arquivos": arquivos, "nao_imagem": ruins, "copias": copias, "faltam": faltam,
            "ligadas": len(ligadas), "uso": "pessoal (imagem de terceiros: não vai para a exportação)"}


def caminho_imagem(baralho, rel):
    raiz = _dentro(baralho)
    cam = os.path.realpath(os.path.join(raiz, rel))
    if not cam.startswith(os.path.realpath(raiz) + os.sep) or not os.path.isfile(cam):
        raise ValueError("imagem não encontrada")
    tipo = _tipo_real(cam)
    if not tipo:
        raise ValueError("não é imagem")
    return cam, tipo


def validar_ligacao(arquivo, carta):
    if carta and carta not in C.POR_ID:
        raise ValueError("carta desconhecida")
    if not re.match(r"^[^<>:\"|?*]{1,240}$", arquivo or "") or ".." in arquivo.split("/"):
        raise ValueError("arquivo inválido")


# ---------------------------------------------------------------- trava do baralho físico
def _arq_trava(nome="baralho_fisico"):
    return os.path.join(TRAVAS, re.sub(r"[^a-z0-9_]", "_", nome.lower()) + ".json")


def _vivo(pid):
    if not pid:
        return False
    if int(pid) == os.getpid(): return True
    try:
        import ctypes
        if os.name == "nt":
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
            if not h:
                return False
            codigo = ctypes.c_ulong()
            ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(codigo))
            ctypes.windll.kernel32.CloseHandle(h)
            return codigo.value == 259           # STILL_ACTIVE
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False


def ler_trava():
    try:
        with open(_arq_trava(), encoding="utf-8") as f:
            t = json.load(f)
    except Exception:
        return None
    idade = (datetime.datetime.now() - datetime.datetime.fromisoformat(t["sinal"])).total_seconds()
    if idade > VALIDADE_TRAVA_S or not _vivo(t.get("pid")):
        return None                               # trava velha ou de programa que já fechou: não vale
    return t


def pegar_trava(dono, forcar=False):
    """dono = {'programa','perfil','sessao'}. Devolve (ok, trava_atual)."""
    os.makedirs(TRAVAS, exist_ok=True)
    t = ler_trava()
    meu = t and t.get("sessao") == dono["sessao"]
    if t and not meu and not forcar:
        return False, t
    agora = datetime.datetime.now().isoformat(timespec="seconds")
    nova = {"programa": dono["programa"], "perfil": dono["perfil"], "sessao": dono["sessao"], "pid": os.getpid(),
            "desde": (t or {}).get("desde", agora) if meu else agora, "sinal": agora}
    tmp = _arq_trava() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(nova, f, ensure_ascii=False)
    os.replace(tmp, _arq_trava())
    return True, nova


def soltar_trava(sessao):
    t = ler_trava()
    if t and t.get("sessao") == sessao:
        try:
            os.remove(_arq_trava())
        except OSError:
            pass
        return True
    return False
