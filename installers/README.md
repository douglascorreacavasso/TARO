# Empacotamento nativo — candidato experimental

Execute `python -m pip install pyinstaller Pillow -r app/requirements-opcionais.txt` e `python installers/build.py` no sistema alvo. No Windows, instale Inno Setup 6 antes de compilar; no macOS, use Xcode Command Line Tools com pkgbuild. O workflow `Instaladores experimentais e testes` gera artefatos por sistema. Não foi executado no GitHub nesta revisão.

O instalador incorpora Python e as dependências coletadas pelo PyInstaller. A voz (faster-whisper, pesos locais), OCR (Tesseract e idiomas), bibliotecas GEP externas e baralhos do proprietário não estão incorporados: este NÃO é o instalador definitivo autossuficiente solicitado. Windows ARM64 e Linux ARM64 exigem runners apropriados e testes específicos. Assinatura/notarização, licença dos recursos e validação em máquinas limpas são obrigatórias antes de publicar.

Linux: o arquivo gerado termina em `.sh`; executar `chmod +x arquivo.sh; ./arquivo.sh`. Desinstalar removendo `~/.local/share/TARO` (ou equivalente XDG), o link `~/.local/bin/taro` e o atalho `taro.desktop`. Não remova `~/.tarot` se quiser manter os dados. Windows e macOS: os dados também permanecem separados do executável.

Após aprovação, publicar instaladores nos Releases e preencher `app/web/release.json` com URLs reais, depois reconstruir `docs/`. Não publicar artefatos experimentais como release estável. O botão de download não interfere no uso web.
