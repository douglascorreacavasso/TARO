// TARÔ · telas CONVERSÕES (tipos de baralho, conversões, escolas, baralhos do doug) e EXERCÍCIOS (treino e melhoramento). Claude, 22/11/2026.
// Tudo offline: as contas vêm do próprio programa (taro/tipos_baralho.py e taro/exercicios.py), nada é adivinhado na tela.
'use strict';

const METODO_AJUDA = {
  numero: 'Ás = 1 … 10, Valete 11, Cavaleiro 12, Rainha 13, Rei 14 ↔ o arcano de mesmo número (15 a 21 reduzem pela soma dos dígitos).',
  astro: 'Golden Dawn: menores 2 a 10 pelo decanato → signo → arcano do signo; arcano de planeta ↔ decanatos do regente.',
  elemento: 'Naipe ↔ elemento ↔ arcano de elemento (Paus Fogo XX, Copas Água XII, Espadas Ar 0, Ouros Terra XXI).'
};

// ------------------------------------------------------------------ Conversões
APP.abrir.conversoes = async () => {
  if (!APP.ini) await carregarInicio();
  const [tb, bar, dif] = await Promise.all([api('tipos_baralho'), api('baralhos'), api('escola_dif', {de: 'waite', para: 'marselha'})]);
  const tipos = tb.tipos;
  const opCartas = (APP.cartas || []).map(c => `<option value="${c.id}">${esc(c.nome)}</option>`).join('');
  const opTipos = Object.entries(tipos).map(([k, t]) => `<option value="${k}">${esc(t.nome)}</option>`).join('');
  const opMetodos = Object.entries(tb.metodos).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('');
  const opEscolas = Object.entries(tb.escolas).map(([k, v]) => `<option value="${k}">${esc(k.charAt(0).toUpperCase() + k.slice(1))}</option>`).join('');
  const tiragensTipo = k => Object.entries(tb.tiragens_do_tipo[k]).filter(([, t]) => t.especifica).map(([, t]) => esc(t.nome)).join('; ');
  $('#aba-conversoes').innerHTML = `
    <div class="vidro painel"><h2>Tipos de baralho</h2>
      <p class="sub">Cada tipo é um recorte das 78 cartas do banco. Escolha o tipo na hora de tirar (Tiragens → Mais opções → Baralho).</p>
      <table class="tab"><tr><th>Tipo</th><th>Cartas</th><th>O que é</th><th>Tiragens só dele (sugestão do Claude)</th></tr>
      ${Object.entries(tipos).map(([k, t]) => `<tr><td><b>${esc(t.nome)}</b></td><td>${t.n}</td><td>${esc(t.descricao)}</td>
        <td>${tiragensTipo(k) || '<span class="sub">usa as tiragens gerais</span>'}<div class="sub">${Object.keys(tb.tiragens_do_tipo[k]).length} tiragens servem a este tipo</div></td></tr>`).join('')}</table></div>
    <div class="duas">
      <div class="vidro painel"><h2>Converter uma carta</h2>
        <label>Carta</label><select id="cvCarta">${opCartas}</select>
        <label>Para o baralho</label><select id="cvDest">${opTipos}</select>
        <label>Método</label><select id="cvMet">${opMetodos}</select><p class="sub" id="cvAjuda"></p>
        <button class="btn" id="cvOk">Converter</button><div id="cvRes" class="topo"></div></div>
      <div class="vidro painel"><h2>Escolas de numeração e nome</h2>
        <p class="sub">Waite, Marselha e Thoth trocam nomes e números de alguns arcanos.</p>
        <div class="linha"><select id="esDe">${opEscolas}</select><span>→</span><select id="esPara">${opEscolas.replace('value="waite"', 'value="waite"').replace(/<option value="marselha">/, '<option value="marselha" selected>')}</select></div>
        <div id="esTab"></div></div>
    </div>
    <div class="vidro painel"><h2>Meus baralhos (D:\\TAROT): que tipo parece ser</h2>
      <p class="sub">O programa só conta as imagens e sugere o tipo. Quem confirma é você (Baralhos → ligar imagem → carta).</p>
      ${bar.existe ? `<table class="tab"><tr><th>Baralho</th><th>Imagens</th><th>Tipo provável</th></tr>${bar.baralhos.map(b => `<tr><td>${esc(b.nome)}</td><td>${b.imagens}</td>
        <td>${(b.tipo_sugerido || []).map(k => esc(tipos[k].nome)).join(' ou ') || '<span class="sub">não bate com nenhum tipo: confira (pode ter cartas extras ou ser de oráculo)</span>'}</td></tr>`).join('')}</table>` : '<p class="sub">A pasta D:\\TAROT não foi encontrada.</p>'}</div>`;
  const ajuda = () => { $('#cvAjuda').textContent = METODO_AJUDA[$('#cvMet').value]; };
  $('#cvMet').onchange = ajuda; ajuda();
  $('#cvOk').onclick = () => seguro(async () => {
    const r = await api('converter', {carta: $('#cvCarta').value, destino: $('#cvDest').value, metodo: $('#cvMet').value});
    $('#cvRes').innerHTML = `<p>${esc(r.explicacao)}</p>${r.resultado.length ? `<div class="linha">${r.resultado.map(id => `<span class="carta-mini">${svgCarta(id) ? `<span class="mini-svg">${svgCarta(id)}</span>` : ''}<b>${esc(nomeCarta(id))}</b></span>`).join('')}</div>` : '<p class="sub"><b>Sem correspondente neste baralho.</b></p>'}`;
  });
  const escola = () => seguro(async () => {
    const r = await api('escola_dif', {de: $('#esDe').value, para: $('#esPara').value});
    $('#esTab').innerHTML = r.diferencas.length ? `<table class="tab"><tr><th>${esc($('#esDe').value)}</th><th>${esc($('#esPara').value)}</th></tr>${r.diferencas.map(d =>
      `<tr><td>${esc(d.de.nome)} · ${esc(d.de.numero)}</td><td>${esc(d.para.nome)} · ${esc(d.para.numero)}</td></tr>`).join('')}</table>` : '<p class="sub">São a mesma escola: nada muda.</p>';
  });
  $('#esDe').onchange = $('#esPara').onchange = escola; escola();
};

// ------------------------------------------------------------------ Exercícios
const EXE = {q: null, t0: 0, tipo: '', pedido: ''};
APP.abrir.exercicios = async () => {
  if (!APP.ini) await carregarInicio();
  const tipos = (await api('ex_tipos')).tipos;
  $('#aba-exercicios').innerHTML = `
    <div class="duas">
      <div class="vidro painel"><h2>Exercício</h2>
        <p class="sub">Quatro opções, uma certa. O que você erra volta mais cedo (caixas de revisão). O acaso é 25%: o placar ao lado só diz que melhorou se o dado mostrar.</p>
        <label>Assunto</label><select id="exTipo"><option value="">Misturado</option>${Object.entries(tipos).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
        <div id="exQ" class="topo"></div></div>
      <div class="vidro painel"><h2>Placar e melhoramento</h2><div id="exPlacar"></div></div>
    </div>`;
  $('#exTipo').onchange = () => { EXE.tipo = $('#exTipo').value; proximoExercicio(); };
  if (EXE.pedido) { $('#exTipo').value = EXE.pedido; EXE.pedido = ''; }
  EXE.tipo = $('#exTipo').value;
  await Promise.all([proximoExercicio(), placarExercicios()]);
};

async function proximoExercicio() {
  await seguro(async () => {
    const q = await api('ex_proximo', {tipo: EXE.tipo || null});
    EXE.q = q; EXE.t0 = Date.now();
    $('#exQ').innerHTML = `<p class="sub">${esc(q.tipo_nome)}${q.caixa === null ? ' · item novo' : ' · caixa ' + q.caixa}</p><p class="grande-txt"><b>${esc(q.enunciado)}</b></p>
      <div class="opcoes">${q.opcoes.map((o, i) => `<button class="btn s opc-ex" data-i="${i}">${'ABCD'[i]}) ${esc(o)}</button>`).join('')}</div><div id="exRes"></div>`;
    $$('.opc-ex').forEach(b => b.onclick = () => responderExercicio(+b.dataset.i));
  });
}

async function responderExercicio(i) {
  await seguro(async () => {
    const ms = Date.now() - EXE.t0;
    $$('.opc-ex').forEach(b => b.disabled = true);
    const r = await api('ex_responder', {token: EXE.q.token, escolha: i, ms}); if (window.mostrarPontos) mostrarPontos(r.pontos);
    $$('.opc-ex').forEach(b => { if (+b.dataset.i === r.correta) b.classList.add('certa'); else if (+b.dataset.i === i) b.classList.add('errada'); });
    $('#exRes').innerHTML = `<p class="${r.acertou ? 'ok-txt' : 'erro-txt'}"><b>${r.acertou ? 'Acertou' : 'Errou'}</b> (${(ms / 1000).toFixed(1)} s)${r.gravado ? ' · caixa ' + r.caixa : ' · Visitante: nada é gravado'}.</p>
      <p>${esc(r.explicacao)}</p><button class="btn" id="exProx">Próxima</button>`;
    $('#exProx').onclick = () => { proximoExercicio(); };
    if (r.gravado) placarExercicios();
  });
}

async function placarExercicios() {
  await seguro(async () => {
    const p = await api('ex_placar');
    $('#exPlacar').innerHTML = `<p class="sub">${p.total} resposta(s) · ${p.itens_vistos} item(ns) vistos · caixas 0 a 4: ${p.caixas.join(' · ')}</p>
      <table class="tab"><tr><th>Assunto</th><th>n</th><th>Acertos</th><th>Contra o acaso</th><th>Tempo</th><th>Tendência</th></tr>
      ${p.por_tipo.map(x => `<tr><td>${esc(x.nome)}</td><td>${x.n}</td><td>${pct(x.taxa)}</td><td>${x.z === null ? '<span class="sub">poucos dados</span>' : (x.acima_do_acaso ? '<b>acima</b>' : 'no nível do acaso') + ' (z ' + x.z + ')'}</td>
        <td>${x.tempo_medio_s === null ? '—' : x.tempo_medio_s + ' s'}</td><td class="sub">${esc(x.tendencia)}</td></tr>`).join('')}</table>
      ${p.para_revisar.length ? `<h3>Para revisar</h3><p class="sub">${p.para_revisar.map(esc).join(' · ')}</p>` : ''}<p class="sub">${esc(p.aviso)}</p>`;
  });
}
