# Correções da Mesa e do celular — 10/12/2026
Base: TARO.rar enviado pelo usuário. Mantidos fontes, instaladores, documentação, recursos e arquivos da versão web. O executável Windows anterior e os arquivos intermediários de compilação foram excluídos por conter código antigo; INICIAR.bat compila/atualiza o executável no Windows. Não substitua a pasta de dados do usuário.

- Mais: segunda faixa de 11 botões circulares independente da fita; desktop e paisagem à esquerda, retrato acima da faixa inferior. Menu antigo oculto.
- PIN: redirecionamento para /?modo=celular, marca de sessão vinculada no HTML servido a clientes remotos autenticados. API continua no PC. A edição pública mantém adaptador independente. Não exige paisagem. A página permite rolagem e zoom do navegador; gestos em cartas mantêm arrasto.
- Mesa: claro força sim/positivo; escuro força não/negativo e usa sentidos invertidos, sem girar a carta. Pulso explícito tem prioridade em caso de divergência com a orientação física. Vermelho mantém intensidade sem voto fixo; lateral sem claro/escuro dá talvez. Dourado permanece em teste. Sem pulso, aplica-se a regra tradicional da carta, considerando a posição. Empate dá talvez. Uma única carta já decide se tem voto definido. Não modifica sorteios automáticos históricos.
- Arcanos maiores: abrangência geral de todos os aspectos da pergunta, inclusive áreas e panorama; menores: especificidades. Não constitui diagnóstico médico nem previsão factual.
- Etiquetas livres com botão Adicionar, descrição da tiragem até 500 caracteres, significado pessoal reutilizável por perfil e orientação interpretativa, persistido via API; notas e marcas visuais preservadas. Brilho renomeado para efeito visual, sem semântica de pulso.
- Atualizadas instruções e aulas, regenerado motor Python web e manifesto de cache.

## Validação executada
- 2.184 combinações de 78 cartas × 7 ângulos × 2 posições × 2 pulsos.
- Teste HTTP real de PIN, modo móvel vinculado, gravação de etiqueta, descrição e sentido pessoal no PC; Roda da Fortuna com pulso escuro = NÃO.
- Teste PIN existente: autenticação, bloqueio, sessão e invalidação após reinício.
- 13/13 aulas; 8/8 regressão de pergunta/mesa; testes evolução e orientação (3 casos); sintaxe Python e JS.
- Limites: Chromium iniciou mas bloqueou navegação por política administrativa, inclusive o teste com transporte emulado (ERR_BLOCKED_BY_ADMINISTRATOR). Não foram homologados cliques, dimensões visuais, gestos, dispositivos físicos ou instalador Windows; teste de UI foi incluído para execução em ambiente autorizado. Não há EXE Windows novo neste ZIP. O motor web foi reempacotado, não executado em Pyodide nesta sessão.
