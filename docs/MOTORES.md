# Cobertura dos 30 motores — rodada 3

A classificação é por código inspecionado e testes executados, não certificação de release. A interface em navegador real e os aparelhos físicos continuam não validados. A oficina avançada usa editor JSON e prévias; não equivale a um editor gráfico completo.

| ID | Responsabilidade | Cobertura e lacuna |
|---|---|---|
| M01 | Interpretação relacional | Regras ponderadas e pares explicáveis; ampliar regras por escola e avaliação qualitativa. |
| M02 | Contexto | Assunto selecionado, área, orientação e posição; classificação automática de perguntas ainda limitada. |
| M03 | Combinações | Composição de pares e centralidade; falta conhecimento de relações de ordem superior. |
| M04 | Tiragens | Editor original, snapshot e oficina geométrica com ligações; oficina ainda não conectada à mesa principal. |
| M05 | Zener | Modalidades anteriores e oito multissimbólicas testadas por API; validação visual pendente. |
| M06 | Estatística | Binomial, Wilson, Holm exploratório, tempo e cansaço; não certifica protocolo experimental completo. |
| M07 | Engenharia reversa | Fotos, recortes, OCR e modelos; reconhecimento automático da identidade da carta falta. |
| M08 | Escolas | Waite, Marselha, Thoth; demais sistemas sem equivalência automática comprovada. |
| M09 | Aprendizado | Grafo local e integração original preservada; falta GEP oficial e revisão de isolamento completo de perfis legados. |
| M10 | Leitura visual | Regiões anotadas; falta reconhecimento visual semântico automático. |
| M11 | Histórico | Comparação e snapshots de tiragem; falta congelamento integral dos significados históricos antigos. |
| M12 | Baralho autoral | Oficina com cartas próprias e sorteio independente; falta integração à mesa tradicional. |
| M13 | Professor | Leitner anterior e ranking de recomendações; falta plano de aula adaptativo integral. |
| M14 | Sincronização | Sessão remota LAN e importação/exportação voluntária de objetos com conflito; falta sincronização bidirecional geral e entre redes. |
| M15 | Diagnóstico | JSON inválidos, dependências e disponibilidade; falta reparação assistida abrangente. |
| M16 | Atmosfera | Controles de vento, ondas, névoa, intensidade; visual não validado. |
| M17 | Temas | Seis fundos, combinações e oficina versionada; aplicação de todos os parâmetros da oficina ainda falta. |
| M18 | Recorte | Detector de contornos em fundo uniforme e correção manual; sobreposição complexa não resolvida. |
| M19 | Geometria | Homografia, interpolação e rejeição de quadriláteros inválidos testadas. |
| M20 | Integridade | Faltantes, cópias, associações inexistentes; índice incremental de hashes ainda falta. |
| M21 | Segmentação | Regiões retangulares manuais; falta segmentação semântica e polígonos livres. |
| M22 | Correspondência visual | Comparação de nomes normalizados das regiões; falta correspondência automática por imagem. |
| M23 | Composição | SVG autoral simples, cor, símbolo e texto; falta editor completo por camadas. |
| M24 | Desempenho | Níveis de qualidade e adaptação por hardware; falta benchmark em celulares reais. |
| M25 | Histórico de edição | Undo/redo mesa e revisões de oficina; falta cobertura universal. |
| M26 | Importação | Base64, limite, validação Pillow desktop e verificações estruturais sem Pillow; falta validação de todas as mídias e testes web. |
| M27 | Astral | Correspondências tradicionais e fallback solar; integração completa ao ASTRAL atualizado não validada. |
| M28 | Exportação | Texto, WhatsApp, JSON, SVG e objetos da oficina; falta validação real de downloads web e relatório avançado. |
| M29 | Regiões e grafo | Episódios de regiões no grafo e busca; falta aprendizagem por feedback por região com GEP oficial. |
| M30 | Migração | Schema 1 nos objetos, revisões, rejeição de schema incompatível e backups de JSON; falta migrador de todas as versões legadas. |

## Seis responsabilidades adicionais (M31–M36 propostas, não seis motores pesados)
- M31 segurança, identidade, permissões e isolamento: parcialmente existente; auditoria integral pendente.
- M32 proveniência, licenças, autoria e rastreabilidade: fontes em regiões e significados; inventário completo pendente.
- M33 integridade, recuperação e cópias de segurança: backups e revisões parciais; restauração global pendente.
- M34 capacidade do ambiente, dependências e distribuição: diagnóstico implementado, instaladores definitivos e runtimes externos pendentes.
- M35 acessibilidade e interação adaptativa: rotação e níveis de desempenho existentes; testes físicos pendentes.
- M36 validação, observabilidade e regressão: testes automatizados e logs; certificação dos três modos pendente.

## Dependências
O projeto original possui módulos comuns externos ausentes no RAR. O fallback portátil é funcional e não imita o banco GEP original. Use TARO_NUCLEO_DIR e TARO_GEP_DIR para integrar os módulos oficiais. Não instale módulos de origem desconhecida com nomes semelhantes. TARO_PYTHON_VOZ e TARO_MODELO_VOZ_BASE/MEDIUM apontam para o runtime e os modelos locais. O arquivo requirements-voz.txt declara a dependência opcional; não baixa pesos. OCR foi executado com Tesseract instalado, português e inglês. A versão browser ainda não possui OCR equivalente sem o computador. requirements-opcionais.txt inclui Pillow, qrcode e python-docx. O manual HTML é a alternativa multiplataforma; a antiga suíte DOCX continua dependente do manual legado ausente. O pacote de instaladores ainda é experimental.

## Testes
Logs em `testes/` nesta pasta. Arquivos `.status`: 0 aprovado, 1 falha, 2 indisponível, 124 limite de execução. A versão portátil da regressão da mesa tem fixture sintética e respeita o protocolo de revisão atual; o teste original permanece intacto. Não confundir as suítes bloqueadas por dependências com aprovação. O código foi alterado depois de parte dos logs, portanto os logs representam execuções específicas, não uma certificação final. Não houve validação no Android, iOS, Pages ou instalação limpa Windows/Linux/macOS.
