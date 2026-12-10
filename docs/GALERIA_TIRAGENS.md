# Revisão: galeria principal de tiragens

A aba Tiragens abre o catálogo em largura integral. Selecionar um formato abre a prévia e duas ações: Tiragem automatizada (ainda requer confirmar o sorteio) e Jogar na mesa (sem sortear). O modo de mesa aceita também os formatos específicos e próprios, e os seus identificadores numéricos são preservados. Se já houver cartas, pede confirmação para reorganizá-las sem apagar nenhuma. O modo de voz não foi alterado nesta revisão.

## Validação
- 79 formatos (78 existentes sem carta do dia e 1 personalizado de teste): persistidos sem sorteio.
- 36/36 modelos adicionais: sorteio e metadados.
- 8/8 testes portáteis de mesa e pergunta.
- Sintaxe JS: verificada.
- Teste de interface dedicado: incluído; Chromium bloqueou a navegação com ERR_BLOCKED_BY_ADMINISTRATOR, portanto não houve validação visual completa.
- Não foi realizada validação de microfone ou compilação Windows nesta revisão.
