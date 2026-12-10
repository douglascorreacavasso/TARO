# Revisão do leitor e distribuição
- Leitor em tela inteira, zoom 100–600%, rolagem, navegação e escolha explícita da capa. A lista original permanece aberta, com seleção e ordem visual preservadas.
- Ordem persistente, rejeição de listas incompletas, duplicadas ou inválidas.
- SVG, PNG, ICO e ícones PWA renderizados a partir da mesma arte; WM_SETICON e atalhos com ICO versionado. Build Windows e instalador ainda não executados neste ambiente.
- Orientação móvel por Screen Orientation API, eventos de orientação e fallback manual; download opcional com plataforma e arquitetura detectadas quando expostas; sem fingir que releases inexistentes estão disponíveis.
- Motor web e manifesto reconstruídos. Cache de assets isolado por escopo; metadados de release consultados online.

## Testes nesta rodada
Passaram: teste_leitor_manual.py, teste_manual_separado.py, teste_tour_portatil.py, teste_geometria.js (1.000 quadriláteros), teste_catalogo_expandido.py (36 modelos), teste_distribuicao_revisao.py, teste_pin_http.py, teste_aulas.py (13), teste_editor_tiragens.py (8), teste_atelie_simbolico.py, teste_orientacao.js (simulação). Chromium bloqueado com ERR_BLOCKED_BY_ADMINISTRATOR. Não houve teste de aparelho físico, publicação GitHub, compilação de instaladores ou inspeção real da barra do Windows. Relatórios de 10 milhões de verificações determinísticas da rodada anterior mantidos como históricos, não reexecutados nesta rodada.
