# TARÔ · Treino de Leitura — programa V1 (projeto 11)

*Escrito por Claude em 20/11/2026. Segue o desenho V2 da pasta de cima (`..\TELAS_V2\NAVEGACAO.md`), a seção "11 – Tarot" da
LISTA DESENVOLVER DOMINGO 9.00 – DESENVOLVIMENTO e o texto do doug em `..\DESENHO.md`. Onde a lista e o pedido do coordenador
diferiam, valeu a lista do doug.*

## Por que está aqui e não numa pasta nova
A pasta `11 - Tarot` já existia, com o desenho do doug, as 15 telas e o material de base. Criar uma pasta 35 duplicaria o projeto.
O programa ficou em `11 - Tarot\PROGRAMA_V1`, como o ASTRAL (`28 - ASTRAL\PROGRAMA_V1`).

## Como abrir
- `TARO.bat`: abre a janela própria do Windows (base comum `_NUCLEO_ROBOS`, pywebview). 100% offline.
- Para testes: `python main.py --sem-janela` (só o servidor, em http://127.0.0.1:47874/).
- Testes automáticos: `..\..\_NUCLEO_ROBOS\.venv\Scripts\python.exe testes\teste_taro.py` (rodam numa pasta temporária no E: e apagam tudo no fim).

## As duas metades (como no desenho)
1. **Mesa livre** (fora do medidor): o baralho físico do doug. Digita a carta com sugestão (`10 co`, `18`, `rainha es`), Enter põe na mesa,
   Tab marca invertida. Arrasta, gira 90° ou na diagonal, inverte, muda o tamanho, marca o pulso (claro C, escuro E, vermelho V com
   intensidade 1 a 5, dourado D em teste; pulsos novos em Config.), anota, desfaz. Mostra a ordem tirada e as chances do baralho sem repor
   (conta hipergeométrica; "Embaralhei de novo" zera). Guarda no diário ou **sela** com SIM/NÃO e data: a Agenda pergunta no dia
   "caiu / não caiu / ainda não sei" e o resultado entra na série "perguntas da vida".
2. **Treino medido**: o programa sorteia e **tranca** todos os alvos antes do play (impressão sha256 visível antes do palpite).
   Contrato travado: tipo (sim/não, naipe, arcano maior, carta exata), tamanho, alvos equilibrados, acaso, versões, cansaço declarado
   antes e hipótese. Cronômetro play/pausa pelo relógio interno do navegador, pausa sozinha após 4 min parado. O palpite é selado com
   confiança 1 a 5 e nota; só então o alvo abre e a tela confere a impressão (prova de que o alvo não mudou). Revisão depois da
   resposta fica marcada e fora da conta. Parar antes = bloco **incompleto**. Fim do bloco: placar, faixa de 95% do acaso,
   chance de acertar só chutando, curva do tempo e cansaço do fim. Sessão interrompida aparece no Início para retomar.
   **Dado**: o mesmo motor, número 1 a 6 trancado "debaixo do copo", acaso 1 em 6 (não é loteria).

## Outras telas
- **Início**: "Quem vai à mesa?" (Doug, outra pessoa só com apelido, Visitante que não grava), leituras para conferir hoje, sessão
  interrompida, a semana contra o acaso e o céu do dia vindo do ASTRAL.
- **Agenda**: leituras seladas para conferir e calendário do mês (blocos, minutos, cansado, interrompido).
- **Precisão**: uma série por tipo, nunca somadas; gráfico acumulado com linha do acaso e faixa de 95%; menos de 30 tentativas = "cedo".
- **Cartas**: as 78, sentido em pé e invertido (texto próprio a partir de Waite 1911, domínio público), correspondência Golden Dawn,
  código `tarot:<id>` e "Meu sentido" (em pé e invertida).
- **Tiragens** (pedido do coordenador): sorteio do programa — 1 carta, 3 cartas, Cruz Celta, Sim/Não (3 cartas, maioria), carta do dia
  (uma por dia e por perfil). Semente gravada: a mesma semente repete as mesmas cartas. Histórico. **Retorno** "fez sentido / em parte /
  não" frase por frase, com uma **carta de controle** misturada e revelada depois (como o ASTRAL). Exporta texto, WhatsApp, JSON e
  imagem (SVG feito no servidor e PNG feito na janela).
- **ASTRAL**: com a data (e a hora, se houver) mostra o arcano maior do signo do Sol e o menor do decanato. Usa, só para ler, o motor de
  efemérides e a tabela Golden Dawn do ASTRAL (`28 - ASTRAL\PROGRAMA_V1\astral`); sem o ASTRAL, usa conta própria do Sol (o teste
  confere que as duas batem em 0,03°).
- **Config.**: pulsos (criar novo), perfis e o estado dos dois grafos.
- **Instrução (F1)**: explicação de cada tela e glossário.

## Aprendizado em grafo (contrato GEP V1, biblioteca `gep.py` da FORJA)
- `E:\NERAEL_GEP\tarot.gep.sqlite` (ids `tarot:…`): 78 cartas, naipes, signos, sentidos, pulsos, tiragens e posições, regras (estrutura,
  origem `claude_infraestrutura`). Cada tiragem é um episódio (`uso_programa`); cada resposta do retorno e cada conferência da mesa selada
  vira feedback (`douglas_feedback`) que reforça ou enfraquece as ligações carta–sentido–posição–assunto–pulso.
- `E:\NERAEL_GEP\motor_treino.gep.sqlite`: o motor de treino comum (11, 12 e 30). Cada tentativa é um episódio com tipo, palpite,
  cartas, pulsos, cansaço, horário e confiança. **O peso muda só pela diferença ao acaso**: nota = 0,5 + (acerto − acaso)/2.
- O programa nunca escreve no cérebro do Nerael (`.ngb`). Sem modelo de IA: só sorteio, contas e grafo.

## Desenho das cartas
Desenho próprio em SVG (formas simples, paleta suave). Nenhuma imagem de baralho com direitos. Se o doug quiser, o Rider-Waite-Smith
de 1909 (domínio público) pode entrar depois como opção.

## O que ainda falta (do desenho V2)
- **Baralhos** (tela 10): ler `D:\TAROT` só para ler e ligar imagem → carta conferida pelo doug.
- Sentidos por **área** (amor, trabalho, dinheiro, bem-estar, espiritual): hoje há o geral, o invertido e o sim/não.
- Acervo de 31 tiragens com editor de posições e o acervo de 1.264 perguntas (hoje: 5 tiragens fixas).
- Senha para perfil de terceiro, "apagar com motivo", trava de um baralho por sessão entre programas, energia que cai após 30 dias.
- Correção estatística por recortes (Benjamini–Hochberg) e o teste semanal de honestidade automático (o teste de 10.000 chutes já roda
  nos testes automáticos).

## Arquivos
`main.py` (janela e rotas) · `taro\cartas.py` (78 cartas) · `taro\desenho.py` (SVG) · `taro\motor.py` (tiragens, retorno, exportação,
perfis) · `taro\treino.py` e `taro\treino_api.py` (treino, dado, mesa, agenda, precisão) · `taro\astral_ponte.py` · `taro\gep_taro.py` ·
`web\` (interface) · `testes\teste_taro.py` · dados em `DADOS\`, arquivos exportados em `SAIDA\`.
