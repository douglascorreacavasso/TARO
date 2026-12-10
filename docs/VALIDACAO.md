# Revisão incremental — 08/12/2026

## Confirmado por execução
- Servidor local portátil inicializado e API de início e cartas respondeu.
- Testes novos de API: PIN diferente por instância, 78 cartas, tiragem, histórico, grafo local, trava e retomada, 8 modalidades multissimbólicas, importação, conferência de faltantes, regiões, rejeição de região inválida e relações entre cartas.
- Teste HTTP por endereço de rede não loopback: acesso bloqueado sem PIN, PIN incorreto recusado, PIN correto abre sessão, API de PIN indisponível remotamente, cartas acessíveis, reinício invalida PIN e cookie antigos.
- Suítes históricas: aulas 13/13, editor 8/8, fala 18/18, manual e perguntas 10/10. Total 49/49 nas quatro suítes que terminaram. A suíte baralhos/exercícios excedeu o limite da execução; outras suítes não foram integralmente reexecutadas.
- Python compilado e JavaScript passou por `node --check`.

## Implementado mas não validado ponta a ponta
- Edição pública via Pyodide/IndexedDB, exportação de arquivos no browser, detecção de sistema e botão de download, rotação, temas, recortes e marcações interativas.
- Navegador Chromium recusou o acesso local com `ERR_BLOCKED_BY_ADMINISTRATOR`; por isso não houve capturas novas e não se certifica funcionamento móvel físico nem a persistência web. PIN testado em rede local simulada, não pela internet.

## Pendências importantes
- Empacotamento de instaladores nativos Windows/Linux/macOS, assinatura, recursos OCR e voz, iconografia original (não localizada no código ativo), teste físico Android/iOS e execução web real em Pages. A edição pública depende de CDN na primeira carga; não garante offline completo.
- Recorte atual retangular e manual; falta detector automático e homografia de quatro pontos. Temas atuais são fundos e cores, não motor atmosférico procedural avançado. O motor relacional inicial utiliza regras transparentes, não implementa todos os motores M01–M30. Aprendizado local é formato próprio e não GEP V1; a integração GEP original é preservada se a dependência estiver instalada.
- As proteções de perfil foram separadas por sessão no código, mas faltam auditoria completa de autorização, testes de regressão completos e revisão de concorrência com outros programas externos. O fallback protege o acesso LAN por PIN; não oferece HTTPS, não deve ser exposto publicamente.
- Contato e licença não informados pelo autor; screenshots são da versão original. Não publique os seis fundos sem confirmar autorização de uso.
- Não foi alterado o documento mestre nem o ASTRAL. Este pacote é uma revisão de código do TARÔ, não uma declaração de conclusão de toda a lista.
