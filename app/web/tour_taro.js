// TARÔ · passo a passo com balões (01/12/2026; padrão de todos os programas: E:\PROJETOS\_COMUM\TOUR_GUIADO). Texto em instrução curta: "primeiro faça isto, depois isto".
// O balão aponta o controle certo de cada tela. A tela interna reservada ao dono não faz parte deste passo a passo.
'use strict';
(() => {
  const ir = nome => () => abrirAba(nome);
  const sub = nome => async () => { abrirAba('tiragens'); await new Promise(r => setTimeout(r, 400)); abrirSub(nome); };
  Tour.registrar({
    nome: 'principal', titulo: 'Passo a passo do Tarô', passos: [
      { alvo: '#bPerfil', titulo: 'Primeiro, escolha quem vai à mesa', texto: 'Clique aqui para trocar o perfil. Visitante vê tudo, mas não grava nada. Outra pessoa entra só com apelido.', antes: ir('inicio') },
      { alvo: '#bolinhas', titulo: 'O menu de bolinhas', texto: 'As bolinhas levam às telas mais usadas: Mesa, Cartas, Tiragens, Baralhos, Treino, Dado, Pontos e Música. A bolinha Mais mostra as outras abas (Início, Agenda, Precisão, Conversões, Aulas, Exercícios, Config. e Instrução).' },
      { alvo: '#mDig', titulo: 'Mesa livre: digite a carta que saiu', texto: 'Escreva "10 co" para o Dez de Copas, "18" para A Lua, "rainha es" para a Rainha de Espadas. Aperte Enter para pôr a carta na mesa e Tab para marcar invertida.', antes: ir('mesa') },
      { alvo: '#feltro', titulo: 'A carta aparece no feltro', texto: 'Arraste com o mouse. Teclas: G gira, I inverte, T aumenta, A anota, Z desfaz, Delete tira. Claro = sim; escuro = não e leitura invertida, sem girar a imagem. Maiores = panorama geral; menores = detalhes. Os números de 1 a 4 marcam o pulso (claro, escuro, vermelho, dourado).' },
      { alvo: '#mChances', titulo: 'A mesa conta o que já saiu', texto: 'Aqui aparecem as chances do que falta (sem repor). Quando embaralhar de verdade, aperte "Embaralhei de novo".' },
      { alvo: '#mSelar', titulo: 'Selar uma pergunta', texto: 'Se a pergunta tem resposta que dá para conferir depois, escreva-a, clique em Selar e marque SIM ou NÃO com a data. No dia, a Agenda pergunta se aconteceu.' },
      { alvo: '#tComeca', titulo: 'Treino: trave o contrato primeiro', texto: 'No Treino, defina o tamanho e a hipótese e clique em "Travar o contrato e começar". O programa tranca o alvo antes; você sela o palpite e só então vê o alvo.', antes: ir('treino') },
      { alvo: '#bolinhas [data-bol=dado]', titulo: 'Dado: treine com acaso conhecido', texto: 'O Dado treina o palpite com acaso conhecido (1 em 6). A Agenda, com as perguntas seladas que já podem ser conferidas, fica na bolinha Mais.' },
      { alvo: '#bolinhas [data-bol=_mais]', titulo: 'Precisão e as outras abas: em Mais', texto: 'Clique em Mais para abrir a lista completa. Em Precisão cada série tem o seu acaso: ficar dentro da faixa clara é igual a chutar, e com menos de 30 tentativas ainda é cedo para concluir.' },
      { alvo: '#cBusca', titulo: 'Cartas: procure e leia', texto: 'Digite o nome ou uma palavra e escolha o naipe. Clique numa carta para ver o sentido em pé, invertido e por área da vida.', antes: ir('cartas') },
      { alvo: '.tiragem-galeria', titulo: 'Tiragens: primeiro escolha a tiragem', texto: 'Escolha um quadradinho na galeria principal. O formato abre com as posições numeradas e as opções Tiragem automatizada ou Jogar na mesa.', antes: ir('tiragens') },
      { alvo: '#fTema', titulo: 'Depois o assunto e a pergunta', texto: 'Escolha o assunto e, se quiser, escreva a pergunta. A semente repete a mesma tiragem quando você precisar rever.', antes: sub('tirar') },
      { alvo: '#bTirar', titulo: 'Por fim, embaralhe e tire', texto: 'Clique em "Embaralhar e tirar". O resultado aparece ao lado, com o sentido de cada posição, e entra no histórico para o retorno.' },
      { alvo: '#sub-editor', titulo: 'Minhas tiragens', texto: 'Aqui você cria tiragens suas: escreva o nome, as posições (de 1 a 12), mude a ordem arrastando e salve. Elas aparecem na lista de Tiragens.', antes: sub('editor') },
      { alvo: '#cvOk', titulo: 'Conversões entre baralhos', texto: 'Escolha a carta, o baralho de destino (78, 22, 56…) e o método. Clique em Converter para ver a correspondência com a explicação.', antes: ir('conversoes') },
      { alvo: '#aba-aulas', titulo: 'Aulas: contas passo a passo', texto: 'Cada aula mostra as contas com os números do próprio programa, tem um teste de 3 perguntas e um botão para treinar o assunto.', antes: ir('aulas') },
      { alvo: '#exTipo', titulo: 'Exercícios: treine por assunto', texto: 'Escolha o assunto (ou deixe misturado) e responda. O que você erra volta mais cedo. O placar compara com o acaso de 25%.', antes: ir('exercicios') },
      { alvo: '#aba-biblioteca', titulo: 'Biblioteca e manuais separados', texto: 'Abra um baralho. As cartas ficam na galeria e as páginas e o texto do manual ficam em pastas próprias. Use + para adicionar cartas. Clique numa miniatura do manual para ampliar, navegar e definir a capa. Salvar ordem conserva a sequência. Abra uma carta para identificar, recortar ou marcar símbolos.', antes: ir('biblioteca') },
      { alvo: '#mVoz', titulo: 'Modo falado', texto: 'Ative o microfone ou digite comandos. Diga o nome da carta, pulso, brilho e etiqueta. Revise o resultado e processe a mesa.', antes: ir('mesa') },
      { alvo: '#aba-agenda', titulo: 'Agenda e horários', texto: 'Clique num dia para anotar um compromisso. Estrelas indicam compromissos futuros e luas registram os dias passados.', antes: ir('agenda') },
      { alvo: '#hudPontos', titulo: 'Aprendiz e XP', texto: 'Consulte os exercícios, acertos e progresso; XP é uma pontuação de treino, não prova de capacidade divinatória.' },
      { alvo: '#bLetra', titulo: 'Letra maior ou menor', texto: 'O botão A+ aumenta a letra em todas as telas; clique de novo para voltar ao tamanho anterior.' },
      { alvo: '#bTour', titulo: 'Quando precisar de ajuda', texto: 'Este botão repete o passo a passo quando você quiser. F1 abre a Instrução em qualquer tela, com os balões numerados e o botão para abrir o manual em documento.' },
    ],
  });
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-tour]'); if (!b) return;
    Tour.iniciar(b.dataset.tour);
  });
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-manual]'); if (!b) return;
    seguro(async () => { await api('abrir_manual'); avisar('Manual aberto.'); });
  });
})();
