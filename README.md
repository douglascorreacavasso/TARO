# TARÔ — Bancada de leitura simbólica e treinamento

**Desenvolvido por Douglas Corrêa Cavasso.**

O projeto oferece mesa livre, tiragens, biblioteca, manual de baralhos, treino, aulas, dados estatísticos e aprendizado local. A finalidade é estudo e reflexão, não previsão cientificamente comprovada.

## Três modos distintos

1. **Web público:** hospede a raiz do repositório no GitHub Pages (Settings → Pages → Deploy from a branch → `/ (root)`). A interface roda diretamente no navegador; o motor Python é carregado via Pyodide e o armazenamento do usuário usa IndexedDB. A primeira carga precisa da internet para obter o runtime. Essa integração web está implementada em código, mas não foi validada em navegador neste ambiente. Não utilize dados importantes sem testar persistência e exportação.
2. **Computador:** execute `python main.py` dentro de `app/` (Python 3.10+; recomenda-se 3.12). Na raiz, Windows: `INICIAR.bat`; Linux/macOS: `./iniciar.sh`. Quando o núcleo comum original está disponível, ele continua sendo utilizado. Sem ele, o núcleo portátil e o grafo local permitem executar o motor. Dados existentes em `app/DADOS` são mantidos se essa pasta existir; caso contrário, `~/.tarot/DADOS`. `TARO_HOME` permite escolher a raiz.
3. **Particular via celular:** no PC, `python main.py --celular` ou `INICIAR_CELULAR.bat`. Abra o painel Celular no computador. Use link, PIN e QR (instale opcionalmente `qrcode`). A cada nova execução portátil, o PIN muda e os cookies anteriores perdem validade. Somente em rede privada confiável: HTTP local não cifra dados. Não exponha a porta na internet; conexão entre redes diferentes depende de infraestrutura segura adicional.

## Instalação e dependências

O núcleo portátil não exige bibliotecas externas para iniciar e consultar cartas. Para QR Code e exportação DOCX opcional, `python -m pip install -r requirements-opcionais.txt`. OCR precisa de Tesseract (variável `TARO_TESSERACT`) e idiomas; voz local exige recursos externos do projeto original. Esses componentes não vieram completos no RAR. O [instalador único Windows x64](Instalar_Windows.exe) está na raiz, candidato de empacotamento 2.0.1, com Python incorporado. A edição web continua acessível no index e oferece o mesmo EXE no botão Baixar programa. [CI Windows aprovada](https://github.com/douglascorreacavasso/TARO/actions/runs/49486817151): instalação, atualização entre duas versões de empacotamento, reparo, resposta HTTP e HTML do executável instalado, desinstalação, preservação de fixture e sincronização do bundle web. Requer WebView2 Runtime para janela; voz, OCR e acervo proprietário opcionais não incorporados. Sem assinatura digital, GUI e celular físicos, rollback e migração real de versões anteriores não homologados.

## Como usar

- No celular, abertura em retrato ou paisagem sem bloqueio. O PIN abre a interface vinculada ao PC; a edição pública permanece local ao navegador.
- Mesa: arraste, digite cartas, marque pulsos, inverta, anote e leia a síntese. O motor relacional acrescenta padrões entre pares.
- Biblioteca: Importar / recortar cartas. Informe nome, selecione fotos ou marque vários retângulos, confirme o modelo e associe fotos. Confira faltantes e duplicatas. Na ficha de uma carta com foto, marque regiões, nome, interpretação e fonte.
- Treino: modalidades antigas preservadas; novas séries Zener multissimbólicas de seis categorias, símbolo+cor e composição de seis. Sorteio independente nas novas séries, sem reposição de um palpite selado.
- Temas: original e seis alternativas baseadas nas referências do usuário. O mecanismo atual aplica fundos/cores; não é ainda um editor procedural completo.
- Aulas e manual: F1 / Instrução, passo a passo e manual HTML.

## Capturas originais do projeto

As imagens abaixo foram extraídas da documentação anterior do arquivo TAROT, não são capturas da revisão atual. A execução de navegador nesta sessão foi bloqueada pela política do ambiente. Revise a privacidade e os direitos das imagens antes de publicação.

![Abertura original](docs/prints-originais/01_abertura_cartas_voando.jpg)
![Mesa original](docs/prints-originais/03_mesa_livre.jpg)
![Treino Zener original](docs/prints-originais/11_treino_zener.jpg)
![Dado original](docs/prints-originais/13_dado_3d_seis_lados.jpg)

## Engenharia

`app/` contém código ativo revisado; `app/web/` é a interface única compartilhada por desktop e navegador; `index.html` na raiz abre a versão pública. Para reconstruí-la, execute `python construir_web.py` dentro de `app`. Consulte `docs/VALIDACAO.md` para limites e resultados. Este pacote não contém backups, dados pessoais ou acervo privado do RAR. Mantenha seu arquivo original e integre o código ativo com backup. Não substitua nem apague `DADOS/`, pastas de mídia, núcleo comum ou arquivos de grafo existentes.

### Orientação no celular

O funcionamento aprovado continua aceitando retrato e paisagem. Quando for desejável exigir a tela horizontal, abra a aplicação com `?paisagem=1` no endereço ou chame `TaroOrientacao.ativarPaisagem()`. Esse modo adicional mostra a orientação acessível, tenta tela cheia quando a pessoa toca no botão e libera a interface após o aparelho ficar na horizontal.

Contato: preencher e-mail autorizado para publicação. Licença: a definir pelo autor. O uso de imagens de terceiros precisa ser autorizado; não publique baralhos proprietários.

## Rodada 3 — motores e dependências

Abra **Oficina** na faixa superior. Crie objetos de estudo (baralhos autorais, tiragens geométricas, temas e símbolos) por JSON, veja prévias, salve revisões, restaure e exporte/importе objetos. O sorteio autoral funciona dentro da Oficina; a integração total à mesa está pendente. As importações voluntárias não sobrescrevem objetos existentes com dados diferentes. O diagnóstico verifica bibliotecas disponíveis; execute `python verificar_dependencias.py` para verificar também idiomas OCR e caminhos de modelos de voz. `requirements-voz.txt` é opcional e separado. O GEP oficial e os modelos de voz não vieram no arquivo de origem. O novo manual é HTML. Consulte `docs/MOTORES.md` para a matriz individual M01–M30 e as seis responsabilidades transversais. Não se trata de release final.

### Distribuição
A raiz é a pasta a enviar ao GitHub. Não há árvore duplicada de interface. Os instaladores nativos são gerados pelo workflow, não estão compilados neste ZIP. A distribuição nativa incorpora Python via PyInstaller, evitando uma instalação global. Os inicializadores de código-fonte são alternativas de desenvolvimento e podem exigir internet. No Linux/macOS a instalação do Python ausente é feita pelo instalador nativo quando publicado, ou pelo usuário via gerenciador do sistema; não há elevação silenciosa de privilégios.

### Revisão de continuidade — inicialização e acervo
No Windows, extraia o ZIP e execute `INICIAR.bat`. O inicializador compara a versão distribuída com a versão instalada, prepara Python e bibliotecas quando necessário, tenta instalar WebView2 pelo Winget e compila `TARO.exe` localmente. Na primeira instalação ou atualização precisa de conexão para dependências; depois reutiliza o executável. O atalho usa o ícone A Lua. A janela nativa por PyWebView/WebView2 fecha o servidor ao ser encerrada. Nenhum executável Windows já compilado acompanha este ZIP de fonte. O build e a instalação no Windows ainda exigem teste real. Para acesso LAN, use `INICIAR_CELULAR.bat` depois de fechar a janela anterior. O modo GitHub continua independente.

Na Mesa, **Processar resposta da mesa** abre a síntese e inclui pulsos, intensidade, brilho, figurinha, etiquetas e notas, distinguindo marcas pessoais de interpretação tradicional. O acervo mantém o arquivo anterior de metadados em `biblioteca.json.bak` e não sobrescreve JSON corrompido. Não apague nem substitua sua pasta de dados. O índice de hashes é cache em memória, não uma alteração de imagens.

## Ateliê simbólico de baralhos

Abra Baralhos pelo menu de esferas, escolha o acervo, abra uma carta e clique em **Marcar símbolos na carta**. Arraste sobre a imagem para marcar até 100 regiões. Cada região guarda palavra-chave, identidade específica opcional, descrição visual, interpretação pessoal, etiquetas extras, tradição e fonte. As coordenadas são proporcionais; a foto original permanece intacta. O catálogo offline possui 19 categorias, 467 entradas e 92 associações específicas editoriais; os demais termos usam sugestões de sua categoria. Nenhuma associação constitui uma afirmação factual sobre poderes ou acontecimentos futuros. A numeração de caminhos sefiroticos é uma convenção de catálogo, sem atribuição automática de letras ou extremidades.

Use **Pesquisar símbolos no acervo** para localizar marcações do perfil em diferentes baralhos. O manual em foto/PDF/texto e o recorte original permanecem disponíveis. O OCR depende das dependências do modo instalado; a versão web não ganha OCR nativo com esta atualização.

Para o tarô tradicional, **Definir como padrão (mesa e tiragens)** grava uma preferência visual por perfil. A Mesa usa as fotos ligadas; o sorteio clássico continua com as regras existentes. Na aba Tiragens é possível escolher outro acervo visual ou o padrão embutido. Cartas sem foto usam o desenho interno. Leituras virtuais novas guardam referências das imagens e cópias dos significados e regiões da seleção original; não são cópias dos bytes das fotos. Oráculos livres, Lenormand e baralhos não equivalentes ao tarô têm **Consultar este oráculo**, com busca pelo nome, seleção e apresentação de manual e símbolos; esse modo não registra uma leitura no diário clássico nem altera seu sistema de treino.

Teste novo: `python app/testes/teste_atelie_simbolico.py`. Validação em Python/API local; interface responsiva e Windows ainda aguardam teste real. O executável é construído pelo inicializador conforme instruções anteriores, não está pré-compilado neste pacote.

### Revisão de navegação e acervo
- Biblioteca com o baralho original, cartões do acervo interno e registros legados conhecidos; recuperar pastas antigas é uma ação expressa, sem busca automática pelo computador.
- Classificação de acervos como baralho, manual ou outros; metadados editáveis, recorte sequencial com confirmação final, montagem de manual em PDF e OCR por página no desktop. Reconhecimento de títulos ingleses; tradução integral ainda não implementada.
- Seis atalhos de tema, galeria visual de tiragens, posições numeradas na mesa, modo falado e agenda com notas por horário.
- O reconhecimento local requer runtime/modelo de voz. OCR e PDF de fotografias requerem componentes locais. O reconhecimento opcional do navegador pode usar serviço remoto e exige confirmação.
- Validação: `app/testes/teste_navegacao.py`, `teste_atelie_simbolico.py`, `teste_pergunta_mesa_portatil.py`, `teste_editor_tiragens.py`, `teste_fala_voz.py`, `teste_aulas.py`, `teste_manual_e_perguntas.py` passaram. Interface em Chromium bloqueada por `ERR_BLOCKED_BY_ADMINISTRATOR`; Windows, celular físico e GitHub não validados.

### Revisão: seleção por naipe, catálogo expandido e agenda celestial

A ficha com foto oferece seis seletores independentes (maiores, quatro naipes e outros), com significado do manual ou referência original claramente identificada. Zoom de 100 a 300%, com rolagem e retorno à imagem integral. A seleção atualiza a associação; se outra foto já estiver vinculada ao mesmo arcano, é necessária confirmação. O catálogo contém 79 modelos fixos contando a carta do dia: 31 originais, 36 adaptações didáticas adicionais, 11 específicos de tipo de baralho e a carta do dia. A galeria não é exaustiva. Na mesa o formato mostra propósito e posições antes da confirmação; o manual e a aba Aulas dão acesso ao catálogo. Na agenda, luas marcam datas passadas e estrelas as presentes/futuras, pulsando nas datas anotadas. O padrão visual recebeu roxo mais intenso.

Validação desta revisão: 36/36 sorteios adicionais, editor 8/8, aulas 13/13, fala 18/18, manual 10/10, mesa portátil 8/8; testes de integração do acervo/agenda e ateliê aprovados. Sintaxe JS verificada. Teste Chromium bloqueado por política do ambiente (ERR_BLOCKED_BY_ADMINISTRATOR); não há validação visual real, Windows/macOS/Linux ou GitHub Pages nesta etapa. Testes históricos de contagem foram atualizados para verificar o subconjunto original e a expansão, sem reduzir a verificação de conteúdo dos modelos. Nenhum executável novo foi pré-compilado.

## Revisão — biblioteca, manuais e aprendiz

- As fotos antigas de uma coleção classificada como manual são registradas em `manual_paginas` na primeira abertura. Nenhum arquivo original é movido ou eliminado. A galeria mostra apenas fotos de cartas. Novas cartas entram na galeria; a pasta lógica **Manual em fotos / PDF** e **Manual em texto** guardam os documentos e transcrições. Reclassifique uma página caso necessário. É possível arquivar uma foto de carta e restaurá-la depois.
- O PDF pode agrupar até 200 páginas, com orçamento de resolução ajustado por volume; o OCR lê as imagens originais. Um PDF antigo disponível na pasta de manuais pode ser baixado novamente. A transcrição persistente é exportável em TXT. OCR exige Tesseract; tradução integral automática não está disponível.
- Novo ícone único: esfera violeta, estrela dourada em camadas (SVG, PNG, ICO). O executável e o instalador usarão o novo ícone ao serem recompilados.
- Tutorial com 23 passos e aula T10, incluindo três questões com correção e progresso por perfil. O manual HTML também descreve a organização do acervo.
- A edição GitHub permanece online no navegador; o bloqueio de orientação é aplicado novamente se o celular voltar ao retrato. Dados ficam em IndexedDB via Pyodide; a validação real do runtime público permanece pendente.
- Instalação Windows com Python incorporado pelo empacotador: alvo Windows 10/11 x64. Windows 7 não é suportado pelo pipeline atual. Linux/macOS: artefatos preparados em CI, ainda não compilados/testados nesta revisão. O botão de download depende de releases reais publicadas.
- Na instalação portátil compilada, o acesso PIN fica ligado por padrão (desative com `--sem-rede`). PIN e cookies são renovados ao reiniciar. Fora da rede local é necessário configurar VPN privada nos dois dispositivos. Opcionalmente, configure `TARO_ENDERECO_VPN` com o IP IPv4 privado/CGNAT atribuído ao computador para o painel exibir esse link. Não encaminhe a porta na internet. O programa não fornece túnel ou serviço de VPN.

### Verificação reproduzível

`python app/testes/teste_estresse_50.py --relatorio docs/ESTRESSE_50.json` executa 50 perfis determinísticos × 20.000 casos de propriedades; não são agentes de IA autônomos nem testes ponta a ponta. `docs/REGRESSAO_ATUAL.json` registra também as falhas e bloqueios. A suíte histórica do tutorial requer o DOCX e a peça comum não distribuídos; a versão portátil verifica o HTML e os alvos. Chromium bloqueou a navegação por política de ambiente; validação visual/física pendente. Nenhum instalador nativo foi compilado aqui.

### Revisão do leitor e distribuição
Abra Biblioteca → baralho → Manual em fotos → miniatura. O leitor ocupa a tela, oferece zoom de 100 a 600%, navegação, ajuste inteiro e escolha da capa. Volte sem perder a seleção; Salvar ordem persiste a sequência.
No Windows, feche a instância antiga e execute INICIAR.bat para recompilar. Os atalhos usam ICO versionado e a janela aplica ícones Win32. Atalhos antigos fixados manualmente podem precisar ser desafixados e fixados novamente. Não se apaga o cache global do Windows.
No GitHub, a versão web permanece a entrada principal; o botão Baixar programa só oferece instaladores realmente publicados. Rotação automática depende do navegador; quando indisponível, a tela pede para girar manualmente. A versão remota usa o PIN do PC e rede privada/VPN.
