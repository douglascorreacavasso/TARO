<!-- PLANO-MELHORIAS-2026-12-21 -->
# STATUS — TARÔ

**Status oficial:** ATIVO — revisão final antes de encerrar
**Atualizado em:** 21/12/2026 (plano de melhorias consolidado)

**Prioridade no plano:** Etapa 2 (vitória rápida)

## Checklist (lista fechada — sem feature nova no meio)

- [ ] Lista fechada só dos detalhes/bugs que quebram a experiência
- [ ] Teste mínimo de integridade do baralho (todas as cartas presentes, sem duplicata)
- [ ] Teste do fluxo de leitura/embaralhamento
- [ ] Inventário do que sumiu em versões anteriores
- [ ] Empacotar sem dependência fixa (`D:\TAROT`, travas de pasta) para rodar independente

## Por quê

Em app de consulta, carta faltando ou embaralhamento quebrado destrói confiança; evita descobrir de novo que sumiu coisa depois de achar que estava pronto.

<!-- EXECUCAO-2026-12-21 -->
## Execução 21/12/2026

- Auditado: o checklist já estava coberto pelo código. `teste_taro.py` tem t01 (78 cartas, sem duplicata), t03/t04 (sorteio justo e sem repetição), t07 (tiragem com semente), t12 (arquivo estragado usa cópia) e t21 (baralhos só leitura); a pasta `D:\TAROT` já sai por `TARO_BARALHOS_PASTA`. Nenhum código alterado.
- Varredura estática: 0 arquivos quebrados.

---
Plano mestre: `DOCUMENTA-O-BASE/PLANO-MELHORIAS-2026-12.md`
