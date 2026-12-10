// TARÔ · Início (01), Agenda (06), Precisão (07), Config. (12, com perfis, pulsos e grafo) e Instrução (13). Claude, 20/11/2026.
'use strict';

// ------------------------------------------------------------------ Início · Quem vai à mesa?
APP.abrir.inicio = async () => {
  await carregarInicio();
  const I = APP.ini, ag = I.agenda, b = I.bloco_aberto;
  const hoje = ag ? ag.pendentes.filter(x => x.pode) : [];
  $('#aba-inicio').innerHTML = `<div class="vidro painel"><h2>Quem vai à mesa?</h2>
      <div class="perfis">${I.perfis.map(p => `<button class="cartao-perfil${p.id === APP.perfil ? ' on' : ''}" data-p="${p.id}"><span class="av">${esc(p.nome[0].toUpperCase())}</span><b>${esc(p.nome)}</b><small>${p.tipo === 'dono' ? 'dono' : 'outra pessoa'}</small></button>`).join('')}
        <button class="cartao-perfil${APP.perfil === 'visitante' ? ' on' : ''}" data-p="visitante"><span class="av">?</span><b>Visitante</b><small>não grava nada</small></button>
        <button class="cartao-perfil novo" id="iNovo"><span class="av">+</span><b>Novo perfil</b><small>só o apelido</small></button></div></div>
    ${b ? `<div class="vidro painel destaque"><h3>Sessão interrompida</h3><p>O bloco <b>${esc(b.id)}</b> (${esc(b.tipo_nome)}) ficou aberto em ${b.feitas} de ${b.tamanho}. Nenhuma tentativa foi anulada: o palpite foi gravado antes de abrir cada alvo. O contrato não muda.</p>
      <div class="linha"><button class="btn" id="iRetoma">Retomar na tentativa ${b.proxima || b.tamanho}</button><button class="btn s" id="iFecha">Fechar como incompleto</button></div></div>` : ''}
    <div class="duas-iguais">
      <div class="vidro painel"><h3>Para conferir hoje</h3>${hoje.length ? hoje.map(x => `<div class="lin-ret" data-ag="1"><b>${esc(x.pergunta)}</b><div class="sub">palpite ${SN[x.palpite]} · selada (${esc(x.impressao)})</div></div>`).join('') : '<p class="sub">Nada para conferir hoje.</p>'}
        ${I.sem_retorno ? `<p class="sub">${I.sem_retorno} tiragem(ns) do programa esperando retorno (Tiragens → Retorno).</p>` : ''}
        <div class="linha"><button class="btn" onclick="abrirAba('treino')">Começar bloco de treino</button><button class="btn s" onclick="abrirAba('mesa')">Abrir a mesa</button><button class="btn s" onclick="abrirAba('dado')">Treino com dado</button></div></div>
      <div class="vidro painel"><h3>A sua semana, contra o acaso</h3>${(I.semana || []).length ? I.semana.map(s => `<div class="compara"><span>${esc(s.nome)}</span><div class="barra duplo"><i style="width:${Math.round((s.taxa || 0) * 100)}%"></i><em style="left:${Math.round(s.acaso * 100)}%" title="acaso"></em></div><b>${pct(s.taxa)}</b></div><p class="sub mini">${s.acertos} de ${s.n} · acaso ${pct(s.acaso)} · ${esc(s.leitura)}</p>`).join('') : '<p class="sub">Sem treino ainda.</p>'}
        <div id="iCeu" class="sub"></div></div>
    </div>`;
  $$('.cartao-perfil[data-p]').forEach(x => x.onclick = () => trocarPerfil(x.dataset.p));
  $('#iNovo').onclick = () => {
    modal(`<h2>Novo perfil</h2><p class="sub">Para outra pessoa, guarde só o apelido. A data de nascimento é opcional (serve para o ASTRAL).</p>
      <label>Apelido</label><input id="nNome" maxlength="60"><label>Nascimento (opcional)</label><input id="nNasc" type="date">
      <label>Senha (opcional; protege as leituras desta pessoa)</label><input id="nSenha" type="password" autocomplete="new-password">
      <div class="linha"><button class="btn" id="nOk">Criar</button><button class="btn s" onclick="fecharModal()">Cancelar</button></div>`);
    $('#nOk').onclick = () => seguro(async () => {
      const senha = $('#nSenha').value;
      const r = await api('salvar_pessoa', {dados: {nome: $('#nNome').value, nascimento: $('#nNasc').value, senha}});
      if (senha) await api('entrar_perfil', {id: r.pessoa, senha});
      fecharModal(); await carregarInicio(); APP.perfil = r.pessoa; localStorage.setItem('taro_perfil', r.pessoa); APP.abrir.inicio(); });
  };
  if ($('#iRetoma')) $('#iRetoma').onclick = () => abrirAba(b.tipo === 'dado' ? 'dado' : 'treino');
  if ($('#iFecha')) $('#iFecha').onclick = () => { abrirAba(b.tipo === 'dado' ? 'dado' : 'treino'); setTimeout(() => TRE.b && telaFim(alvoTreino(b.tipo === 'dado'), true), 300); };
  $$('[data-ag]').forEach(x => x.onclick = () => abrirAba('agenda'));
  const p = I.perfis.find(x => x.id === APP.perfil);
  if (p && p.nascimento) {
    api('astral', {dados: {pessoa: p.id}}).then(x => { $('#iCeu').innerHTML = `<p>Céu de hoje (ASTRAL): Sol em ${esc(x.hoje.signo)} ${esc(x.hoje.grau)} → <b>${esc(x.hoje_maior.nome)}</b> e <b>${esc(x.hoje_menor.nome)}</b>.</p>`; }).catch(() => {});
  } else {
    api('astral', {dados: {nascimento: new Date().toLocaleDateString('sv-SE')}}).then(x => { $('#iCeu').innerHTML = `<p>Céu de hoje: Sol em ${esc(x.hoje.signo)} → <b>${esc(x.hoje_maior.nome)}</b> e <b>${esc(x.hoje_menor.nome)}</b>.</p>`; }).catch(() => {});
  }
};

// ------------------------------------------------------------------ Agenda
APP.abrir.agenda = () => desenharAgenda(APP.mesAgenda || '');
async function desenharAgenda(mes) {
  const a = await api('agenda', {mes});
  const notas=(await api('agenda_notas')).notas; APP.notasAgenda=notas;
  APP.mesAgenda = a.mes;
  const [ano, m] = a.mes.split('-').map(Number);
  const primeiro = new Date(ano, m - 1, 1), dias = new Date(ano, m, 0).getDate();
  const nomeMes = primeiro.toLocaleDateString('pt-BR', {month: 'long', year: 'numeric'});
  const hoje = new Date().toLocaleDateString('sv-SE');
  let cel = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'].map(d => `<div class="dsem">${d}</div>`).join('') + '<div></div>'.repeat(primeiro.getDay());
  for (let d = 1; d <= dias; d++) {
    const k = `${a.mes}-${String(d).padStart(2, '0')}`, x = a.dias[k], nn=notas.filter(n=>n.dia===k);const dist=Math.round((new Date(k+'T00:00:00')-new Date(hoje+'T00:00:00'))/864e5);const pulso=nn.length&&dist>=0;
    cel += `<button type="button" data-dia="${k}" style="--dia-pulso:${Math.min(9,1.2+Math.max(0,dist)*.35)}s" class="dia${pulso?' compromisso':''}${k === hoje ? ' hoje' : ''}${x ? ' tem' : ''}" title="${x ? `${x.blocos} bloco(s), ${x.tentativas} tentativas, ${x.minutos} min` : ''}"><b>${d}</b>${dist<0?'<span class="agenda-astro lua-dia" aria-label="Dia passado">☾</span>':'<span class="agenda-astro estrela-dia'+(pulso?' marcada':'')+'" aria-label="Dia presente ou futuro">★</span>'}${x ? `<small>${x.blocos}× · ${x.minutos} min</small>${x.cansado ? '<i class="m-c">cansado</i>' : ''}${x.incompleto ? '<i class="m-i">interrompido</i>' : ''}` : ''}${nn.length?`<small>🔔 ${nn.length} anotação(ões)</small>`:''}</button>`;
  }
  const mesAnt = new Date(ano, m - 2, 1), mesProx = new Date(ano, m, 1);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
  $('#aba-agenda').innerHTML = `<div class="duas"><div class="vidro painel"><h2>Leituras seladas para conferir</h2>
      ${a.pendentes.length ? a.pendentes.map(x => `<div class="ret-item"><b>${esc(x.pergunta)}</b><div class="sub">sua resposta: ${SN[x.palpite]} · conferir em ${esc(x.conferir_em)} · impressão ${esc(x.impressao)}${x.conferido === 'nao_sei' ? ' · ainda não sabia' : ''}</div>
        <div class="botoes">${x.pode ? `<button class="opc sim" data-cf="caiu" data-id="${x.id}">Caiu (aconteceu)</button><button class="opc nao" data-cf="nao_caiu" data-id="${x.id}">Não caiu</button><button class="opc parte" data-cf="nao_sei" data-id="${x.id}">Ainda não sei</button>` : '<span class="sub">ainda não chegou o dia</span>'}</div></div>`).join('') : '<p class="sub">Nenhuma leitura selada pendente. Sele uma leitura na Mesa livre.</p>'}
      ${a.sorteios_sem_retorno ? `<p class="sub">${a.sorteios_sem_retorno} tiragem(ns) do programa sem retorno: <a href="#" id="aRet">dar retorno</a>.</p>` : ''}</div>
    <div class="vidro painel"><div class="linha entre"><button class="btn s" data-m="${iso(mesAnt)}">◀</button><h2>${esc(nomeMes)}</h2><button class="btn s" data-m="${iso(mesProx)}">▶</button></div>
      <div class="calendario">${cel}</div><p class="sub">Cada dia mostra os blocos de treino, os minutos e as marcas (cansado no fim, interrompido).</p></div></div>`;
  $$('[data-dia]').forEach(b=>b.onclick=()=>TaroAgenda.dia(b.dataset.dia));
  $$('[data-m]').forEach(b => b.onclick = () => seguro(() => desenharAgenda(b.dataset.m)));
  $$('[data-cf]').forEach(b => b.onclick = () => seguro(async () => { await api('conferir', {id: b.dataset.id, resposta: b.dataset.cf}); avisar('Conferido.'); desenharAgenda(a.mes); carregarInicio(); }));
  if ($('#aRet')) $('#aRet').onclick = e => { e.preventDefault(); abrirAba('tiragens'); abrirSub('retorno'); };
}

// ------------------------------------------------------------------ Precisão comparada com o acaso
APP.abrir.precisao = async () => {
  const s = (await api('precisao')).series;
  const bl = (await api('blocos')).blocos;
  $('#aba-precisao').innerHTML = `<div class="vidro painel"><h2>Precisão comparada com o acaso</h2>
     <p class="sub">Cada série tem o seu acaso e nunca se soma com outra. A faixa clara mostra onde caem 95% dos placares de quem só chuta.</p>
     ${s.filter(x => x.n).length ? '' : '<p class="vazio">Ainda não há tentativas. Faça um bloco no Treino ou no Dado, ou confira uma leitura selada.</p>'}
     <div class="series">${s.filter(x => x.n).map(x => `<div class="serie"><div class="linha entre"><h3>${esc(x.nome)}</h3><span class="sub">${x.blocos ? x.blocos + ' bloco(s) · ' : ''}${x.n} tentativas</span></div>
        ${grafico(x)}<p><b>${x.acertos}</b> de ${x.n} = <b>${pct(x.taxa)}</b> · acaso ${pct(x.acaso)} (esperado ${x.esperado}; faixa 95%: ${x.faixa95[0]} a ${x.faixa95[1]}) · chance só chutando: ${(x.p_valor * 100).toFixed(1)}%</p>
        ${x.ic95_observado?`<p class="sub">IC 95% da taxa observada (Wilson): ${(x.ic95_observado[0]*100).toFixed(1)}% – ${(x.ic95_observado[1]*100).toFixed(1)}%.</p>`:''}${Number.isFinite(x.p_holm_exploratorio)?`<p class="sub">p ajustado (Holm, exploratório): ${x.p_holm_exploratorio.toPrecision(3)}. Não comprova capacidade paranormal.</p>`:''}<p class="aviso">${esc(x.leitura)}</p></div>`).join('')}</div></div>
    <div class="vidro painel"><h2>Blocos fechados</h2>${bl.length ? `<table><tr><th>Quando</th><th>Bloco</th><th>Tipo</th><th>Placar</th><th>Faixa do acaso</th><th>Estado</th><th>Cansaço</th></tr>
      ${bl.map(b => `<tr><td>${esc(b.criado.slice(0, 16))}</td><td class="semente">${esc(b.id)}</td><td>${esc(b.tipo_nome)}</td><td><b>${b.acertos}</b>/${b.feitas}</td><td>${b.faixa95[0]}–${b.faixa95[1]}</td><td>${esc(b.estado)}</td><td>${esc(b.cansaco_antes)} → ${esc(b.cansaco_fim || '')}</td></tr>`).join('')}</table>` : '<p class="sub">Nenhum bloco fechado.</p>'}</div>`;
};
function grafico(x) {
  const W = 520, H = 160, n = x.curva.length, p = x.acaso;
  if (!n) return '';
  const X = i => 30 + (n === 1 ? W - 40 : (i / (n - 1)) * (W - 40)), Y = v => H - 20 - v * (H - 30);
  let banda = '', topo = [], fundo = [];
  for (let i = 0; i < n; i++) { const k = i + 1, m = 1.96 * Math.sqrt(p * (1 - p) / k); topo.push(`${X(i)},${Y(Math.min(1, p + m))}`); fundo.unshift(`${X(i)},${Y(Math.max(0, p - m))}`); }
  banda = `<polygon points="${topo.concat(fundo).join(' ')}" class="g-banda"/>`;
  const linha = x.curva.map((v, i) => `${X(i)},${Y(v)}`).join(' ');
  return `<svg viewBox="0 0 ${W} ${H}" class="grafico" role="img" aria-label="acerto acumulado contra o acaso">${banda}
    <line x1="30" x2="${W - 10}" y1="${Y(p)}" y2="${Y(p)}" class="g-acaso"/><text x="${W - 12}" y="${Y(p) - 4}" text-anchor="end" class="g-txt">acaso ${pct(p)}</text>
    <polyline points="${linha}" class="g-linha"/><text x="4" y="${Y(1) + 4}" class="g-txt">100%</text><text x="4" y="${Y(0) + 4}" class="g-txt">0%</text></svg>`;
}

// ------------------------------------------------------------------ Config.: pulsos, perfis e grafo
APP.abrir.config = async () => {
  const pu = (await api('pulsos')).pulsos, a = await api('aprendizado');
  await carregarInicio();
  $('#aba-config').innerHTML = `<div class="duas-iguais">
    <div class="vidro painel"><h2>Pulsos</h2><p class="sub">Os nomes são os seus. Pulso novo entra como "em teste".</p>
      <table><tr><th>Letra</th><th>Nome</th><th>Sentido</th><th></th></tr>${pu.map(p => `<tr><td><span class="pulso p-${esc(p.id)}">${esc(p.letra)}</span></td><td>${esc(p.nome)}</td><td>${esc(p.sentido)}${p.intensidade ? ' (com intensidade 1 a 5)' : ''}</td><td>${p.teste ? '<span class="tag">em teste</span>' : ''}</td></tr>`).join('')}</table>
      <h3>Criar pulso novo</h3><label>Nome</label><input id="puNome" maxlength="30" placeholder="ex.: Azulado"><label>Letra</label><input id="puLetra" maxlength="1" placeholder="A">
      <label>O que ele quer dizer</label><input id="puSent" maxlength="80"><label class="caixinha"><input type="checkbox" id="puInt"> tem intensidade (1 a 5)</label>
      <button class="btn" id="puOk">Criar pulso</button></div>
    <div class="vidro painel"><h2>Perfis</h2>${APP.ini.perfis.map(p => `<p><b>${esc(p.nome)}</b> <span class="sub">${p.tipo === 'dono' ? 'dono' : 'outra pessoa'}${p.nascimento ? ' · nasc. ' + esc(p.nascimento) : ''}</span></p>`).join('')}
      <p class="sub">Para corrigir nome e nascimento, use a aba ASTRAL. Signo e idade servem só como dado de análise.</p>
      <h2>Grafos de aprendizado</h2>
      ${a.grafos.map(g => g.erro ? `<p class="aviso">${esc(g.nome)}: desligado (${esc(g.erro)}). O programa funciona, só não aprende.</p>` : `<p><b>${esc(g.nome)}</b> · <code>${esc(g.arquivo)}</code><br>nós ${g.nos} · ligações ${g.arestas} · episódios ${g.episodios}</p>
        ${g.ligacoes.length ? `<table><tr><th>De</th><th>Para</th><th>Peso</th><th>+</th><th>−</th></tr>${g.ligacoes.slice(0, 8).map(l => `<tr><td>${esc(l.de)}</td><td>${esc(l.para)}</td><td>${l.peso}</td><td>${l.sucessos}</td><td>${l.falhas}</td></tr>`).join('')}</table>` : '<p class="sub">Ainda sem experiência gravada.</p>'}`).join('')}
      <p class="sub">Retorno das tiragens do programa: ${a.estatistica.retornos} · leitura ${pct(a.estatistica.taxa_reais)} × controle ${pct(a.estatistica.taxa_controle)}. ${esc(a.estatistica.leitura)}</p>
      <p class="aviso">${APP.ini.grafo_local?'Grafo de experiência local, separado do contrato GEP V1.':'Formato do cérebro do Nerael (contrato GEP V1), em arquivos próprios.'} O programa nunca escreve no cérebro. Peso do treino muda só pela diferença ao acaso. Sem modelo de IA: só sorteio, contas e grafo.</p></div></div>`;
  $('#puOk').onclick = () => seguro(async () => { await api('salvar_pulso', {dados: {nome: $('#puNome').value, letra: $('#puLetra').value, sentido: $('#puSent').value, intensidade: $('#puInt').checked, teste: true}}); avisar('Pulso criado.'); APP.abrir.config(); });
};

// ------------------------------------------------------------------ Instrução (F1)
APP.abrir.ajuda = async () => {
  const volta = APP.vindoDe && APP.vindoDe !== 'ajuda' ? APP.vindoDe : 'inicio';
  $('#aba-ajuda').innerHTML = `<div class="vidro painel texto"><div class="linha entre"><h2>Instrução</h2><button class="btn s" onclick="abrirAba('${volta}')">Sair (volta para a tela de antes)</button></div>
    <ol class="baloes">
      <li><b>Início:</b> escolha quem vai à mesa. <i>Visitante</i> não grava nada. Outra pessoa entra só com apelido.</li>
      <li><b>Mesa livre:</b> o seu baralho físico. Digite a carta que saiu (<b>10 co</b> = Dez de Copas, <b>18</b> = A Lua, <b>rainha es</b>), Enter põe na mesa, Tab marca invertida. Arraste com o mouse. Teclas: G gira 90°, I inverte, T aumenta, A anota, Z desfaz, Delete tira, 1 a 4 marcam o pulso.</li>
      <li><b>Pulsos:</b> claro (C) = sim, escuro (E) = não e sentido invertido (sem girar a carta), vermelho (V) = intensidade variável 1 a 5, sem voto fixo, dourado (D) = em teste. Carta de lado: orientação independente, sem voto fixo; Maiores abrangem todos os aspectos da pergunta e Menores detalham. Crie pulsos novos em Config.</li>
      <li><b>Sem repor:</b> a mesa conta as cartas que já saíram e mostra as chances do que falta. Marque <b>Embaralhei de novo</b> quando embaralhar.</li>
      <li><b>Selar:</b> se a pergunta tem resposta conferível, sele com SIM/NÃO e a data. No dia, a <b>Agenda</b> pergunta: caiu ou não caiu.</li>
      <li><b>Treino:</b> o programa tranca o alvo antes do play e mostra a impressão. Você tira as cartas, sela o palpite com a confiança e só então vê o alvo. A impressão confere que nada mudou.</li>
      <li><b>Dado:</b> o número fica debaixo do copo antes do palpite. Acaso de 1 em 6. Não é loteria.</li>
      <li><b>Precisão:</b> cada série tem o seu acaso. Ficar dentro da faixa clara é igual a chutar. Menos de 30 tentativas ainda é cedo.</li>
      <li><b>Tiragens:</b> sorteio do próprio programa (1 carta, 3 cartas, Cruz Celta, sim/não, carta do dia), com semente que repete a tiragem, retorno com carta de controle e exportação (texto, WhatsApp, JSON, imagem).</li>
      <li><b>ASTRAL:</b> com a data de nascimento, o arcano maior do signo do Sol e o menor do decanato (Golden Dawn), pelo mesmo motor de céu do ASTRAL.</li>
      <li><b>A+</b> aumenta a letra. <b>F1</b> abre esta instrução em qualquer tela.</li>
    </ol>
    <h3>Passo a passo e manual</h3>
    <p>O <b>Passo a passo</b> leva você pelas telas, com balões que apontam cada controle e dizem o que fazer primeiro. O <b>manual</b> é um documento curto com os mesmos passos e prints.</p>
    <p><button class="btn" data-tour="principal">Começar o passo a passo</button> <button class="btn s" data-manual="1">Abrir o manual (documento)</button></p>
    <h3>Modo instrução (balões numerados)</h3>
    <p>Liga nove balões numerados em todas as telas, mostrando para que serve cada parte. Fica ligado até você desligar.</p>
    <p><button class="btn" data-baloes="1">Mostrar balões em todas as telas</button> <button class="btn s" data-baloes="0">Desligar</button></p>
    <h3>Palavras do programa</h3>
    <p><b>Selar:</b> gravar antes de saber a resposta; não muda mais. <b>Acaso:</b> quanto se acerta só chutando. <b>Sem repor:</b> a carta que saiu não volta até embaralhar. <b>Impressão:</b> código que prova que o alvo não mudou. <b>Incompleto:</b> bloco parado antes do fim.</p>
    <p class="aviso">Leitura para reflexão; não é certeza. O desenho das cartas é próprio do programa (não usa imagem de baralho com direitos).</p></div>`;
};

// ------------------------------------------------------------------ Meus baralhos (tela 10): D:\TAROT só para ler, um baralho por vez
APP.abrir.baralhos = async () => {
  const r = await api('baralhos');
  $('#aba-baralhos').innerHTML = `<div class="duas"><div class="vidro painel"><h2>Meus baralhos</h2>
      <p class="sub">Pasta: <code>${esc(r.pasta)}</code> · só leitura: nada é movido, renomeado ou apagado.</p>
      ${r.existe ? r.baralhos.map(b => `<div class="lin-ret${b.nome === APP.barAberto ? ' on' : ''}" data-b="${esc(b.nome)}"><b>${esc(b.nome)}</b>${b.nome === r.mesa ? ' <span class="tag">na mesa</span>' : ''}<div class="sub">${b.imagens} imagens</div></div>`).join('')
        : '<p class="aviso">A pasta não foi encontrada.</p>'}
      <p class="aviso">Imagem de baralho de terceiros: uso pessoal. Ela aparece só nesta janela e não vai para a exportação (lá vale o desenho próprio do programa).</p></div>
    <div class="vidro painel" id="barCorpo"><p class="vazio">Escolha um baralho. Só ele é carregado, em miniatura.</p></div></div>`;
  $$('#aba-baralhos [data-b]').forEach(x => x.onclick = () => seguro(() => abrirBaralho(x.dataset.b, r.mesa)));
  if (APP.barAberto) seguro(() => abrirBaralho(APP.barAberto, r.mesa));
};
async function abrirBaralho(nome, mesa) {
  APP.barAberto = nome;
  $$('#aba-baralhos [data-b]').forEach(x => x.classList.toggle('on', x.dataset.b === nome));
  const t0 = performance.now();
  const b = await api('abrir_baralho', {baralho: nome});
  const url = a => '/baralho/' + encodeURIComponent(nome) + '/' + a.split('/').map(encodeURIComponent).join('/');
  const opcoes = '<option value="">— qual carta é? —</option>' + APP.cartas.map(c => `<option value="${c.id}">${esc(c.nome)}</option>`).join('');
  $('#barCorpo').innerHTML = `<div class="linha entre"><h2>${esc(nome)}</h2>
      <button class="btn${nome === mesa ? ' s' : ''}" id="barMesa">${nome === mesa ? 'Tirar da mesa' : 'Usar este baralho na Mesa livre'}</button></div>
    <p>${b.arquivos.length} imagens · <b>${b.ligadas}</b> de 78 cartas ligadas por você · conferido em ${Math.round(performance.now() - t0)} ms</p>
    ${b.copias.length ? `<p class="aviso">Cópias iguais (mesmo conteúdo): ${b.copias.map(c => esc(c.join(' = '))).join(' · ')}</p>` : ''}
    ${b.nao_imagem.length ? `<p class="aviso">Não são imagem de verdade (pelos primeiros bytes): ${esc(b.nao_imagem.join(', '))}</p>` : ''}
    <p class="sub">O programa nunca adivinha pelo nome do arquivo: diga qual carta é cada imagem. Faltam ${b.faltam.length} cartas.</p>
    <div class="grade-bar">${b.arquivos.map(a => `<div class="gb${a.carta ? ' ligada' : ''}"><img loading="lazy" src="${url(a.arquivo)}" alt="${esc(a.arquivo)}">
      <small title="${esc(a.arquivo)}">${esc(a.arquivo.split('/').pop())}</small><select data-arq="${esc(a.arquivo)}">${opcoes}</select></div>`).join('')}</div>`;
  b.arquivos.forEach(a => { const s = $(`#barCorpo select[data-arq="${CSS.escape(a.arquivo)}"]`); if (s) s.value = a.carta; });
  $$('#barCorpo select[data-arq]').forEach(s => s.onchange = () => seguro(async () => {
    const r = await api('ligar_carta', {baralho: nome, arquivo: s.dataset.arq, carta: s.value});
    s.closest('.gb').classList.toggle('ligada', !!s.value);
    avisar(`${s.value ? 'Ligada' : 'Desligada'}. ${r.ligadas} de 78 cartas ligadas.`);
  }));
  $('#barMesa').onclick = () => seguro(async () => { await api('baralho_na_mesa', {baralho: nome === mesa ? '' : nome}); avisar(nome === mesa ? 'A mesa volta ao desenho do programa.' : 'A Mesa livre vai mostrar as imagens deste baralho (as cartas ligadas).'); APP.abrir.baralhos(); });
}
