// TARÔ · Mesa livre V2 (feedback do doug, 02/12/2026). Claude.
// Mesa escura e livre: as cartas do baralho físico entram digitando ('10 co', '18', 'lua') ou puxando do monte, e se arrastam de verdade
// (mouse, caneta ou dedo). Cada carta mostra nome ou número, etiquetas, figurinha animada e brilho branco ou escuro; o traçado liga as
// cartas na ordem em que saíram. "Ler a mesa" faz a mesa subir e aparecem a leitura carta por carta e o resumo final.
// Atalhos (fora de campo de texto): D digitar · M mover (setas) · G girar · I inverter · T/− tamanho · B brilho · E etiqueta · F figurinha
// A anotar · R rótulo · O traçado · L ler a mesa · Z desfazer · Delete tirar · 1-4 pulso · Tab próxima carta. Qualquer número ou letra
// que não seja atalho, com nenhuma carta escolhida, começa a digitação direto no campo.
'use strict';
const MESA = {m: null, sel: -1, hist: [], t0: performance.now(), mover: false, subiu: false, leitura: null, passo: 0, z: 10};
const NAIPE_CURTO = {pa: 'paus', co: 'copas', es: 'espadas', ou: 'ouros'};
const SIMBOLO_NAIPE = {maiores: '✦', paus: '♣', copas: '♥', espadas: '♠', ouros: '♦'};
const FIGURINHAS = {estrelas: '✨', fogo: '🔥', coracao: '💗', raio: '⚡', lua: '🌙', olho: '👁', alerta: '❗', duvida: '❓', chave: '🗝', flor: '🌸'};
const PASSO_MOVER = 12, PASSO_MOVER_GRANDE = 48;

APP.abrir.mesa = async (assumir = false) => {
  MESA.m = await api('mesa', {assumir});
  MESA.imagens = MESA.m.imagens || {};
  MESA.trava = MESA.m.trava;
  MESA.m.rotulo = MESA.m.rotulo || 'nome';
  if (MESA.m.tracado === undefined) MESA.m.tracado = true;
  if (APP.mesaTreino) { MESA.m.treino = true; APP.mesaTreino = false; }
  if (APP.perguntaInicial) { MESA.m.pergunta = APP.perguntaInicial; APP.perguntaInicial = ''; mudou(true); return; }   // 06/12: a pergunta nova da abertura vale mais que a antiga guardada na mesa
  desenharMesa();
};
setInterval(() => { if (APP.aba === 'mesa' && MESA.m && MESA.trava?.minha) api('mesa').then(r => { MESA.trava = r.trava; }).catch(() => {}); }, 4 * 60 * 1000);
window.addEventListener('beforeunload', () => { if(window.TARO_WEB)return; try { fetch('/api/taro', {method: 'POST', keepalive: true, headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({acao: 'soltar_trava', perfil: APP.perfil, sessao: APP.sessao})}); } catch (e) { /* janela fechando */ } });

function urlImg(u) { const x=u.split('/').map((p, i) => i < 2 ? p : encodeURIComponent(p)).join('/'); return window.TARO_WEB?TaroWeb.media(x):x; }
function imgOuSvg(id) {
  const u = MESA.imagens && MESA.imagens[id];
  return u ? imagemLeitura({foto_acervo:u,svg:svgCarta(id),nome:nomeCarta(id)}) : svgCarta(id);
}
function htmlTrava() {
  const t = MESA.trava;
  if (!t || t.minha) return '';
  return `<div class="aviso trava">O baralho físico está em uso por outra janela (${esc(t.programa)}, perfil ${esc(t.perfil)}, desde ${esc((t.desde || '').slice(11, 16))}).
    As chances "sem repor" desta mesa podem estar erradas. <button class="btn s peq" id="mAssumir">Assumir o baralho aqui</button></div>`;
}

function sugestoes(txt) {
  const q = semAcento(String(txt || '').trim()).replace(/\s+de\s+/g, ' ');
  if (!q) return [];
  const m = q.match(/^(\d{1,2}|as|a|valete|v|cavaleiro|c|rainha|r|rei|k)\s*(pa|co|es|ou)/);
  let lista;
  if (m) {
    const postos = {as: 1, a: 1, valete: 11, v: 11, cavaleiro: 12, c: 12, rainha: 13, r: 13, rei: 14, k: 14};
    const val = postos[m[1]] || +m[1];
    lista = APP.cartas.filter(c => c.naipe === NAIPE_CURTO[m[2]] && c.id.endsWith('_' + String(val).padStart(2, '0')));
  } else if (/^\d{1,2}$/.test(q) || /^[ivxl]+$/.test(q)) {
    lista = APP.cartas.filter(c => c.naipe === 'maiores' && (c.id === 'm' + q.padStart(2, '0') || semAcento(String(c.numero)) === q));
  } else {
    lista = APP.cartas.filter(c => semAcento(c.nome).includes(q));
  }
  return lista.slice(0, 6);
}

// ------------------------------------------------------------------ desenho
const FERRAMENTAS = [
  ['digitar', '⌨', 'Digitar', 'D'], ['mover', '✥', 'Mover', 'M'], ['girar', '↻', 'Girar', 'G'], ['diagonal', '⤢', 'Diagonal', ''],
  ['inverter', '⇅', 'Inverter', 'I'], ['maior', '＋', 'Maior', 'T'], ['menor', '－', 'Menor', '−'], ['brilho', '☀', 'Brilho', 'B'],
  ['etiqueta', '🏷', 'Etiqueta', 'E'], ['figurinha', '✨', 'Figurinha', 'F'], ['anotar', '✎', 'Anotar', 'A'], ['rotulo', 'Aa', 'Rótulo', 'R'],
  ['tracado', '〰', 'Traçado', 'O'], ['tirar', '✕', 'Tirar', 'Del'], ['refazer','↪','Refazer',''], ['desfazer', '↶', 'Desfazer', 'Z']];

function desenharMesa() {
  const m = MESA.m, pulsos = APP.ini.pulsos, sel = m.cartas[MESA.sel], vis = APP.perfil === 'visitante';
  $('#aba-mesa').innerHTML = `<div class="mesa2${MESA.subiu ? ' subiu' : ''}">
   ${htmlTrava()}
   <div class="mesa2-topo"><p class="sub">Baralho visual: <b>${esc(m.baralho_titulo||'Tarô padrão')}</b> · <button class="btn s peq" id="mEscolherAcervo">Trocar baralho</button></p>
     <div class="mesa2-pergunta"><span class="ouro-txt">✦ Pergunta</span><input id="mPergunta" maxlength="300" value="${esc(m.pergunta)}" placeholder="escreva a sua pergunta">
       <button class="btn s peq" id="mAcervo">acervo</button></div>
     <div class="linha sub"><button class="btn s" id="mTirGaleria">▦ Formatos de tiragem</button><select id="mTir"><option value="">livre (sem posições)</option>${Object.entries(TODAS_TIRAGENS()).filter(([k]) => k !== 'do_dia')
       .map(([k, t]) => `<option value="${k}"${k === m.tiragem ? ' selected' : ''}>${esc(t.nome)}</option>`).join('')}</select>
       <label class="caixinha" title="Marcado: esta tiragem é treino; escreva a resposta correta para a análise"><input type="checkbox" id="mTreino"${m.treino ? ' checked' : ''}> treino</label>
       ${m.treino ? `<span>Resposta correta: <input id="mCorreta" maxlength="120" value="${esc(m.correta || '')}" placeholder="número ou resposta que você já sabe" style="min-width:12rem"></span>` : ''}
       <button class="btn ouro" id="mLer" title="L: a mesa sobe e a leitura aparece">${MESA.subiu ? '▼ Descer a mesa' : '▲ Ler a mesa (L)'}</button></div>
   </div>
   <div class="barra-ferr" role="toolbar">${FERRAMENTAS.map(([f, ic, nome, k]) => `<button class="ferr2${(f === 'mover' && MESA.mover) || (f === 'tracado' && m.tracado) ? ' on' : ''}" data-f="${f}" title="${nome}${k ? ' (' + k + ')' : ''}">
     <span>${ic}</span><small>${nome}${k ? ' <kbd>' + k + '</kbd>' : ''}</small></button>`).join('')}</div>
   <div class="linha digitar"><button class="btn ouro" id="mVoz">🎙 Modo falado</button><input id="mDig" placeholder="digite a carta: 10 co, as pa, 18, lua…  (D)" autocomplete="off">
     <label class="caixinha"><input type="checkbox" id="mInv"> invertida (Tab)</label>
     <span class="sub" id="mModo">${MESA.mover ? 'Modo mover: setas mexem a carta escolhida (Shift = passo grande). M sai.' : ''}</span></div>
   <div id="mSug" class="sugestoes"></div>
   <div id="feltro" class="feltro2${MESA.mover ? ' movendo' : ''}">
     <svg class="tracado" id="mTracado"></svg>
     <div class="monte" id="mMonte" title="Puxe uma carta do monte para a mesa (ou clique)">${APP.ini.verso}${APP.ini.verso}${APP.ini.verso}<span>monte</span></div>
     ${m.tiragem?TaroLayout.slots(m):''}${m.cartas.map((c, i) => cartaNaMesa(c, i)).join('')}
     ${m.cartas.length || m.tiragem ? '' : '<p class="vazio dica">Digite a carta que saiu (ex.: <b>10 co</b> = Dez de Copas, <b>18</b> = A Lua, <b>rainha es</b>) e aperte Enter,<br>ou puxe uma carta do monte para onde quiser.</p>'}
   </div>
   <div class="mesa2-lado">
     <div class="vidro painel" id="mFicha">${sel ? fichaMesa(sel) : '<p class="sub">Clique numa carta da mesa para ver os sentidos e marcar o pulso.</p><button class="btn ouro grande" id="mProcessarVazio">Processar resposta da mesa</button>'}</div>
     <div class="vidro painel"><h3>Pulsos</h3>${pulsos.map((p, k) => `<div class="leg"><span class="pulso p-${esc(p.id)}">${esc(p.letra)}</span> <b>${esc(p.nome)}</b> · ${esc(p.sentido)} <span class="sub">(tecla ${k + 1})</span></div>`).join('')}</div>
     <div class="vidro painel" id="mChances">${htmlChances()}</div>
     <div class="vidro painel"><h3>Guardar esta leitura</h3>
       ${vis ? '<p class="aviso">Visitante: nada é gravado.</p>' : `<p class="sub">Se a resposta puder ser conferida depois, sele: a leitura fica trancada e entra na Agenda.</p>
       <div class="linha"><button class="btn s" id="mDiario">Salvar no diário</button><button class="btn" id="mSelar">Selar e conferir em data</button></div>`}
       <button class="btn s" id="mLimpa" title="As cartas continuam contadas como fora do baralho até você marcar Embaralhei">Limpar a mesa</button></div>
   </div>
   <div id="mLeitura" class="mesa2-leitura">${MESA.subiu ? htmlLeitura() : ''}</div>
  </div>`;
  ligarMesa();
  requestAnimationFrame(desenharTracado);
}
function htmlChances() {
  const ch = MESA.m.chances;
  return `<h3>Baralho físico · sem repor</h3>
       <div class="linha entre"><span>${ch.fora} fora</span><b>${ch.restam} restam</b></div>
       <div class="linha entre"><span>Próxima ser arcano maior (${ch.maiores_restam} de ${ch.restam})</span><b>${pct(ch.prox_maior)}</b></div>
       <div class="linha entre"><span>Ao menos uma de Copas nas próximas 2</span><b>${pct(ch.copas_em_2)}</b></div>
       <div class="linha entre sub"><span>Antes de tirar, com 78 (maior)</span><span>${pct(ch.antes_maior)}</span></div>
       <button class="btn s" id="mEmb">Embaralhei de novo</button>`;
}
function ligarChances() {
  $('#mEmb').onclick = () => seguro(async () => { const r = await api('embaralhei'); Object.assign(MESA.m, {fora: r.fora, chances: r.chances,revisao:r.revisao}); MESA.trava = r.trava; avisar('Baralho de novo com ' + MESA.m.chances.restam + ' cartas (as da mesa continuam fora).'); desenharMesa(); });
}
function rotuloDe(c) {
  const k = APP.cartas.find(x => x.id === c.id) || {};
  if (MESA.m.rotulo === 'nada') return '';
  if (MESA.m.rotulo === 'numero') return `${SIMBOLO_NAIPE[k.naipe] || ''} ${esc(k.naipe === 'maiores' ? k.numero : String(k.numero))}`;
  return `${SIMBOLO_NAIPE[k.naipe] || ''} ${esc(k.nome || c.id)}`;
}
function cartaNaMesa(c, i) {
  const p = APP.ini.pulsos.find(x => x.id === c.pulso);
  const fig = FIGURINHAS[c.gif] ? `<span class="figurinha fig-${esc(c.gif)}">${FIGURINHAS[c.gif]}</span>` : '';
  return `<div class="cm cm2${i === MESA.sel ? ' sel' : ''}${c.pulso==='escuro'?' pulso-escuro':c.pulso==='claro'?' pulso-claro':c.brilho?' brilho-'+esc(c.brilho):''}" data-i="${i}" style="left:${c.x}px;top:${c.y}px;z-index:${c.z || (10 + i)};--giro:${c.giro}deg;--tam:${c.tamanho}">
     <div class="cm-corpo"><span class="n">${c.ordem}</span>${p ? `<span class="pulso p-${esc(p.id)}">${esc(p.letra)}${c.intensidade && p.intensidade ? c.intensidade : ''}</span>` : ''}
     <div class="${c.invertida ? 'inv' : ''}">${imgOuSvg(c.id)}</div>${fig}${c.nota ? '<span class="bilhete" title="' + esc(c.nota) + '">✎</span>' : ''}</div>
     ${rotuloDe(c) ? `<div class="rotulo">${rotuloDe(c)}${c.invertida ? ' <i>inv.</i>' : ''}</div>` : ''}
     ${(c.tags || []).length ? `<div class="tags">${c.tags.map(t => `<span>${esc(t)}</span>`).join('')}</div>` : ''}</div>`;
}
function estadoMesa(c) {
 const ang=((Number(c.giro||0)+(c.invertida?180:0))%360+360)%360;
 const pos=(ang>=45&&ang<135)||(ang>=225&&ang<315)?'lateral':ang>=135&&ang<225?'invertida':'normal';
 return {pos,inv:c.pulso==='escuro'||(c.pulso!=='claro'&&pos==='invertida')};
}
function fichaMesa(c) {
  const k = APP.cartas.find(x => x.id === c.id);
  const tir = TODAS_TIRAGENS()[MESA.m.tiragem];
  const e = estadoMesa(c);
  const nomePos = tir && tir.posicoes[c.ordem - 1] ? ': ' + tir.posicoes[c.ordem - 1] : '';
  return `<h3>Carta ${c.ordem}${esc(nomePos)}</h3><b>${SIMBOLO_NAIPE[k.naipe] || ''} ${esc(k.nome)}</b><p class="sub">Posição física: ${e.pos} · Leitura: ${e.inv?'invertida / negativa':e.pos==='lateral'&&!c.pulso?'lateral / aberta':'positiva ou tradicional'} · ${k.naipe==='maiores'?'Arcano Maior: panorama geral':'Arcano Menor: detalhe específico'}</p>
    <p>${esc(e.inv ? k.invertido : k.normal)}</p>${(e.inv?k.meu_invertido:k.meu_sentido) ? `<p class="meu">Seu sentido: ${esc(e.inv ? k.meu_invertido : k.meu_sentido)}</p>` : ''}
    <div class="linha">${APP.ini.pulsos.map(p => `<button class="opc${c.pulso === p.id ? ' on' : ''}" data-p="${esc(p.id)}"><span class="pulso p-${esc(p.id)}">${esc(p.letra)}</span> ${esc(p.nome)}</button>`).join('')}
      <button class="opc" data-p="">sem pulso</button></div>
    ${(APP.ini.pulsos.find(p => p.id === c.pulso) || {}).intensidade ? `<div class="linha">Intensidade: ${[1, 2, 3, 4, 5].map(n => `<button class="opc${c.intensidade === n ? ' on' : ''}" data-int="${n}">${n}</button>`).join('')}</div>` : ''}
    <div class="linha">Efeito visual (sem alterar a leitura): ${[['', 'nenhum'], ['branco', 'luz'], ['escuro', 'sombra']].map(([v, t]) => `<button class="opc${(c.brilho || '') === v ? ' on' : ''}" data-br="${v}">${t}</button>`).join('')}</div>
    <div class="linha">Figurinha: <button class="opc${!c.gif ? ' on' : ''}" data-gif="">nenhuma</button>${Object.entries(FIGURINHAS).map(([k2, e]) => `<button class="opc fig-esc${c.gif === k2 ? ' on' : ''}" data-gif="${k2}" title="${k2}">${e}</button>`).join('')}</div>
    <div class="linha">Etiquetas: ${(c.tags || []).map((t, j) => `<span class="tag-x">${esc(t)} <button data-tx="${j}" title="tirar">×</button></span>`).join('')}
      <input id="mTag" maxlength="30" placeholder="Escreva sua etiqueta" style="min-width:0;width:auto"><button class="btn s" id="mTagAdd">Adicionar</button></div>
    <label for="mNota">Minha descrição desta carta na tiragem</label><textarea id="mNota" maxlength="500">${esc(c.nota||'')}</textarea><button class="btn s" id="mNotaSalvar">Guardar descrição</button>
    <label for="mSentido">Meu significado pessoal (${e.inv?'invertido':'normal'})</label><textarea id="mSentido" maxlength="500">${esc((e.inv?k.meu_invertido:k.meu_sentido)||'')}</textarea><button class="btn s" id="mSentidoSalvar" ${APP.perfil==='visitante'?'disabled':''}>Salvar no aprendizado</button>
    <div class="linha"><button class="opc" id="mLado">Posicionar de lado</button><button class="opc" id="mInverter">Inverter fisicamente</button><button class="opc" id="mPe">Posicionar em pé</button></div>
    <div class="area-processar"><button class="btn ouro grande" id="mProcessar">Processar resposta da mesa</button><p class="sub">Depois de marcar pulso, brilho e observações, clique aqui para o programa ler a mesa e sugerir a resposta.</p></div>
    ${c.nota ? `<p class="bilhete-txt">Anotação: ${esc(c.nota)}</p>` : ''}<p class="sub">Tirada às ${esc(c.t)} · giro ${Math.round(c.giro)}° · tamanho ${Number(c.tamanho).toFixed(1)}</p>`;
}

// traçado da ordem: linha dourada ligando o centro das cartas na ordem em que saíram
function desenharTracado() {
  const svg = $('#mTracado'), f = $('#feltro');
  if (!svg || !f) return;
  if (!MESA.m.tracado || MESA.m.cartas.length < 2) { svg.innerHTML = ''; return; }
  const base = f.getBoundingClientRect();
  const pts = [...MESA.m.cartas].map((c, i) => ({c, el: f.querySelector(`.cm[data-i="${i}"] .cm-corpo`)})).filter(x => x.el)
    .sort((a, b) => a.c.ordem - b.c.ordem).map(x => { const r = x.el.getBoundingClientRect(); return [r.left - base.left + f.scrollLeft + r.width / 2, r.top - base.top + f.scrollTop + r.height / 2]; });
  svg.setAttribute('width', f.scrollWidth); svg.setAttribute('height', f.scrollHeight);
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ');
  svg.innerHTML = `<defs><marker id="seta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#e8cf96"/></marker></defs>
    <path d="${d}" class="linha-ordem"/>${pts.slice(1).map((p, i) => { const a = pts[i]; const mx = (a[0] + p[0]) / 2, my = (a[1] + p[1]) / 2;
      return `<path d="M${a[0]} ${a[1]} L${mx} ${my}" class="linha-seta" marker-end="url(#seta)"/>`; }).join('')}`;
}

// ------------------------------------------------------------------ salvar e ações
let salvarDepois = null, filaMesa=Promise.resolve();
function mudou(salvarJa = false, redesenhar = true) {
  clearTimeout(salvarDepois);
  const f = async () => { const r = await api('salvar_mesa', {dados: MESA.m}); MESA.m.chances = r.chances; MESA.m.fora = r.fora; MESA.m.revisao=r.revisao; MESA.trava = r.trava; const q = $('#mChances'); if (q) { q.innerHTML = htmlChances(); ligarChances(); } };
  if(redesenhar)desenharMesa();
  const enfileirar=()=>{const tarefa=filaMesa.then(f);filaMesa=tarefa.catch(()=>{});return tarefa;};
  if (salvarJa) return enfileirar();
  salvarDepois = setTimeout(()=>seguro(enfileirar), 400);
}
function guardarPasso() { MESA.redo=[];MESA.hist.push(JSON.stringify(MESA.m.cartas)); if (MESA.hist.length > 80) MESA.hist.shift(); }
function acaoMesa(f) {
  const c = MESA.m.cartas[MESA.sel];
  if (f === 'digitar') { const d = $('#mDig'); d.focus(); d.select(); return; }
  if(f==='refazer'){if(MESA.redo?.length){MESA.hist.push(JSON.stringify(MESA.m.cartas));MESA.m.cartas=JSON.parse(MESA.redo.pop());MESA.sel=-1;mudou();}else avisar('Nada para refazer.');return;}
  if (f === 'desfazer') { if (MESA.hist.length) { (MESA.redo??=[]).push(JSON.stringify(MESA.m.cartas)); MESA.m.cartas = JSON.parse(MESA.hist.pop()); MESA.sel = -1; mudou(); } else avisar('Nada para desfazer.'); return; }
  if (f === 'mover') { MESA.mover = !MESA.mover; desenharMesa(); avisar(MESA.mover ? 'Modo mover: use as setas (Shift = passo grande). M de novo para sair.' : 'Modo mover desligado.'); return; }
  if (f === 'rotulo') { MESA.m.rotulo = {nome: 'numero', numero: 'nada', nada: 'nome'}[MESA.m.rotulo || 'nome']; avisar('Rótulo: ' + {nome: 'nome da carta', numero: 'número', nada: 'sem rótulo'}[MESA.m.rotulo]); return mudou(); }
  if (f === 'tracado') { MESA.m.tracado = !MESA.m.tracado; return mudou(); }
  if (f === 'ler') return lerMesa();
  if (!c) return avisar('Clique numa carta da mesa primeiro (ou Tab para escolher).', true);
  if (f === 'etiqueta') { const t = $('#mTag'); if (t) t.focus(); return; }
  if (f === 'figurinha') { const ks = ['', ...Object.keys(FIGURINHAS)]; guardarPasso(); c.gif = ks[(ks.indexOf(c.gif || '') + 1) % ks.length]; return mudou(); }
  guardarPasso();
  if (f === 'girar') c.giro = (c.giro + 90) % 360;
  if (f === 'diagonal') c.giro = (c.giro + 45) % 360;
  if (f === 'inverter') c.invertida = !c.invertida;
  if (f === 'maior') c.tamanho = Math.min(2.5, c.tamanho + 0.15);
  if (f === 'menor') c.tamanho = Math.max(0.4, c.tamanho - 0.15);
  if (f === 'brilho') c.brilho = {'': 'branco', branco: 'escuro', escuro: ''}[c.brilho || ''];
  if (f === 'tirar') { MESA.m.cartas.splice(MESA.sel, 1); MESA.m.cartas.sort((a, b) => a.ordem - b.ordem).forEach((x, j) => { x.ordem = j + 1; }); MESA.sel = -1; }
  if (f === 'anotar') {
    MESA.hist.pop();
    modal(`<h2>Anotar na carta</h2><p class="sub">Visualização, sensação, imagem que veio…</p><textarea id="anTxt" maxlength="300">${esc(c.nota)}</textarea>
      <div class="linha"><button class="btn" id="anOk">Guardar</button><button class="btn s" onclick="fecharModal()">Cancelar</button></div>`);
    $('#anTxt').focus();
    $('#anOk').onclick = () => { guardarPasso(); c.nota = $('#anTxt').value.trim(); fecharModal(); mudou(); };
    return;
  }
  mudou();
}
function adicionar(id, pos) {
  if (MESA.m.cartas.some(c => c.id === id)) return avisar('Essa carta já está na mesa.', true);
  if (MESA.m.fora.includes(id)) avisar('Atenção: essa carta já saiu desde o último "Embaralhei". Confira o baralho.', true);
  guardarPasso();
  const n = MESA.m.cartas.length;
  const seg = Math.round((performance.now() - MESA.t0) / 1000);
  const p = pos || MESA.proxPos || TaroLayout.proxima(MESA.m) || {x: 150 + (n % 7) * 150, y: 30 + Math.floor(n / 7) * 250};
  MESA.proxPos = null;
  MESA.z += 1;
  MESA.m.cartas.push({id, invertida: $('#mInv').checked, x: p.x, y: p.y, giro: 0, tamanho: 1, pulso: '', intensidade: 0, nota: '', tags: [], brilho: '', gif: '', z: MESA.z,
    ordem: n + 1, t: new Date().toLocaleTimeString('pt-BR') + ` (+${Math.floor(seg / 60)} min ${seg % 60} s)`});
  MESA.sel = n; MESA.foco = true;
  mudou(true);
}
function escolherCarta(i) {
  MESA.sel = i;
  $$('.cm').forEach(x => x.classList.toggle('sel', +x.dataset.i === i));
  $('#mFicha').innerHTML = MESA.m.cartas[i] ? fichaMesa(MESA.m.cartas[i]) : '';
  ligarFicha();
}
function ligarMesa() {
  $$('.ferr2').forEach(b => b.onclick = () => acaoMesa(b.dataset.f));
  $('#mEscolherAcervo').onclick=()=>abrirAba('biblioteca');
  $('#mLer').onclick = () => acaoMesa('ler');
  $('#mPergunta').oninput = () => { MESA.m.pergunta = $('#mPergunta').value; mudou(false,false); };
  $('#mAcervo').onclick = () => seguro(() => abrirAcervo(q => { MESA.m.pergunta = q; mudou(true); }));
  $('#mTir').onchange = () => TaroLayout.aplicar($('#mTir').value);
  $('#mTirGaleria').onclick=()=>TaroLayout.menu();
  $('#mVoz').onclick=()=>TaroVoz.abrir();
  $$('[data-slot]').forEach(b=>b.onclick=()=>{const i=+b.dataset.slot;if(i<MESA.m.cartas.length){escolherCarta(i);return;}if(i!==MESA.m.cartas.length)return avisar('Preencha primeiro a posição '+(MESA.m.cartas.length+1)+'.');$('#mDig').focus();});
  $('#mTreino').onchange = () => { MESA.m.treino = $('#mTreino').checked; mudou(true); };
  if ($('#mCorreta')) $('#mCorreta').onchange = () => { MESA.m.correta = $('#mCorreta').value.trim(); mudou(true); };
  const dig = $('#mDig');
  if (MESA.foco) { dig.focus(); MESA.foco = false; }
  if (MESA.textoPendente) { dig.value = MESA.textoPendente; MESA.textoPendente = ''; dig.focus(); dig.dispatchEvent(new Event('input')); }
  let iSug = 0;
  const mostrar = () => {
    const s = sugestoes(dig.value);
    iSug = Math.min(iSug, Math.max(0, s.length - 1));
    $('#mSug').innerHTML = s.map((c, k) => `<div class="sug${k === iSug ? ' on' : ''}" data-id="${c.id}">${SIMBOLO_NAIPE[c.naipe] || ''} ${esc(c.nome)}<span class="sub">${MESA.m.fora.includes(c.id) ? 'já saiu' : 'no baralho · 1 em ' + MESA.m.chances.restam}</span></div>`).join('');
    $$('#mSug .sug').forEach(x => x.onclick = () => adicionar(x.dataset.id));
    return s;
  };
  dig.oninput = () => { iSug = 0; mostrar(); };
  dig.onkeydown = e => {
    if (e.key === 'Tab') { e.preventDefault(); $('#mInv').checked = !$('#mInv').checked; }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); iSug = Math.max(0, iSug + (e.key === 'ArrowDown' ? 1 : -1)); mostrar(); }
    else if (e.key === 'Enter') { e.preventDefault(); const s = sugestoes(dig.value); if (s.length) adicionar(s[Math.min(iSug, s.length - 1)].id); else avisar('Não reconheci a carta. Exemplos: 10 co, as pa, rainha es, 18, lua.', true); }
    else if (e.key === 'Escape') { dig.value = ''; $('#mSug').innerHTML = ''; dig.blur(); }
  };
  const feltro = $('#feltro');
  $$('.cm').forEach(el => {
    el.onpointerdown = e => {
      if (e.button > 0) return;
      e.preventDefault();
      const i = +el.dataset.i, c = MESA.m.cartas[i];
      escolherCarta(i);
      MESA.z += 1; c.z = MESA.z; el.style.zIndex = c.z;
      const x0 = e.clientX, y0 = e.clientY, cx = c.x, cy = c.y;
      let mexeu = false, quadro = 0;
      el.setPointerCapture(e.pointerId);
      el.onpointermove = ev => {
        const dx = ev.clientX - x0, dy = ev.clientY - y0;
        if (!mexeu && Math.abs(dx) + Math.abs(dy) > 3) { mexeu = true; guardarPasso(); el.classList.add('arrastando'); }
        if (!mexeu) return;
        c.x = Math.max(0, cx + dx); c.y = Math.max(0, cy + dy);
        cancelAnimationFrame(quadro);
        quadro = requestAnimationFrame(() => { el.style.left = c.x + 'px'; el.style.top = c.y + 'px'; desenharTracado(); });
      };
      el.onpointerup = el.onpointercancel = () => { el.onpointermove = null; el.classList.remove('arrastando'); if (mexeu) mudou(); };
    };
    el.ondblclick = () => acaoMesa('inverter');
  });
  // monte: puxar uma carta para um lugar da mesa (depois diz qual carta saiu)
  const monte = $('#mMonte');
  monte.onpointerdown = e => {
    e.preventDefault();
    const fant = document.createElement('div'); fant.className = 'fantasma'; fant.innerHTML = APP.ini.verso; document.body.appendChild(fant);
    const mov = ev => { fant.style.left = (ev.clientX - 40) + 'px'; fant.style.top = (ev.clientY - 60) + 'px'; };
    mov(e);
    const fim = ev => {
      document.removeEventListener('pointermove', mov); document.removeEventListener('pointerup', fim); fant.remove();
      const r = feltro.getBoundingClientRect();
      if (ev.clientX >= r.left && ev.clientX <= r.right && ev.clientY >= r.top && ev.clientY <= r.bottom) {
        MESA.proxPos = {x: Math.max(0, ev.clientX - r.left + feltro.scrollLeft - 60), y: Math.max(0, ev.clientY - r.top + feltro.scrollTop - 100)};
        const marca = document.createElement('div'); marca.className = 'lugar-vazio'; marca.style.left = MESA.proxPos.x + 'px'; marca.style.top = MESA.proxPos.y + 'px';
        marca.textContent = 'qual carta saiu?'; feltro.appendChild(marca);
      }
      dig.focus(); avisar('Digite a carta que saiu do monte e aperte Enter.');
    };
    document.addEventListener('pointermove', mov); document.addEventListener('pointerup', fim);
  };
  feltro.onpointerdown = e => { if (e.target === feltro || e.target.id === 'mTracado') { MESA.sel = -1; $$('.cm').forEach(x => x.classList.remove('sel')); $('#mFicha').innerHTML = '<p class="sub">Clique numa carta da mesa para ver os sentidos e marcar o pulso.</p>'; } };
  feltro.onscroll = () => desenharTracado();
  ligarFicha();
  ligarChances();
  if ($('#mAssumir')) $('#mAssumir').onclick = () => seguro(() => APP.abrir.mesa(true));
  if ($('#mDiario')) $('#mDiario').onclick = () => seguro(async () => { await mudou(true); const r = await api('guardar_mesa', {selar: false}); if(r.revisao!=null)MESA.m.revisao=r.revisao; avisar('Leitura guardada no diário.'); mostrarPontos(r.pontos); });
  if ($('#mSelar')) $('#mSelar').onclick = selarMesa;
  $('#mLimpa').onclick = () => { if (!MESA.m.cartas.length || confirm('Tirar todas as cartas da mesa? (Continuam fora do baralho até "Embaralhei".)')) { guardarPasso(); MESA.m.cartas = []; MESA.m.pergunta = ''; MESA.sel = -1; MESA.subiu = false; MESA.t0 = performance.now(); mudou(true); } };
  ligarLeitura();
}
function ligarFicha() {
  const c = () => MESA.m.cartas[MESA.sel];
  $$('#mFicha [data-p]').forEach(b => b.onclick = () => { guardarPasso(); c().pulso = b.dataset.p; if (!c().pulso) c().intensidade = 0; mudou(); });
  $$('#mFicha [data-int]').forEach(b => b.onclick = () => { c().intensidade = +b.dataset.int; mudou(); });
  $$('#mFicha [data-br]').forEach(b => b.onclick = () => { guardarPasso(); c().brilho = b.dataset.br; mudou(); });
  $$('#mFicha [data-gif]').forEach(b => b.onclick = () => { guardarPasso(); c().gif = b.dataset.gif; mudou(); });
  $$('#mFicha [data-tx]').forEach(b => b.onclick = () => { guardarPasso(); c().tags.splice(+b.dataset.tx, 1); mudou(); });
  const proc = $('#mProcessar');
  if (proc) proc.onclick = () => processarMesa();
  const procV = $('#mProcessarVazio');
  if (procV) procV.onclick = () => processarMesa();
  const t = $('#mTag');
  const addTag=()=>{if(!t||!t.value.trim())return;const cc=c();cc.tags=cc.tags||[];if(cc.tags.length>=8)return avisar('No máximo 8 etiquetas por carta.',true);guardarPasso();cc.tags.push(t.value.trim().slice(0,30));MESA.focoTag=true;mudou();};
  if(t)t.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();addTag();}if(e.key==='Escape')t.blur();};
  if($('#mTagAdd'))$('#mTagAdd').onclick=addTag;
  const nota=$('#mNota'); if(nota){nota.oninput=()=>{c().nota=nota.value;mudou(false,false);};$('#mNotaSalvar').onclick=()=>seguro(async()=>{c().nota=nota.value;await mudou(true,false);avisar('Descrição guardada.');});}
  if($('#mSentidoSalvar'))$('#mSentidoSalvar').onclick=()=>seguro(async()=>{const cc=c(), inv=estadoMesa(cc).inv, txt=$('#mSentido').value;await api('meu_sentido',{carta:cc.id,invertida:inv,texto:txt});const k=APP.cartas.find(x=>x.id===cc.id);k[inv?'meu_invertido':'meu_sentido']=txt;avisar('Significado pessoal guardado no perfil.');});
  if($('#mLado'))$('#mLado').onclick=()=>{guardarPasso();c().giro=90;c().invertida=false;mudou();};
  if($('#mInverter'))$('#mInverter').onclick=()=>acaoMesa('inverter');
  if($('#mPe'))$('#mPe').onclick=()=>{guardarPasso();c().giro=0;c().invertida=false;mudou();};
  if (MESA.focoTag && t) { t.focus(); MESA.focoTag = false; }
}
function selarMesa() {
  const d = new Date(Date.now() + 864e5);
  const amanha = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  modal(`<h2>Selar e conferir em data</h2>
    <p>Pergunta: <b>${esc(MESA.m.pergunta || '(escreva a pergunta na mesa)')}</b></p>
    <label>A sua resposta pela leitura</label><div class="linha"><button class="opc" data-pp="sim">SIM</button><button class="opc" data-pp="nao">NÃO</button></div>
    <label>Conferir em</label><input type="date" id="sData" value="${amanha}">
    <p class="aviso">Depois de selada, a leitura não muda. No dia, a Agenda pergunta: caiu ou não caiu.</p>
    <div class="linha"><button class="btn" id="sOk">Selar</button><button class="btn s" onclick="fecharModal()">Cancelar</button></div>`);
  let pp = '';
  $$('[data-pp]').forEach(b => b.onclick = () => { pp = b.dataset.pp; $$('[data-pp]').forEach(x => x.classList.toggle('on', x === b)); });
  $('#sOk').onclick = () => seguro(async () => {
    await mudou(true);
    const r = await api('guardar_mesa', {selar: true, dados: {palpite: pp, conferir_em: $('#sData').value}});
    fecharModal(); avisar('Selada. Impressão ' + r.impressao + '. Está na Agenda.'); mostrarPontos(r.pontos);
    await carregarInicio();
  });
}

// ------------------------------------------------------------------ a mesa sobe: leitura carta por carta e resumo final
async function processarMesa() {
  if (!MESA.m.cartas.length) return avisar('Ponha as cartas na mesa antes de processar.', true);
  if (MESA.processando) return;
  MESA.processando=true;
  const b=$('#mProcessar')||$('#mProcessarVazio');if(b){b.disabled=true;b.textContent='Processando…';}
  try {
    if($('#mPergunta')) MESA.m.pergunta=$('#mPergunta').value;
    await mudou(true,false);
    const entrada=JSON.parse(JSON.stringify(MESA.m));
    MESA.leitura=await api('ler_mesa',{dados:entrada});
  } catch(e){avisar(e.message,true);return;}
  finally{MESA.processando=false;if(b){b.disabled=false;b.textContent='Processar resposta da mesa';}}
  if (!MESA.leitura) return;
  MESA.subiu = true; MESA.passo = MESA.leitura.cartas.length;
  desenharMesa();
  setTimeout(() => $('#mLeitura')?.scrollIntoView({behavior: 'smooth', block: 'start'}), 450);
}
async function lerMesa() {
  if (MESA.subiu) { MESA.subiu = false; desenharMesa(); return; }
  return processarMesa();
}
function htmlLeitura() {
  const L = MESA.leitura;
  if (!L) return '';
  const n = L.cartas.length, fim = MESA.passo >= n;
  const c = L.cartas[Math.min(MESA.passo, n - 1)];
  const pontos = L.cartas.map((x, i) => `<button class="ponto-l${i === MESA.passo ? ' on' : ''}${i < MESA.passo ? ' feito' : ''}" data-ps="${i}" title="${esc(x.nome)}">${i + 1}</button>`).join('')
    + `<button class="ponto-l final${fim ? ' on' : ''}" data-ps="${n}" title="Resumo final">✦</button>`;
  const corpo = fim ? `<div class="vidro painel leitura-carta resumo-final aparece">
      <h2>✦ Resumo final</h2>${L.pergunta ? `<p><b>Pergunta:</b> ${esc(L.pergunta)}</p>` : ''}<p class="sub">${esc(L.tiragem)} · ${n} carta(s)</p>
      <p class="sintese">${esc(L.sintese)}</p>
      ${L.contexto_relacional ? `<details><summary>Contexto e relações simbólicas</summary><p>Área: ${esc(L.contexto_relacional.area)}${L.contexto_relacional.ambiguo?' · pergunta com múltiplos temas':''}</p><ul>${L.contexto_relacional.cartas.map(x=>`<li><b>${esc(x.posicao)} · ${esc(x.carta)}</b>: ${esc(x.sentido)}<br><small>${esc(x.fonte)}</small>${x.pessoal?`<p>Nota pessoal: ${esc(x.pessoal)}</p>`:''}</li>`).join('')}</ul><p class="aviso">${esc(L.contexto_relacional.aviso)}</p></details>` : ''}
      ${MESA.m.treino ? `<div class="campo-correta"><span>Treino · resposta correta</span><b>${esc(MESA.m.correta || '(não escrita)')}</b><em>compare com o que as cartas disseram</em></div>` : ''}
      ${L.sim_nao ? `<div class="resp ${L.sim_nao.resposta}">Sim ou não pelas cartas: <b>${SN[L.sim_nao.resposta]}</b><div class="sub">${esc(L.sim_nao.conta)}</div></div>` : ''}
      ${L.resumo.length ? `<ul class="resumo-lista">${L.resumo.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '<p class="sub">Com 3 cartas ou mais aparecem os padrões da tiragem (maiores, elementos, invertidas, corte, números).</p>'}
      <div class="mini-fila">${L.cartas.map(x => `<div class="mini${x.invertida_visual ? ' inv' : ''}" title="${esc(x.nome)}">${imgOuSvg(x.id)}<small>${x.ordem}. ${esc(x.nome)}</small></div>`).join('')}</div>
      <p class="aviso">Leitura para reflexão; não é certeza.</p></div>`
    : `<div class="vidro painel leitura-carta aparece" data-chave="${MESA.passo}">
      <div class="lc-img${c.invertida_visual ? ' inv' : ''}" style="--giro-leitura:${Number(c.giro_fisico||0)}deg">${imgOuSvg(c.id)}</div>
      <div><div class="pos">${c.ordem}. ${esc(c.posicao)}</div><h2>${SIMBOLO_NAIPE[c.naipe] || ''} ${esc(c.nome)}${c.invertida ? ' <span class="tag">invertida</span>' : ''}</h2>
        <p class="sub">${c.escopo==='geral'?'Arcano Maior · todos os aspectos da questão':'Arcano Menor · especificação'} · ${esc(c.orientacao_fisica||'')} · ${SN[c.sim_nao]||''}</p>${c.astro ? `<p class="sub">${esc(c.astro)}</p>` : ''}<p class="sentido">${esc(c.sentido)}</p>
        ${c.manual ? `<div class="area-txt"><b>No manual do baralho:</b> ${esc(c.manual)}</div>` : ''}
        ${c.meu_sentido ? `<div class="meu">Seu sentido: ${esc(c.meu_sentido)}</div>` : ''}
        <table class="areas">${Object.entries(NOME_AREA).map(([k, nm]) => c.areas && c.areas[k] ? `<tr><td>${nm}</td><td>${esc(c.areas[k])}</td></tr>` : '').join('')}</table>
        ${c.tags.length ? `<div class="tags">${c.tags.map(t => `<span>${esc(t)}</span>`).join('')}</div>` : ''}${c.nota ? `<p class="bilhete-txt">Sua anotação: ${esc(c.nota)}</p>` : ''}
        ${htmlSimbolos(c)}${c.pulso ? `<p class="sub">Pulso marcado: ${esc(c.pulso)}</p>` : ''}${c.brilho ? `<p class="sub">Efeito visual ${esc(c.brilho)}</p>` : ''}</div></div>`;
  return `<div class="leitura-trilha">${pontos}</div>${corpo}
    <div class="linha" style="justify-content:center"><button class="btn s" id="lAnt"${MESA.passo ? '' : ' disabled'}>◀ Anterior</button>
      <button class="btn" id="lProx">${fim ? 'Ler de novo do começo' : MESA.passo === n - 1 ? 'Ver o resumo final ▶' : 'Próxima carta ▶'}</button></div>`;
}
function ligarLeitura() {
  if (!MESA.subiu) return;
  const n = MESA.leitura.cartas.length;
  const ir = p => { MESA.passo = (p + n + 1) % (n + 1); $('#mLeitura').innerHTML = htmlLeitura(); ligarLeitura(); };
  $$('[data-ps]').forEach(b => b.onclick = () => ir(+b.dataset.ps));
  $('#lAnt').onclick = () => ir(MESA.passo - 1);
  $('#lProx').onclick = () => ir(MESA.passo >= n ? 0 : MESA.passo + 1);
}

// ------------------------------------------------------------------ teclado da mesa
const MAPA_MESA = {d: 'digitar', m: 'mover', g: 'girar', i: 'inverter', t: 'maior', '-': 'menor', b: 'brilho', e: 'etiqueta', f: 'figurinha', a: 'anotar',
  r: 'rotulo', o: 'tracado', l: 'ler', z: 'desfazer', Delete: 'tirar', Backspace: 'tirar'};
document.addEventListener('keydown', e => {
  if (APP.aba !== 'mesa' || !MESA.m || e.ctrlKey || e.altKey || e.metaKey) return;
  const ae = document.activeElement;
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(ae.tagName) || ae.isContentEditable || !$('#modal').classList.contains('escondido') || document.body.classList.contains('abertura-on')) return;
  const c = MESA.m.cartas[MESA.sel];
  if (MESA.mover && c && e.key.startsWith('Arrow')) {
    e.preventDefault();
    const p = e.shiftKey ? PASSO_MOVER_GRANDE : PASSO_MOVER;
    if (!MESA.moveuTecla) { guardarPasso(); MESA.moveuTecla = true; }
    if (e.key === 'ArrowLeft') c.x = Math.max(0, c.x - p);
    if (e.key === 'ArrowRight') c.x += p;
    if (e.key === 'ArrowUp') c.y = Math.max(0, c.y - p);
    if (e.key === 'ArrowDown') c.y += p;
    const el = $(`.cm[data-i="${MESA.sel}"]`); if (el) { el.style.left = c.x + 'px'; el.style.top = c.y + 'px'; }
    desenharTracado();
    clearTimeout(MESA.tMover); MESA.tMover = setTimeout(() => { MESA.moveuTecla = false; mudou(); }, 500);
    return;
  }
  if (e.key === 'Escape' && c) { MESA.sel = -1; MESA.mover = false; desenharMesa(); return; }
  if (e.key === 'Tab' && MESA.m.cartas.length) { e.preventDefault(); escolherCarta((MESA.sel + (e.shiftKey ? -1 : 1) + MESA.m.cartas.length) % MESA.m.cartas.length); return; }
  if (e.key === 'Enter') { e.preventDefault(); acaoMesa('digitar'); return; }
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  const n = +e.key;
  if (c && n >= 1 && n <= APP.ini.pulsos.length) { e.preventDefault(); guardarPasso(); c.pulso = APP.ini.pulsos[n - 1].id; mudou(); return; }
  // sem carta escolhida, só D (digitar) e Z (desfazer) são atalhos; as outras letras viram digitação ("as pa", "rainha es", "lua", "mago"…)
  const precisaCarta = !['digitar', 'desfazer'].includes(MAPA_MESA[k]);
  if (MAPA_MESA[k] && !(precisaCarta && !c)) { e.preventDefault(); acaoMesa(MAPA_MESA[k]); return; }
  // digitação direta: qualquer outra letra ou número começa a escrever a carta no campo
  if (e.key.length === 1 && /[\p{L}\p{N}]/u.test(e.key)) {
    e.preventDefault();
    const d = $('#mDig'); d.focus(); d.value += e.key; d.dispatchEvent(new Event('input'));
  }
});
window.addEventListener('resize', () => { if (APP.aba === 'mesa') desenharTracado(); });
