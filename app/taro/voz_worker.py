# -*- coding: utf-8 -*-
"""TARÔ · processo de TRANSCRIÇÃO LOCAL da fala (06/12/2026). Claude (infraestrutura; transcrição é ferramenta, não é aprendizado do Nerael).
Roda com o Python do projeto (o que tem o faster-whisper já baixado no PC; nada vai para a internet: local_files_only).
Protocolo: lê uma linha JSON por pedido em stdin {"arq": caminho, "modelo": "base"|"medium"} e responde uma linha JSON em stdout {"ok": true, "texto": "..."}
ou {"ok": false, "erro": "..."}. Sai sozinho depois de 120 s sem pedido, para devolver a memória. O texto de apoio (initial_prompt) lista nomes de cartas
para a transcrição acertar «ás de copas» em vez de «as de copas»."""
import json
import os
import sys
import threading
import time

APOIO = ("Cartas de tarô: ás de paus, dois de copas, três de espadas, quatro de ouros, valete de paus, cavaleiro de copas, rainha de espadas, rei de ouros, "
         "o louco, o mago, a sacerdotisa, a imperatriz, o imperador, o hierofante, os enamorados, o carro, a força, o eremita, a roda da fortuna, a justiça, o enforcado, a morte, "
         "a temperança, o diabo, a torre, a estrela, a lua, o sol, o julgamento, o mundo. Invertida. Desfazer. Limpar. Calcular.")
_modelos = {}
_ultimo = [time.time()]


def _vigia():
    while True:
        time.sleep(5)
        if time.time() - _ultimo[0] > 120:
            os._exit(0)


def _modelo(nome):
    if nome not in _modelos:
        from faster_whisper import WhisperModel
        local = os.environ.get('TARO_MODELO_VOZ_'+nome.upper())
        if local and not os.path.isdir(local): raise ValueError('Pasta do modelo não encontrada')
        _modelos[nome] = WhisperModel(local or nome, device="cpu", compute_type="int8", local_files_only=True)
    return _modelos[nome]


def main():
    threading.Thread(target=_vigia, daemon=True).start()
    for linha in sys.stdin:
        _ultimo[0] = time.time()
        try:
            d = json.loads(linha)
            m = _modelo(d.get("modelo") if d.get("modelo") in ("base", "medium") else "base")
            segs, _ = m.transcribe(d["arq"], language="pt", vad_filter=True, beam_size=1, initial_prompt=APOIO)
            texto = " ".join(x.text.strip() for x in segs).strip()
            resp = {"ok": True, "texto": texto}
        except Exception as e:                                   # o pedido falha, o processo continua
            resp = {"ok": False, "erro": str(e)[:200]}
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()
        _ultimo[0] = time.time()


if __name__ == "__main__":
    main()
