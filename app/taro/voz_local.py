# -*- coding: utf-8 -*-
"""TARÔ · gerente da TRANSCRIÇÃO LOCAL (06/12/2026). Liga o processo voz_worker.py (Python do projeto, faster-whisper local) só quando alguém fala,
manda o áudio por arquivo temporário e apaga o arquivo logo depois. Sem internet e sem nuvem: se o PC não tiver o motor, o programa diz isso
em vez de usar um serviço de fora. O doug pode sempre digitar a frase no lugar de falar (mesmo interpretador)."""
import json
import sys
import os
import subprocess
import threading
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
WORKER = os.path.join(AQUI, "voz_worker.py")
PYTHON_PADRAO = r"C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\.venv\Scripts\python.exe"
EXT_OK = {"webm", "ogg", "wav", "mp3", "m4a", "mp4", "flac"}
MAX_BYTES = 6 * 1024 * 1024


class Transcritor:
    def __init__(self, pasta_tmp, python=None):
        self.pasta = pasta_tmp
        self.python = python or os.environ.get("TARO_PYTHON_VOZ") or (PYTHON_PADRAO if os.path.isfile(PYTHON_PADRAO) else sys.executable)
        self.proc = None
        self.trava = threading.Lock()
        self.modelo = "base"

    def disponivel(self):
        if getattr(sys,"frozen",False) and self.python==sys.executable:
            return False,"O motor de voz precisa de runtime separado (TARO_PYTHON_VOZ)."
        if not os.path.exists(self.python):
            return False, "O Python do projeto (com o motor de voz local) não foi encontrado neste computador."
        try:
            r = subprocess.run([self.python, "-I", "-c", "import faster_whisper"], capture_output=True, timeout=30)
        except Exception as e:
            return False, f"Não consegui verificar o motor de voz: {str(e)[:80]}"
        return (True, "") if r.returncode == 0 else (False, "O motor de voz local (faster-whisper) não está instalado neste Python.")

    def _ligar(self):
        if self.proc and self.proc.poll() is None:
            return
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.proc = subprocess.Popen([self.python, "-I", "-X", "utf8", WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     text=True, encoding="utf-8", bufsize=1, creationflags=flags)

    def transcrever(self, dados, ext, modelo=None):
        ext = (ext or "webm").lower().lstrip(".")
        if ext not in EXT_OK:
            raise ValueError("Formato de áudio não aceito.")
        if not isinstance(dados, (bytes, bytearray)) or not 200 < len(dados) <= MAX_BYTES:
            raise ValueError("Áudio vazio ou grande demais.")
        os.makedirs(self.pasta, exist_ok=True)
        arq = os.path.join(self.pasta, f"fala_{int(time.time() * 1000)}_{os.getpid()}.{ext}")
        with open(arq, "wb") as f:
            f.write(dados)
        try:
            with self.trava:
                for tentativa in range(2):
                    try:
                        self._ligar()
                        self.proc.stdin.write(json.dumps({"arq": arq, "modelo": modelo or self.modelo}) + "\n")
                        self.proc.stdin.flush()
                        linha = self.proc.stdout.readline()
                        if not linha:
                            raise OSError("o processo de voz fechou")
                        r = json.loads(linha)
                        if not r.get("ok"):
                            raise ValueError("Não consegui transcrever: " + str(r.get("erro", ""))[:120])
                        return r["texto"]
                    except (OSError, BrokenPipeError):
                        self.proc = None
                        if tentativa:
                            raise ValueError("O motor de voz local não respondeu.")
        finally:
            try:
                os.remove(arq)
            except OSError:
                pass

    def desligar(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.stdin.close()
                self.proc.terminate()
            except Exception:
                pass
        self.proc = None
