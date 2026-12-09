// TARÔ · Treino medido e Dado (telas 03, 04, 05, 08 e 15 do desenho). Claude, 20/11/2026.
// O alvo é sorteado e TRANCADO pelo servidor antes do play; a tela só vê a impressão. O palpite é selado antes de abrir o alvo.
// Cronômetro pelo relógio interno do navegador (performance.now, não muda se o relógio do Windows mudar); pausa sozinha após 4 min parado.
'use strict';
const TRE = {b: null, estado: 'parado', inicio: 0, acum: 0, pausas: 0, pausaIni: 0, cartas: [], palpite: '', conf: 0, ultimoMov: performance.now(), rev: null};
const NOMES_OP = {sim: 'SIM', nao: 'NÃO', paus: 'Paus', copas: 'Copas', espadas: 'Espadas', ouros: 'Ouros',
  circulo: '◯ círculo', cruz: '✚ cruz', ondas: '≋ ondas', quadrado: '□ quadrado', estrela: '☆ estrela', triangulo: '△ triângulo'};   // Zener e Zener 2.0
// 02/12 (feedback do doug): símbolos de Zener desenhados como carta, dado em 3D com os 6 lados visíveis e campo da resposta correta.
const ZENER_SVG = {
  circulo: '<circle cx="50" cy="50" r="26"/>',
  cruz: '<path d="M50 20V80M20 50H80"/>',
  ondas: '<path d="M18 38q8-10 16 0t16 0 16 0 16 0M18 52q8-10 16 0t16 0 16 0 16 0M18 66q8-10 16 0t16 0 16 0 16 0"/>',
  quadrado: '<rect x="24" y="24" width="52" height="52"/>',
  estrela: '<path d="M50 18l9 22 24 2-18 15 6 24-21-13-21 13 6-24-18-15 24-2z"/>',
  triangulo: '<path d="M50 20L80 76H20z"/>'};
const ehZener = t => t === 'zener' || t === 'zener2';
function cartaZener(sim, extra = '') {
  return `<span class="zener-carta ${extra}"><svg viewBox="0 0 100 100" aria-label="${esc(sim)}"><g fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">${ZENER_SVG[sim] || ''}</g></svg></span>`;
}
const PIPS = {1: [5], 2: [1, 9], 3: [1, 5, 9], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9]};
const faceDado = n => `<div class="face-d f${n}">${Array.from({length: 9}, (_, k) => `<i${PIPS[n].includes(k + 1) ? ' class="p"' : ''}></i>`).join('')}</div>`;
// cubo 3D: girando mostra os 6 lados; com "mostrar" ele para com aquele número de frente
function dado3d(mostrar = 0) {
  return `<div class="cena-dado"><div class="dado3d${mostrar ? ' para-' + mostrar : ' girando'}">${[1, 2, 3, 4, 5, 6].map(faceDado).join('')}</div></div>`;
}
const planoDado = () => `<div class="plano-dado" title="Os 6 lados do dado">${[1, 2, 3, 4, 5, 6].map(n => `<div class="pl pl${n}">${faceDado(n)}</div>`).join('')}</div>`;
const nomeOp = o => NOMES_OP[o] || (/^\d$/.test(o) ? o : nomeCarta(o));

APP.abrir.treino = () => abrirTreino(false);
APP.abrir.dado = () => abrirTreino(true);
const alvoTreino = dado => $(dado ? '#aba-dado' : '#aba-treino');

async function abrirTreino(dado) {
  const r = await api('bloco');
  TRE.b = r.bloco; TRE.dado = dado;
  const caixa = alvoTreino(dado);
  if (APP.perfil === 'visitante') { caixa.innerHTML = '<div class="vidro painel"><p class="vazio">Visitante não treina (nada seria gravado). Troque o perfil no Início.</p></div>'; return; }
  if (TRE.b && (TRE.b.tipo === 'dado') !== dado) {
    caixa.innerHTML = `<div class="vidro painel"><p class="vazio">Há um bloco de <b>${esc(TRE.b.tipo_nome)}</b> aberto. Termine-o na aba ${TRE.b.tipo === 'dado' ? 'Dado' : 'Treino'} antes.</p>
      <div class="linha" style="justify-content:center"><button class="btn" onclick="abrirAba('${TRE.b.tipo === 'dado' ? 'dado' : 'treino'}')">Ir para o bloco aberto</button></div></div>`;
    return;
  }
  if (!TRE.b) return telaContrato(caixa, dado);
  if (TRE.b.estado === 'completo_aguardando_cansaco' || TRE.b.proxima === null) return telaFim(caixa);
  telaTentativa(caixa);
}

// ------------------------------------------------------------------ contrato do bloco (travado antes do play)
function telaContrato(caixa, dado) {
  const tipos = APP.ini.tipos;
  let tipo = dado ? 'dado' : 'sim_nao', cans = '';
  caixa.innerHTML = `<div class="duas"><div class="vidro painel form">
      <h2>${dado ? 'Treino com dado virtual' : 'Treino medido'}</h2>
      ${dado ? '<p class="sub">O programa rola o dado e esconde o número debaixo do copo <b>antes</b> do seu palpite. Acaso: 1 em 6. Isto não é loteria.</p>' : `
      <label>Tipo de pergunta (não muda no meio do bloco)</label>
      <div class="escolhas uma">${Object.entries(tipos).filter(([k]) => k !== 'dado').map(([k, t]) => `<button class="escolha${k === tipo ? ' on' : ''}" data-tipo="${k}">${esc(t.nome)} <span class="sub">acaso ${t.acaso >= 0.1 ? pct(t.acaso) : '1 em ' + Math.round(1 / t.acaso)}</span></button>`).join('')}</div>`}
      <label>Tamanho do bloco</label><input id="tTam" type="number" min="5" max="100" value="${dado ? 30 : 20}">
      <label>Como você está agora? (cansaço declarado antes)</label>
      <div class="linha">${APP.ini.cansaco.map(c => `<button class="opc" data-c="${c}">${c}</button>`).join('')}</div>
      <label>Hipótese anotada antes (opcional; só vale conferida em blocos novos)</label><input id="tHip" maxlength="300" placeholder='ex.: "com pulso claro primeiro eu acerto mais o SIM"'>
      <button class="btn grande" id="tComeca">Travar o contrato e começar</button>
    </div><div class="vidro painel texto"><h2>Como funciona</h2><ol>
      <li>O programa sorteia todos os alvos e <b>tranca</b> cada um com uma impressão (código) que aparece antes do palpite.</li>
      <li>${dado ? 'Você tira as cartas que quiser para sentir o número' : 'Você tira as cartas do seu baralho e marca o pulso de cada uma'}, e o cronômetro mede o tempo.</li>
      <li>Você sela o palpite com a confiança (1 a 5). Só depois o alvo abre, e a impressão confere que ele não mudou.</li>
      <li>O contrato não muda no meio. Parar antes deixa o bloco <b>incompleto</b>, e ele aparece separado.</li>
      <li>O placar é sempre comparado com quem só chuta (o acaso).</li></ol></div></div>`;
  $$('[data-tipo]').forEach(b => b.onclick = () => { tipo = b.dataset.tipo; $$('[data-tipo]').forEach(x => x.classList.toggle('on', x === b)); });
  $$('[data-c]').forEach(b => b.onclick = () => { cans = b.dataset.c; $$('[data-c]').forEach(x => x.classList.toggle('on', x === b)); });
  $('#tComeca').onclick = () => seguro(async () => {
    if (!cans) throw new Error('Diga como você está agora.');
    TRE.b = await api('iniciar_bloco', {dados: {tipo, tamanho: +$('#tTam').value, cansaco: cans, hipotese: $('#tHip').value}});
    zerarTentativa(); telaTentativa(caixa);
  });
}
function zerarTentativa() { Object.assign(TRE, {estado: 'parado', inicio: 0, acum: 0, pausas: 0, pausaIni: 0, cartas: [], palpite: '', conf: 0, rev: null}); }
function tempoAtivo() { return TRE.acum + (TRE.estado === 'rodando' ? (performance.now() - TRE.inicio) / 1000 : 0); }
function fmt(s) { const m = Math.floor(s / 60), x = Math.floor(s % 60); return `${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}`; }

// ------------------------------------------------------------------ tentativa (alvo trancado)
function telaTentativa(caixa) {
  const b = TRE.b, n = b.proxima, t = b.tentativas[n - 1];
  const op = b.opcoes;
  let palpiteHtml;
  if (b.tipo === 'zener_multi_total') {
    const campos=['Símbolo','Número','Água','Cor','Fruta/doce','Forma'];
    palpiteHtml=campos.map((nome,i)=>`<label>${nome}<select data-zdim="${i}"><option value="">Escolha...</option>${[...new Set(op.map(x=>x.split('|')[i]))].map(o=>`<option>${esc(o)}</option>`).join('')}</select></label>`).join('');
  } else if (b.tipo === 'arcano' || b.tipo === 'carta' || b.tipo === 'dezena' || b.tipo === 'zener_multi_dupla') {
    palpiteHtml = `<select id="tSel"><option value="">escolha…</option>${op.map(o => `<option value="${o}">${esc(nomeOp(o))}</option>`).join('')}</select>`;
  } else {
    palpiteHtml = `<div class="palpites${op.length > 2 ? ' muitos' : ''}">${op.map((o, k) => `<button class="palp${b.tipo === 'dado' ? ' face' : ''}${ehZener(b.tipo) ? ' zener' : ''}" data-o="${o}">${b.tipo === 'dado' ? faceDado(+o) + '<small>' + o + ' · tecla ' + o + '</small>' : ehZener(b.tipo) ? cartaZener(o) + '<small>' + esc(nomeOp(o).slice(2)) + ' · tecla ' + (k + 1) + '</small>' : esc(nomeOp(o))}${b.tipo === 'sim_nao' ? `<small>tecla ${k ? 'N' : 'S'}</small>` : ''}</button>`).join('')}</div>`
      + (b.tipo === 'dado' ? planoDado() : '');
  }
  caixa.innerHTML = `<div class="tres-t">
    <div class="vidro painel"><h3>Contrato do bloco · travado</h3>
      <p><b>${esc(b.tipo_nome)}</b> · ${b.tamanho} tentativas${b.contrato.equilibrado ? ' · alvos equilibrados' : ''}</p>
      <p>Acaso: <b>${pct(b.acaso)}</b> (chutar sempre dá isso em média)</p>
      <p class="sub">Cansaço declarado antes: ${esc(b.cansaco_antes)} · ${esc(b.contrato.motor)} · banco ${esc(b.contrato.banco)}</p>
      ${b.hipotese ? `<p class="aviso">Hipótese: "${esc(b.hipotese)}". Será conferida só com blocos novos.</p>` : ''}
      <h3>Bloco ${esc(b.id)} · ${b.feitas} feitas</h3>
      <div class="mapa">${b.tentativas.map(x => `<span class="q${x.selado ? (x.acertou ? ' ok' : ' erro') : ''}${x.n === n ? ' agora' : ''}">${x.n}</span>`).join('')}</div>
      <button class="btn s" id="tParar">■ Parar o bloco (fica incompleto)</button>
    </div>
    <div class="vidro painel centro">
      <h2>Tentativa ${n} de ${b.tamanho}</h2>
      <p class="sub">Alvo escondido pelo programa: você nunca viu esta resposta.</p>
      <div class="trancado${b.tipo === 'dado' ? ' com-dado' : ''}">${b.tipo === 'dado' ? dado3d() + '<div class="copo-v2" title="o número está debaixo do copo">🔒 o número está debaixo do copo</div>' : ehZener(b.tipo) ? '<span class="zener-carta verso">?</span>' : APP.ini.verso}${b.tipo === 'dado' ? '' : '<span class="cadeado">🔒</span>'}</div>
      <p class="sub">Alvo trancado às ${esc(t.trancado.slice(11))} · impressão <span class="semente">${esc(t.impressao)}</span><br>só abre depois que o palpite for selado</p>
      <div id="tCartas" class="cartas-t"></div>
      <div class="linha digitar"><input id="tDig" placeholder="carta que saiu (opcional): 10 co, 18…" autocomplete="off">
        <select id="tPulso"><option value="">sem pulso</option>${APP.ini.pulsos.map(p => `<option value="${esc(p.id)}">${esc(p.letra)} · ${esc(p.nome)}</option>`).join('')}</select>
        <label class="caixinha"><input type="checkbox" id="tInv"> invertida</label></div>
      <div id="tSug" class="sugestoes"></div>
      <div class="cronometro"><span id="tRelogio" class="relogio">00:00</span>
        <button class="redondo play" id="tPlay" title="Play">▶</button><button class="redondo" id="tPausa" title="Pausa">❚❚</button>
        <span class="sub" id="tEstado">aperte play quando começar a tirar</span></div>
    </div>
    <div class="vidro painel"><h3>Seu palpite</h3>
      ${palpiteHtml}
      <label>Confiança no palpite</label><div class="linha">${[1, 2, 3, 4, 5].map(k => `<button class="opc" data-conf="${k}">${k}</button>`).join('')}</div>
      <label>Nota rápida (fica selada junto)</label><textarea id="tNota" maxlength="300"></textarea>
      <button class="btn grande ouro" id="tSelar">🔒 Selar palpite e revelar</button>
      <p class="sub">Depois de selado, não dá para trocar. Corrigir um clique errado só antes de selar.</p>
    </div></div>`;
  desenharCartasT();
  $$('.palp').forEach(x => x.onclick = () => { TRE.palpite = x.dataset.o; $$('.palp').forEach(y => y.classList.toggle('on', y === x)); });
  $$('[data-zdim]').forEach(x=>x.onchange=()=>{const v=$$('[data-zdim]').map(y=>y.value);TRE.palpite=v.every(Boolean)?v.join('|'):'';});
  if ($('#tSel')) $('#tSel').onchange = () => TRE.palpite = $('#tSel').value;
  $$('[data-conf]').forEach(x => x.onclick = () => { TRE.conf = +x.dataset.conf; $$('[data-conf]').forEach(y => y.classList.toggle('on', y === x)); });
  $('#tPlay').onclick = play; $('#tPausa').onclick = pausa;
  $('#tParar').onclick = () => telaFim(caixa, true);
  $('#tSelar').onclick = () => selarTentativa(caixa);
  const dig = $('#tDig');
  dig.oninput = () => {
    const s = sugestoes(dig.value);
    $('#tSug').innerHTML = s.map((c, k) => `<div class="sug${k === 0 ? ' on' : ''}" data-id="${c.id}">${esc(c.nome)}</div>`).join('');
    $$('#tSug .sug').forEach(x => x.onclick = () => addCartaT(x.dataset.id));
  };
  dig.onkeydown = e => { if (e.key === 'Enter') { const s = sugestoes(dig.value); if (s.length) addCartaT(s[0].id); } if (e.key === 'Tab') { e.preventDefault(); $('#tInv').checked = !$('#tInv').checked; } };
}
function addCartaT(id) {
  if (TRE.estado === 'parado') play();
  if (TRE.cartas.some(c => c.id === id)) return avisar('Essa carta já foi marcada nesta tentativa.', true);
  TRE.cartas.push({id, invertida: $('#tInv').checked, pulso: $('#tPulso').value, intensidade: $('#tPulso').value === 'vermelho' ? 3 : 0, t: +tempoAtivo().toFixed(1)});
  $('#tDig').value = ''; $('#tSug').innerHTML = ''; $('#tInv').checked = false;
  desenharCartasT();
}
function desenharCartasT() {
  const el = $('#tCartas'); if (!el) return;
  el.innerHTML = TRE.cartas.map((c, i) => {
    const p = APP.ini.pulsos.find(x => x.id === c.pulso);
    return `<div class="ct"><span class="n">${i + 1}</span>${p ? `<span class="pulso p-${esc(p.id)}">${esc(p.letra)}</span>` : ''}<div class="${c.invertida ? 'inv' : ''}">${svgCarta(c.id)}</div><small>${esc(nomeCarta(c.id))} · ${fmt(c.t)}</small></div>`;
  }).join('');
}
function play() {
  if (TRE.estado === 'rodando') return;
  if (TRE.estado === 'pausado') TRE.pausas += (performance.now() - TRE.pausaIni) / 1000;
  TRE.estado = 'rodando'; TRE.inicio = performance.now(); TRE.ultimoMov = performance.now();
  if ($('#tEstado')) $('#tEstado').textContent = 'contando';
}
function pausa(sozinha = false) {
  if (TRE.estado !== 'rodando') return;
  TRE.acum = tempoAtivo(); TRE.estado = 'pausado'; TRE.pausaIni = performance.now();
  if ($('#tEstado')) $('#tEstado').textContent = sozinha === true ? 'pausou sozinho: 4 min sem mexer (fora da conta)' : 'pausado (fora da conta)';
}
setInterval(() => {
  const r = $('#tRelogio');
  if (r) r.textContent = fmt(tempoAtivo());
  if (TRE.estado === 'rodando' && performance.now() - TRE.ultimoMov > 4 * 60 * 1000) pausa(true);
}, 250);
['pointermove', 'keydown', 'pointerdown'].forEach(ev => document.addEventListener(ev, () => { TRE.ultimoMov = performance.now(); }, {passive: true}));
document.addEventListener('keydown', e => {
  if (!['treino', 'dado'].includes(APP.aba) || ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName) || !TRE.b || TRE.rev) return;
  const k = e.key.toLowerCase();
  if (TRE.b.tipo === 'sim_nao' && (k === 's' || k === 'n')) $(`.palp[data-o="${k === 's' ? 'sim' : 'nao'}"]`)?.click();
  if (TRE.b.tipo === 'dado' && /^[1-6]$/.test(k)) $(`.palp[data-o="${k}"]`)?.click();
  if (ehZener(TRE.b.tipo) && /^[1-6]$/.test(k)) $$('.palp')[+k - 1]?.click();
});

async function sha16(txt) {
  if(!globalThis.crypto?.subtle)return taroSha256(txt).slice(0,16).toUpperCase();
  const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(txt));
  return [...new Uint8Array(h)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 16).toUpperCase();
}
async function selarTentativa(caixa) {
  await seguro(async () => {
    if (!TRE.palpite) throw new Error('Escolha o palpite.');
    if (!TRE.conf) throw new Error('Escolha a confiança (1 a 5).');
    if (TRE.estado === 'parado') throw new Error('Aperte play quando começar (o tempo faz parte do treino).');
    if (TRE.estado === 'pausado') TRE.pausas += (performance.now() - TRE.pausaIni) / 1000;
    const tempo = tempoAtivo();
    TRE.estado = 'parado';
    const r = await api('selar', {dados: {n: TRE.b.proxima, palpite: TRE.palpite, confianca: TRE.conf, nota: $('#tNota').value, tempo_s: tempo, pausas_s: TRE.pausas, cartas: TRE.cartas}});
    TRE.rev = r; TRE.b = r.bloco;
    telaRevelacao(caixa, r);
    if (window.mostrarPontos) mostrarPontos(r.pontos);
  });
}

// ------------------------------------------------------------------ revelação
async function telaRevelacao(caixa, r) {
  const t = r.tentativa, b = TRE.b;
  const conf = await sha16(`${b.id}|${t.n}|${t.alvo}|${t.sal}`);
  const ok = conf === t.impressao;
  caixa.innerHTML = `<div class="vidro painel revelacao">
    <h2>Tentativa ${t.n} · ${t.acertou ? 'acertou' : 'errou'}</h2>
    <div class="campo-correta ${t.acertou ? 'ok' : 'erro'}"><span>Resposta correta</span><b>${esc(nomeOp(t.alvo))}</b>${t.acertou ? '<em>✓ você acertou</em>' : `<em>você disse ${esc(nomeOp(t.palpite))}</em>`}</div>
    <div class="lado"><div class="caixa-rev"><span class="sub">Seu palpite (selado ${esc(t.selado.slice(11))})</span>${figuraOp(b.tipo, t.palpite)}<b>${esc(nomeOp(t.palpite))}</b><span class="sub">confiança ${t.confianca}</span></div>
      <div class="caixa-rev ${t.acertou ? 'ok' : 'erro'}"><span class="sub">Alvo (trancado ${esc(t.trancado.slice(11))})</span>${b.tipo === 'dado' ? dado3d(+t.alvo) : figuraOp(b.tipo, t.alvo)}<b>${esc(nomeOp(t.alvo))}</b>${b.tipo === 'arcano' || b.tipo === 'carta' ? `<div class="mini">${svgCarta(t.alvo)}</div>` : ''}</div></div>
    <p>Prova da ordem: impressão mostrada antes <span class="semente">${esc(t.impressao)}</span>, conferida agora <span class="semente">${conf}</span> → <b class="${ok ? 'txt-ok' : 'txt-erro'}">${ok ? 'confere: o alvo não mudou' : 'NÃO CONFERE'}</b>.</p>
    <p class="aviso">Uma tentativa sozinha não prova nada: o acaso aqui é ${pct(r.acaso)}. Tempo até selar: ${fmt(t.tempo_s)}${t.pausas_s ? ` (pausas fora da conta: ${fmt(t.pausas_s)})` : ''}.</p>
    <p class="sub">No grafo do motor de treino: 1 episódio, e o peso muda só pela diferença ao acaso (nota ${(0.5 + ((t.acertou ? 1 : 0) - r.acaso) / 2).toFixed(2)}).</p>
    <label>Depois de ver a resposta (revisão; fica marcada e fora da conta)</label><textarea id="rRev" maxlength="300"></textarea>
    <div class="linha">${b.proxima ? `<button class="btn" id="rProx">Próxima · tentativa ${b.proxima}</button><button class="btn s" id="rEnc">Encerrar bloco aqui</button>` : '<button class="btn" id="rFim">Ver o fim do bloco</button>'}</div></div>`;
  const rev = async () => { const x = $('#rRev').value.trim(); if (x) await api('revisar', {n: t.n, texto: x}); };
  if ($('#rProx')) $('#rProx').onclick = () => seguro(async () => { await rev(); zerarTentativa(); telaTentativa(caixa); });
  if ($('#rEnc')) $('#rEnc').onclick = () => seguro(async () => { await rev(); zerarTentativa(); telaFim(caixa, true); });
  if ($('#rFim')) $('#rFim').onclick = () => seguro(async () => { await rev(); zerarTentativa(); telaFim(caixa); });
}

function figuraOp(tipo, o) {
  if (ehZener(tipo)) return cartaZener(o, 'grande');
  if (tipo === 'dado') return `<div class="dado-plano-1">${faceDado(+o)}</div>`;
  return '';
}

// ------------------------------------------------------------------ fim do bloco
function telaFim(caixa, incompleto = false) {
  const b = TRE.b;
  caixa.innerHTML = `<div class="vidro painel centro"><h2>${incompleto && b.proxima ? 'Encerrar o bloco antes do fim' : 'Fim do bloco'}</h2>
    ${incompleto && b.proxima ? `<p class="aviso">Faltam ${b.tamanho - b.feitas} tentativas. O bloco fica <b>incompleto</b> e aparece separado na precisão. Nenhuma tentativa já selada é anulada.</p>` : ''}
    <p>Como você está agora? (declaração de cansaço do fim)</p>
    <div class="linha" style="justify-content:center">${APP.ini.cansaco.map(c => `<button class="opc" data-cf="${c}">${c}</button>`).join('')}</div>
    <div class="linha" style="justify-content:center"><button class="btn s" id="fVoltar">${b.proxima ? 'Voltar e continuar' : ''}</button></div></div>`;
  if (!b.proxima) $('#fVoltar').remove(); else $('#fVoltar').onclick = () => telaTentativa(caixa);
  $$('[data-cf]').forEach(x => x.onclick = () => seguro(async () => {
    const r = await api('fechar_bloco', {cansaco: x.dataset.cf});
    TRE.b = null; mostrarResultado(caixa, r); carregarInicio();
    if (window.mostrarPontos) mostrarPontos(r.pontos);
  }));
}
function mostrarResultado(caixa, r) {
  const max = Math.max(1, ...r.tempos);
  const cansadoDesde = r.lentidao !== null && r.lentidao > 0.2 ? Math.floor(r.tempos.length * 0.6) : -1;
  caixa.innerHTML = `<div class="vidro painel">
    <div class="linha entre"><h2>Resultado · ${esc(r.tipo_nome)} · bloco ${esc(r.id)}</h2><span class="tag">${r.estado === 'completo' ? 'completo' : 'incompleto'}</span></div>
    <div class="placar"><b>${r.acertos}</b>/<span>${r.feitas}</span></div>
    <p>Quem só chuta faz em média <b>${r.esperado}</b>; 95% dos chutes ficam entre <b>${r.faixa95[0]}</b> e <b>${r.faixa95[1]}</b>.</p>
    <p class="resp ${r.acertos > r.faixa95[1] ? 'sim' : 'talvez'}">${esc(r.frase)}</p>
    <p class="sub">Chance de acertar ${r.acertos} ou mais só chutando: ${(r.p_valor * 100).toFixed(1)}%. Cansaço: antes ${esc(r.cansaco_antes)}, no fim ${esc(r.cansaco_fim)}.${r.lentidao !== null ? ` As últimas 5 foram ${pct(Math.abs(r.lentidao))} ${r.lentidao >= 0 ? 'mais lentas' : 'mais rápidas'} que as primeiras 5.` : ''}</p>
    ${r.hipotese ? `<p class="aviso">Hipótese anotada antes: "${esc(r.hipotese)}". Um bloco só não confirma: confira em blocos novos.</p>` : ''}
    ${r.ic95_observado?`<p>Intervalo de Wilson (95%, referência binomial): ${pct(r.ic95_observado[0])} a ${pct(r.ic95_observado[1])}.</p>`:''}<p class="sub">Em blocos balanceados ou com escolhas dependentes, a referência binomial é aproximada; não é evidência paranormal.</p><h3>Tempo até selar, tentativa a tentativa</h3>
    <div class="barras">${r.tempos.map((t, i) => `<span class="${i >= cansadoDesde && cansadoDesde >= 0 ? 'cansado' : ''} ${r.tentativas[i].acertou ? 'ok' : ''}" style="height:${Math.max(4, t / max * 100)}%" title="#${i + 1}: ${fmt(t)}"></span>`).join('')}</div>
    <table><tr><th>#</th><th>Palpite</th><th>Alvo</th><th>Confiança</th><th>Tempo</th><th>Impressão</th></tr>
      ${r.tentativas.map(t => `<tr><td>${t.n}</td><td>${esc(nomeOp(t.palpite))}</td><td class="${t.acertou ? 'txt-ok' : ''}">${esc(nomeOp(t.alvo))}</td><td>${t.confianca}</td><td>${fmt(t.tempo_s)}</td><td class="semente">${t.impressao}</td></tr>`).join('')}</table>
    <div class="linha"><button class="btn" onclick="abrirAba('precisao')">Ver precisão</button><button class="btn s" onclick="abrirAba('${r.tipo === 'dado' ? 'dado' : 'treino'}')">Novo bloco</button><button class="btn s" onclick="abrirAba('inicio')">Voltar ao início</button></div></div>`;
}
