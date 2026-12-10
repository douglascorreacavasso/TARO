# -*- coding: utf-8 -*-
"""TARÔ · teste de PONTA A PONTA da fala (06/12/2026): o Windows fala frases (vozes pt-BR do próprio sistema, sem internet), o áudio vai para o motor
LOCAL (faster-whisper em subprocesso) e o interpretador marca as cartas. Mede quantas frases acertaram. Não é parte da bateria rápida (demora).
Uso: python testes\\teste_voz_real.py [--modelo base|medium]"""
import json
import os
import subprocess
import sys
import tempfile
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
sys.path.insert(0, PROG)
from taro import fala as F, voz_local as VL  # noqa: E402

FRASES = [
    ('a torre', ['m16']), ('três de espadas', ['espadas_03']), ('o sol invertido', ['m19']), ('ás de copas', ['copas_01']), ('rei de ouros', ['ouros_14']),
    ('a lua, o mago e a estrela', ['m18', 'm01', 'm17']), ('dez de paus e rainha de espadas', ['paus_10', 'espadas_13']), ('o enforcado, a morte e a temperança', ['m12', 'm13', 'm14']),
    ('valete de copas, cavaleiro de ouros', ['copas_11', 'ouros_12']), ('a roda da fortuna e o mundo', ['m10', 'm21']), ('sete de ouros', ['ouros_07']),
    ('o louco, a sacerdotisa, a imperatriz', ['m00', 'm02', 'm03']), ('oito de espadas e o diabo', ['espadas_08', 'm15']), ('dois de copas, cinco de paus, nove de ouros', ['copas_02', 'paus_05', 'ouros_09']),
]
VOZES = ['Microsoft Maria Desktop', 'Microsoft Daniel']


def sintetizar(texto, voz, saida):
    ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SelectVoice('%s'); $s.Rate = 0; "
          "$s.SetOutputToWaveFile('%s'); $s.Speak('%s'); $s.Dispose()") % (voz, saida.replace("'", "''"), texto.replace("'", "''"))
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, capture_output=True, timeout=60)


def main():
    modelo = 'medium' if '--modelo' in sys.argv and sys.argv[sys.argv.index('--modelo') + 1] == 'medium' else 'base'
    tmp = tempfile.mkdtemp(prefix='voz_real_', dir=os.path.join(AQUI, '_tmp')) if os.path.isdir(os.path.join(AQUI, '_tmp')) else tempfile.mkdtemp(prefix='voz_real_')
    t = VL.Transcritor(os.path.join(tmp, 'w'))
    ok, motivo = t.disponivel()
    if not ok:
        print('Motor de voz indisponível:', motivo)
        return 2
    certas = total = 0
    linhas = []
    for voz in VOZES:
        for frase, esperado in FRASES:
            arq = os.path.join(tmp, f'f{total}.wav')
            try:
                sintetizar(frase, voz, arq)
            except Exception as e:
                print('Sem a voz', voz, str(e)[:80])
                break
            ini = time.time()
            texto = t.transcrever(open(arq, 'rb').read(), 'wav', modelo)
            r = F.interpretar(texto)
            ids = [i['id'] for i in r['itens'] if i['tipo'] == 'carta']
            total += 1
            acertou = ids == esperado
            certas += acertou
            linhas.append({'voz': voz, 'dito': frase, 'ouvido': texto, 'cartas': ids, 'esperado': esperado, 'acertou': acertou, 'segundos': round(time.time() - ini, 2)})
            print(('OK  ' if acertou else 'ERRO'), voz[10:], '|', frase, '->', texto, '->', ids)
    t.desligar()
    print(f'\n{certas} de {total} frases acertaram (modelo {modelo}).')
    with open(os.path.join(AQUI, f'voz_real_{modelo}.json'), 'w', encoding='utf-8') as f:
        json.dump({'modelo': modelo, 'certas': certas, 'total': total, 'linhas': linhas}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
