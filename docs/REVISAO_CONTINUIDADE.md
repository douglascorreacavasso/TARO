# Revisão de continuidade
Base: TARO_GITHUB_ACERVO_REVISAO.zip. Sem reimportação automática nem alteração do ZIP anterior.

- M01/M02: síntese inclui marcações explícitas, sem converter pulso experimental em voto factual. Não é motor semântico integral.
- M17/M24: aplicação de atmosfera de tema salvo, controles de partículas e ondas ligados ao canvas, limitação de FPS e suspensão de desenho com aba oculta; removido canvas de vento recriado a cada redesenho da mesa. Estrelas de cinco pontas no cabeçalho; brisa inicia após a abertura em paisagem. Validação visual pendente.
- M20: cache de hashes limitado a 8192 entradas, invalidado por metadados do arquivo; rejeita caminhos resolvidos fora do baralho.
- M25/M30/M33: backup de metadados da biblioteca e bloqueio de mutação em JSON inválido; impede recortar novamente foto arquivada sem restaurar. Não é backup global.
- M09/M31: atualiza cache de cartas quando muda o perfil; não representa auditoria integral de segurança.
- M34/M36: inicializador Windows com build local, atualização por versão, atalhos, WebView2; executável e instalação nativos não validados neste ambiente. GitHub Actions preparado. GEP oficial, reconhecimento de voz com modelos externos e Pyodide real continuam pendentes.

## Testes desta revisão
- teste_proxima_revisao.py: 4 grupos passaram (síntese, hash, recuperação, servidor).
- teste_geometria.js: 5 grupos, 1000 quadriláteros.
- teste_revisao_incremental.py, teste_evolucao.py (1136 intervalos), teste_oficina_motores.py, teste_r4.py, teste_pin_http.py, teste_dependencias_portatil.py (OCR real PT+EN): código de saída 0.
- Aulas 13/13, editor 8/8, fala 18/18, manual/perguntas 10/10, mesa portátil 8/8.
- teste_baralhos_exercicios.py: limite de 18 segundos, não aprovado nesta execução.
- teste_interface_emulada.py: Chromium bloqueou navegação com ERR_BLOCKED_BY_ADMINISTRATOR. Não testado visualmente em aparelho real, GitHub Pages, Windows/macOS/Linux instalados.
- Não implica conclusão integral dos 30 motores.
