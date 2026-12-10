// TARÔ (projeto 11) · núcleo da interface: abas, perfil, letra, Tiragens (sorteio com semente, retorno com controle,
// histórico, carta do dia), Cartas e ASTRAL. Claude, 20/11/2026. Tudo offline: só fala com o servidor local do próprio programa.
'use strict';
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const SN = {sim: 'SIM', nao: 'NÃO', talvez: 'TALVEZ'};
const RESP = {sim: 'Fez sentido', parte: 'Em parte', nao: 'Não fez'};
const APP = {perfil: localStorage.getItem('taro_perfil') || 'doug', ini: null, cartas: null, abrir: {},
  sessao: 's' + Math.random().toString(36).slice(2, 12)};   // uma por janela: é ela que segura a trava do baralho físico
const AREA_DO_TEMA = {amor: 'amor', trabalho: 'trabalho', dinheiro: 'dinheiro', saude: 'bem_estar', espiritual: 'espiritual'};
const NOME_AREA = {amor: 'Amor', trabalho: 'Trabalho', dinheiro: 'Dinheiro', bem_estar: 'Bem-estar', espiritual: 'Espiritual'};
let ESCOLHA = 'tres', ATUAL = null;
const TODAS_TIRAGENS = () => Object.assign({}, APP.ini.tiragens, APP.ini.tiragens_baralho || {});   // as 32 de antes + as próprias de cada tipo de baralho

async function api(acao, extra = {}, rota = '/api/taro') {
  if (acao==='abrir_manual') {window.open('manual.html','_blank','noopener');return {ok:true};}
  const corpo = Object.assign({acao, perfil: APP.perfil, sessao: APP.sessao}, extra);
  if (window.TARO_WEB) return TaroWeb.api(rota, corpo);
  const r = await fetch(rota, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(corpo)});
  const j = await r.json().catch(() => ({erro: 'resposta inválida'}));
  if (!r.ok) throw new Error(j.erro || ('erro ' + r.status));
  return j;
}
function avisar(msg, erro = false) {
  const t = $('#aviso'); t.textContent = msg; t.className = 'toast' + (erro ? ' erro' : '');
  clearTimeout(avisar.t); avisar.t = setTimeout(() => t.classList.add('escondido'), erro ? 6000 : 3500);
}
async function seguro(fn) { try { return await fn(); } catch (e) { avisar(e.message, true); } }
const pct = x => x === null || x === undefined ? '—' : Math.round(x * 100) + '%';
const nomeCarta = id => (APP.cartas || []).find(c => c.id === id)?.nome || id;
const svgCarta = id => (APP.cartas || []).find(c => c.id === id)?.svg || '';
function modal(html) { $('#modalCorpo').innerHTML = html; $('#modal').classList.remove('escondido'); }
function fecharModal() { $('#modal').classList.add('escondido'); }
$('#modal').onclick = e => { if (e.target.id === 'modal') fecharModal(); };

// ------------------------------------------------------------------ abas, F1 e letra
$$('#abas .b').forEach(b => b.onclick = () => abrirAba(b.dataset.aba));
function abrirAba(nome) {
  $$('#abas .b').forEach(x => x.classList.toggle('on', x.dataset.aba === nome));
  $$('.aba').forEach(x => x.classList.toggle('on', x.id === 'aba-' + nome));
  APP.aba = nome; if(nome==='tiragens') abrirSub('catalogo'); if (nome !== 'numeros' && window.numerosParar) window.numerosParar();
  const f = APP.abrir[nome]; if (f) seguro(f);
}
document.addEventListener('keydown', e => {
  if (e.key === 'F1') { e.preventDefault(); APP.vindoDe = APP.aba; abrirAba('ajuda'); }
  if (e.key === 'Escape') fecharModal();
});
(() => {
  let i = +(localStorage.getItem('taro_letra') || 0);
  const b = $('#bLetra');
  const aplicar = () => { document.body.classList.remove('letra-1', 'letra-2'); if (i % 3) document.body.classList.add('letra-' + (i % 3)); b.textContent = i % 3 === 2 ? 'A-' : 'A+'; };
  b.onclick = () => { i = (i + 1) % 3; localStorage.setItem('taro_letra', i); aplicar(); };
  aplicar();
})();
$$('.sub-abas .opc').forEach(b => b.onclick = () => abrirSub(b.dataset.sub));
function abrirSub(nome) {
  if(nome==='tirar') $('#tabAuto').hidden=false; else if(nome==='catalogo') $('#tabAuto').hidden=true;
  if(nome==='catalogo' && window.TaroLayout && APP.ini) TaroLayout.galeria();
  $$('.sub-abas .opc').forEach(x => x.classList.toggle('on', x.dataset.sub === nome));
  $$('#aba-tiragens .subpainel').forEach(x => x.classList.toggle('on', x.id === 'sub-' + nome));
  ({retorno: carregarRetornos, historico: carregarHistorico}[nome] || (() => {}))();
}

// ------------------------------------------------------------------ perfil ("Quem vai à mesa?")
function mostrarPerfil() {
  const p = (APP.ini?.perfis || []).find(x => x.id === APP.perfil);
  const nome = APP.perfil === 'visitante' ? 'Visitante (não grava)' : (p ? p.nome : 'Doug');
  $('#nomePerfil').textContent = nome; $('#avPerfil').textContent = nome[0].toUpperCase();
  $('#bPerfil').classList.toggle('visitante', APP.perfil === 'visitante');
  if (window.numerosVisibilidade) window.numerosVisibilidade();
}
function trocarPerfil(id) {
  const p = (APP.ini?.perfis || []).find(x => x.id === id);
  const entrar = () => { APP.perfil = id; localStorage.setItem('taro_perfil', id);
    seguro(async () => { await carregarInicio(); mostrarPerfil(); abrirAba(APP.aba || 'inicio'); }); };
  if (!p || !p.protegido) return entrar();
  modal(`<h2>Perfil com senha</h2><p>${esc(p.nome)}: digite a senha para abrir.</p><input type="password" id="sSenha" autocomplete="off">
    <div class="linha"><button class="btn" id="sOk">Abrir</button><button class="btn s" onclick="fecharModal()">Cancelar</button></div>`);
  $('#sSenha').focus();
  const ir = () => seguro(async () => { await api('entrar_perfil', {id, senha: $('#sSenha').value}); fecharModal(); entrar(); });
  $('#sOk').onclick = ir; $('#sSenha').onkeydown = e => { if (e.key === 'Enter') ir(); };
}
$('#bPerfil').onclick = () => abrirAba('inicio');

async function carregarInicio() {
  APP.ini = await api('inicio');
  if (!APP.ini.perfis.some(p => p.id === APP.perfil) && APP.perfil !== 'visitante') APP.perfil = 'doug';
  if (!APP.cartas || APP.cartasPerfil!==APP.perfil) {APP.cartas=(await api('cartas')).cartas;APP.cartasPerfil=APP.perfil;}
  const sel = $('#fTema'); sel.innerHTML = Object.entries(APP.ini.temas).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('');
  if ($('#fBaralho')) $('#fBaralho').innerHTML = '<option value="">Automático (o da tiragem; completo de 78)</option>' + Object.entries(APP.ini.baralhos || {}).map(([k, t]) => `<option value="${k}">${esc(t.nome)}</option>`).join('');
  { const pp = (APP.ini.perfis || []).find(x => x.id === APP.perfil); if ($('#fBaralho') && pp && pp.baralho_padrao) $('#fBaralho').value = pp.baralho_padrao; }
  if(!TODAS_TIRAGENS()[ESCOLHA]) ESCOLHA='tres';
  // 31 tiragens do acervo, por grupo (desenho V2, tela 14)
  const grupos = {};
  Object.entries(TODAS_TIRAGENS()).filter(([k]) => k !== 'do_dia').forEach(([k, t]) => (grupos[t.grupo] = grupos[t.grupo] || []).push([k, t]));
  $('#fTiragens').innerHTML = `<select id="fTirSel">${Object.entries(grupos).map(([g, l]) => `<optgroup label="${esc(g)}">${l.map(([k, t]) =>
    `<option value="${k}"${k === ESCOLHA ? ' selected' : ''}>${esc(t.nome)} · ${t.posicoes.length} carta(s)</option>`).join('')}</optgroup>`).join('')}</select>
    <div class="sub" id="fPos"></div>`;
  const posicoes = () => { const t=TODAS_TIRAGENS()[ESCOLHA];if(t){$('#fPos').innerHTML=window.TaroLayout?TaroLayout.detalhes(ESCOLHA,t):esc(t.posicoes.join(' · '));const bar=$('#fBaralho');if(bar&&t.baralho?.length&&bar.value&&!t.baralho.includes(bar.value))bar.value='';} };
  $('#fTirSel').onchange = () => { ESCOLHA = $('#fTirSel').value; posicoes(); };
  posicoes();
  if(window.TaroLayout)TaroLayout.galeria();
  if (APP.ini.trancado) avisar('Este perfil tem senha: escolha-o de novo no Início e digite a senha.', true);
  const ag = APP.ini.agenda;
  const pendHoje = ag ? ag.pendentes.filter(x => x.pode).length : 0;
  $('#pend').textContent = pendHoje || '';
  $('#pend2').textContent = APP.ini.sem_retorno || '';
  const selo = $('#selo');
  selo.textContent = APP.ini.aprende ? (APP.ini.grafo_local?'grafo local':'aprendendo (GEP)') : 'sem grafo';
  selo.classList.toggle('ok', !!APP.ini.aprende);
  $('#astralEstado').textContent = APP.ini.astral_ligado ? 'Ligado ao ASTRAL (mesmo motor de céu).' : 'ASTRAL não encontrado: usando a conta própria do Sol. ' + (APP.ini.erro_astral || '');
  $('#rodape').textContent = `Perfil: ${APP.perfil === 'visitante' ? 'Visitante (nada é gravado)' : ($('#nomePerfil').textContent)} · ${APP.ini.aprende ? 'grafo tarot ligado' : 'grafo tarot desligado'} · ${APP.ini.aprende_treino ? 'grafo do motor de treino ligado' : 'motor de treino sem grafo'} · ${window.TARO_WEB?'Navegador · dados locais':(document.body.classList.contains('celular-vinculado')?'Celular vinculado · dados e aprendizado no PC':'Computador local')}`;
  mostrarPerfil();
}

// ------------------------------------------------------------------ Tiragens: sorteio no programa
$('#voltarCatalogo').onclick=()=>abrirSub('catalogo');
$('#bTirar').onclick = () => seguro(async () => {
  const b = $('#bTirar'); b.disabled = true;
  try {
    const v = await api('tirar', {dados: {tiragem: ESCOLHA, tema: $('#fTema').value, pergunta: $('#fPergunta').value,
      semente: $('#fSemente').value.trim(), invertidas: $('#fInv').checked, baralho: ($('#fBaralho') || {}).value || '', acervo: $('#fAcervo').dataset.carregado==='1'?$('#fAcervo').value:null}});
    mostrarLeitura(v, $('#resultado'));
    $('#fSemente').value = '';
    if (!v.visitante) { APP.ini.sem_retorno++; $('#pend2').textContent = APP.ini.sem_retorno || ''; }
  } finally { b.disabled = false; }
});
function imagemLeitura(c){
  if(!c.foto_acervo)return c.svg;
  const url=urlImg(c.foto_acervo);
  if(!url)return c.svg;
  return `<div class="arte-acervo">${c.svg}<img alt="${esc(c.nome)}" src="${esc(url)}" onerror="this.remove()"></div>`;
}
function htmlSimbolos(c){
  const regs=c.regioes_simbolicas||[];
  return regs.length?`<details class="simbolos-leitura"><summary>Elementos marcados (${regs.length})</summary>${regs.map(r=>`<p><b>${esc(r.nome)}${r.identidade?' · '+esc(r.identidade):''}</b>${r.descricao?' — '+esc(r.descricao):''}${r.nota?' · '+esc(r.nota):''}<br><small>${esc(r.associacoes||'')} ${r.tradicao?' · '+esc(r.tradicao):''} · ${esc(r.fonte||'pessoal')}</small></p>`).join('')}<p class="sub">Associações para reflexão, não previsões comprovadas.</p></details>`:'';
}
function htmlMesa(v) {
  const cruz = v.tiragem === 'cruz_celta';
  return `<div class="mesa${cruz ? ' cruz' : ''}">` + v.cartas.map((c, i) =>
    `<div class="lugar${cruz && i === 1 ? ' cruza' : ''}" style="${cruz ? `grid-area:c${i === 1 ? 1 : i + 1}` : ''}" title="${i + 1}. ${esc(c.posicao)}: ${esc(c.nome)}${c.invertida ? ' (invertida)' : ''}">
      <span class="n">${i + 1}</span><div class="carta revelar${c.invertida ? ' inv' : ''}" style="animation-delay:${i * 0.12}s">${imagemLeitura(c)}</div></div>`).join('') + '</div>';
}
function htmlItem(c, i, tema) {
  const h = c.historico || {}, tot = (h.sim || 0) + (h.parte || 0) + (h.nao || 0);
  const area = AREA_DO_TEMA[tema], txtArea = area && c.areas ? c.areas[area] : '';
  return `<div class="item"><div class="mini${c.invertida ? ' inv' : ''}">${imagemLeitura(c)}</div><div>
    <div class="pos">${i + 1}. ${esc(c.posicao)}</div>
    <b>${esc(c.nome)}</b>${c.invertida ? '<span class="tag">invertida</span>' : ''}${c.astro ? `<span class="tag">${esc(c.astro)}</span>` : ''}
    <div>${esc(c.sentido)}</div>
    ${txtArea ? `<div class="area-txt"><b>${NOME_AREA[area]}:</b> ${esc(txtArea)}</div>` : ''}
    ${c.meu_sentido ? `<div class="meu">Seu sentido: ${esc(c.meu_sentido)}</div>` : ''}
    ${c.manual?`<p class="area-txt"><b>Manual do baralho:</b> ${esc(c.manual)} <small>${esc(c.fonte_manual||'')}</small></p>`:''}${htmlSimbolos(c)}
    ${tot ? `<div class="hist">Nos seus retornos: fez sentido ${h.sim || 0}, em parte ${h.parte || 0}, não ${h.nao || 0}.</div>` : ''}
  </div></div>`;
}
function mostrarLeitura(v, alvo) {
  ATUAL = v;
  const sn = v.sim_nao ? `<div class="resp ${v.sim_nao.resposta}">Resposta: <b>${SN[v.sim_nao.resposta]}</b><div class="sub">${esc(v.sim_nao.conta)}</div></div>` : '';
  alvo.innerHTML = `<div class="linha entre"><h2>${esc(v.tiragem_nome)}</h2><span class="sub">${esc(v.quando)}</span></div>
    ${v.pergunta ? `<p><b>Pergunta:</b> ${esc(v.pergunta)}</p>` : ''}
    <p class="sub">${v.pessoa_nome ? esc(v.pessoa_nome) + ' · ' : ''}Assunto: ${esc(v.tema_nome)} · Semente: <span class="semente">${v.semente}</span></p>
    ${v.visitante ? '<p class="aviso">Visitante: esta leitura não foi gravada.</p>' : ''}
    ${v.acervo_snapshot?`<p class="sub">Acervo visual: ${esc(v.acervo_snapshot.titulo)} · sem foto: desenho padrão</p>`:''}${htmlMesa(v)}${sn}${v.contexto_relacional?`<details><summary>Contexto e relações simbólicas</summary>${v.contexto_relacional.cartas.map(c=>`<p><b>${esc(c.posicao)} · ${esc(c.carta)}</b>: ${esc(c.sentido)}</p>`).join('')}${v.contexto_relacional.relacoes.map(r=>`<p>${esc(r.cartas.join(' × '))}: ${esc(r.motivos.join('; '))}</p>`).join('')}<p class="sub">${esc(v.contexto_relacional.aviso)}</p></details>`:''}<div class="leitura">${v.cartas.map((c, i) => htmlItem(c, i, v.tema)).join('')}</div>
    <div class="linha">
      ${v.tiragem !== 'do_dia' ? '<button class="btn s" data-a="repetir">Repetir com a mesma semente</button>' : ''}
      ${v.visitante ? '' : '<button class="btn s" data-a="exportar">Exportar</button>'}
      ${v.visitante ? '' : (v.retorno ? '<span class="sub">Retorno já dado.</span>' : '<button class="btn s" data-a="retorno">Dar retorno agora</button>')}
    </div>
    <p class="aviso">Leitura para reflexão; não é certeza.</p>`;
  alvo.querySelectorAll('[data-a]').forEach(b => b.onclick = () => ({repetir: () => repetir(v), exportar: () => exportar(v),
    retorno: () => { abrirAba('tiragens'); abrirSub('retorno'); setTimeout(() => abrirRetorno(v.id), 80); }}[b.dataset.a])());
}
function repetir(v) {
  seguro(async () => {
    const n = await api('tirar', {dados: {tiragem: v.tiragem, tema: v.tema, pergunta: v.pergunta, semente: String(v.semente), invertidas: v.invertidas, repete: v.id, acervo:v.acervo_snapshot?.nome||''}});
    abrirAba('tiragens'); abrirSub('tirar'); mostrarLeitura(n, $('#resultado'));
    const igual = n.cartas.map(c => c.id + c.invertida).join() === v.cartas.map(c => c.id + c.invertida).join();
    avisar(igual ? 'Mesma semente, mesmas cartas: conferido.' : 'Atenção: as cartas mudaram!', !igual);
  });
}

// ------------------------------------------------------------------ exportar (texto, WhatsApp, JSON, imagem SVG + PNG)
function exportar(v) {
  modal(`<h2>Exportar a leitura</h2>
    <label class="caixinha"><input type="checkbox" value="texto" checked> Texto (.txt)</label>
    <label class="caixinha"><input type="checkbox" value="whatsapp" checked> WhatsApp (texto pronto)</label>
    <label class="caixinha"><input type="checkbox" value="json" checked> JSON (dados)</label>
    <label class="caixinha"><input type="checkbox" value="imagem" checked> Imagem (SVG e PNG)</label>
    <div class="linha"><button class="btn" id="mOk">Exportar</button><button class="btn s" id="mFecha">Fechar</button></div><div id="mRes"></div>`);
  $('#mFecha').onclick = fecharModal;
  $('#mOk').onclick = () => seguro(async () => {
    const f = $$('#modalCorpo input:checked').map(x => x.value);
    const r = await api('exportar', {id: v.id, formatos: f});
    let png = '';
    if (f.includes('imagem')) png = await gravarPNG(r.pasta_rel).then(() => ' e leitura.png').catch(e => ' (PNG não saiu: ' + e.message + ')');
    $('#mRes').innerHTML = `<p>Salvo em <b>${esc(r.pasta)}</b>: ${esc(r.arquivos.join(', '))}${esc(png)}</p>
      <div class="linha"><button class="btn s" id="mPasta">Abrir a pasta</button>${f.includes('whatsapp') ? '<button class="btn s" id="mCopia">Copiar texto do WhatsApp</button>' : ''}</div>
      ${f.includes('whatsapp') ? `<pre class="zap">${esc(r.whatsapp)}</pre>` : ''}`;
    $('#mPasta').onclick = () => {if(window.TARO_WEB){for(const arq of [...r.arquivos,...(png===' e leitura.png'?['leitura.png']:[])])TaroWeb.baixar('/saida/'+r.pasta_rel+'/'+arq,arq);}else api('', {qual: 'saida'}, '/api/abrir_pasta');};
    if(window.TARO_WEB)$('#mPasta').textContent='Baixar arquivos';
    if ($('#mCopia')) $('#mCopia').onclick = () => navigator.clipboard.writeText(r.whatsapp).then(() => avisar('Copiado. Cole no WhatsApp.'), () => avisar('Não consegui copiar; selecione o texto abaixo.', true));
  });
}
async function gravarPNG(pastaRel) {
  const caminho='/saida/' + pastaRel.split('/').map(encodeURIComponent).join('/') + '/leitura.svg';
  const svg = await fetch(window.TARO_WEB?TaroWeb.media(caminho):caminho).then(r => { if (!r.ok) throw new Error('SVG não encontrado'); return r.text(); });
  const img = new Image();
  const url = URL.createObjectURL(new Blob([svg], {type: 'image/svg+xml'}));
  await new Promise((ok, erro) => { img.onload = ok; img.onerror = () => erro(new Error('não abriu o SVG')); img.src = url; });
  const cv = document.createElement('canvas'); cv.width = img.naturalWidth || img.width; cv.height = img.naturalHeight || img.height;
  cv.getContext('2d').drawImage(img, 0, 0); URL.revokeObjectURL(url);
  await api('', {caminho: pastaRel + '/leitura.png', base64: cv.toDataURL('image/png')}, '/api/salvar');
}

// ------------------------------------------------------------------ acervo de perguntas (tela 14)
async function abrirAcervo(destino) {
  const r = await api('perguntas');
  const temas = [...new Set(r.perguntas.map(p => p.tema))];
  modal(`<h2>Acervo de perguntas</h2><p class="sub">Perguntas com resposta que dá para conferir depois (sim/não, acaso 50%) e perguntas abertas.
    Para medir acerto, sele na Mesa livre com a data em que dá para saber.</p>
    <div class="linha"><select id="aqTema"><option value="">todos os temas</option>${temas.map(t => `<option>${esc(t)}</option>`).join('')}</select>
      <select id="aqPrazo"><option value="">qualquer prazo</option><option value="hoje">hoje</option><option value="amanha">amanhã</option><option value="semana">esta semana</option><option value="mes">este mês</option></select>
      <input id="aqBusca" placeholder="buscar nas perguntas" style="min-width:12rem"></div>
    <p class="sub" id="aqConta"></p><div id="aqLista" class="aq-lista"></div><button class="btn s" onclick="fecharModal()">Fechar</button>`);
  const desenhar = () => {
    const t = $('#aqTema').value, pz = $('#aqPrazo').value, bu = $('#aqBusca').value.trim().toLowerCase();
    const achadas = r.perguntas.filter(p => (!t || p.tema === t) && (!pz || p.prazo === pz) && (!bu || p.pergunta.toLowerCase().includes(bu)));
    $('#aqConta').textContent = `${achadas.length} pergunta(s) de ${r.perguntas.length}` + (achadas.length > 150 ? ' (mostrando as 150 primeiras: use os filtros ou a busca)' : '');
    $('#aqLista').innerHTML = achadas.slice(0, 150).map(p =>
      `<div class="lin-ret" data-q="${esc(p.pergunta)}"><b>${esc(p.pergunta)}</b><div class="sub">${esc(p.tema)} · ${p.formato === 'sim_nao' ? 'sim/não, acaso 50%' : 'aberta'}</div></div>`).join('');
    $$('#aqLista .lin-ret').forEach(x => x.onclick = () => { destino(x.dataset.q); fecharModal(); });
  };
  $('#aqTema').onchange = $('#aqPrazo').onchange = desenhar; $('#aqBusca').oninput = desenhar; desenhar();
}
$('#bAcervo').onclick = () => seguro(() => abrirAcervo(q => { $('#fPergunta').value = q; }));

// ------------------------------------------------------------------ carta do dia
$('#bDia').onclick = () => seguro(async () => mostrarLeitura(await api('tirar', {dados: {tiragem: 'do_dia'}}), $('#diaRes')));

// ------------------------------------------------------------------ retorno com carta de controle
async function carregarRetornos() {
  const h = (await api('historico')).leituras.filter(l => l.retorno === null);
  APP.ini && (APP.ini.sem_retorno = h.length); $('#pend2').textContent = h.length || '';
  $('#retLista').innerHTML = h.length ? h.map(l => `<div class="lin-ret" data-id="${l.id}"><b>${esc(l.tiragem)}</b> · ${esc(l.quando.slice(0, 16))}<div class="sub">${esc(l.pergunta || 'sem pergunta')}</div></div>`).join('')
    : '<p class="vazio">Nenhuma leitura esperando retorno.</p>';
  $$('#retLista .lin-ret').forEach(d => d.onclick = () => abrirRetorno(d.dataset.id));
}
async function abrirRetorno(id) {
  $$('#retLista .lin-ret').forEach(d => d.classList.toggle('on', d.dataset.id === id));
  const r = await seguro(() => api('retorno_itens', {id}));
  if (!r) return;
  const resp = {};
  $('#retForm').innerHTML = `<h2>Retorno</h2><p class="sub">${esc(r.quando)} · ${esc(r.pergunta || 'sem pergunta')}</p>
    <p class="aviso">Para cada frase: isso aconteceu ou fez sentido na sua vida? Uma das frases é de uma carta de controle, que não saiu na leitura. Ela só aparece depois de gravar.</p>
    ${r.itens.map(i => `<div class="ret-item"><b>${i.n}.</b> ${esc(i.texto)}<div class="botoes">${Object.entries(RESP).map(([k, t]) => `<button class="opc ${k}" data-n="${i.n}" data-r="${k}">${t}</button>`).join('')}</div></div>`).join('')}
    <button class="btn grande" id="bRet">Gravar retorno e revelar o controle</button><div id="retRev"></div>`;
  $$('#retForm .opc').forEach(b => b.onclick = () => {
    resp[b.dataset.n] = b.dataset.r;
    $$(`#retForm .opc[data-n="${b.dataset.n}"]`).forEach(x => x.classList.toggle('on', x === b));
  });
  $('#bRet').onclick = () => seguro(async () => {
    const lista = r.itens.map(i => resp[i.n]);
    if (lista.some(x => !x)) throw new Error('Responda todas as frases.');
    const g = await api('gravar_retorno', {id, respostas: lista});
    $('#bRet').remove();
    $('#retRev').innerHTML = `<div class="revela"><h3>A carta de controle era a frase ${g.controle.n}</h3>
      <div class="item"><div class="mini${g.controle.invertida ? ' inv' : ''}">${g.controle.svg}</div><div><b>${esc(g.controle.nome)}</b>${g.controle.invertida ? '<span class="tag">invertida</span>' : ''}
      <div>${esc(g.controle.sentido)}</div><div class="sub">Você respondeu: ${RESP[g.controle.resposta]}</div></div></div>
      <p>Nota desta leitura (sem o controle): <b>${pct(g.nota)}</b>.</p><p class="sub">${esc(g.estatistica.leitura)}</p></div>`;
    carregarRetornos();
  });
}

// ------------------------------------------------------------------ histórico
async function carregarHistorico() {
  const h = (await api('historico')).leituras;
  $('#histLista').innerHTML = h.length ? `<table><tr><th>Quando</th><th>Tiragem</th><th>Pergunta</th><th>Cartas</th><th>Semente</th><th>Retorno</th></tr>
    ${h.map(l => `<tr class="clica" data-id="${l.id}"><td>${esc(l.quando.slice(0, 16))}</td><td>${esc(l.tiragem)}${l.pessoa ? '<div class="sub">' + esc(l.pessoa) + '</div>' : ''}</td><td>${esc(l.pergunta)}</td>
      <td>${esc(l.cartas)}</td><td class="semente">${l.semente}</td><td>${l.retorno === null ? '<span class="sub">falta</span>' : pct(l.retorno)}</td></tr>`).join('')}</table>`
    : '<p class="vazio">Ainda não há leituras.</p>';
  if(h.length>1){const b=document.createElement('button');b.className='btn s';b.textContent='Comparar leituras';$('#histLista').prepend(b);b.onclick=()=>{modal('<h2>Comparar leituras</h2><p>Selecione de 2 a 30 registros.</p><div>'+h.map(l=>`<label class="caixinha"><input type="checkbox" value="${esc(l.id)}"> ${esc(l.quando)} · ${esc(l.pergunta||l.tiragem)}</label>`).join('')+'</div><button class="btn ouro" id="histComparar">Comparar</button><div id="histCompResultado"></div>');$('#histComparar').onclick=()=>seguro(async()=>{const r=await api('comparar_historico',{ids:$$('#modalCorpo input:checked').map(e=>e.value)});$('#histCompResultado').innerHTML='<h3>Cartas recorrentes</h3>'+r.recorrentes.map(c=>`<p>${esc(c.nome)}: ${c.leituras} leituras</p>`).join('')+'<h3>Temas</h3>'+Object.entries(r.temas).map(([k,v])=>`<p>${esc(k)}: ${v}</p>`).join('')+'<p class="sub">'+esc(r.aviso)+'</p>';});};}
  $$('#histLista tr.clica').forEach(t => t.onclick = () => seguro(async () => {
    const v = await api('ver', {id: t.dataset.id}); abrirSub('tirar'); mostrarLeitura(v, $('#resultado'));
  }));
}

// ------------------------------------------------------------------ as 78 cartas
APP.abrir.cartas = async () => { APP.cartas = (await api('cartas')).cartas; const a=await api('bib_visual');APP.arteCartas=a.imagens||{};desenharGrade(); };
function semAcento(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
function desenharGrade() {
  const q = semAcento($('#cBusca').value || ''), n = $('#cNaipe').value;
  const lista = APP.cartas.filter(c => (!n || c.naipe === n) && (!q || semAcento(c.nome + ' ' + c.normal + ' ' + c.invertido).includes(q)));
  $('#grade').innerHTML = lista.map(c => `<div class="gc" data-id="${c.id}">${imagemLeitura({...c,foto_acervo:APP.arteCartas?.[c.id]})}<div>${esc(c.nome)}</div></div>`).join('') || '<p class="vazio">Nada encontrado.</p>';
  $$('.gc').forEach(g => g.onclick = () => ficha(g.dataset.id));
}
$('#cBusca').oninput = () => APP.cartas && desenharGrade();
$('#cNaipe').onchange = () => APP.cartas && desenharGrade();
function ficha(id) {
  const c = APP.cartas.find(x => x.id === id), h = c.historico || {};
  const f = $('#ficha'); f.classList.remove('escondido');
  f.innerHTML = `<div class="ficha"><div>${imagemLeitura({...c,foto_acervo:APP.arteCartas?.[c.id]})}</div><div>
    <h2>${esc(c.nome)} <span class="tag">tarot:${esc(c.id)}</span></h2>${c.astro ? `<p class="sub">Golden Dawn: ${esc(c.astro)}</p>` : ''}${c.correspondencias ? `<p class="sub">${c.correspondencias.hebraica ? 'Letra hebraica: ' + esc(c.correspondencias.hebraica.letra) + ' ' + esc(c.correspondencias.hebraica.nome) + ' (valor ' + c.correspondencias.hebraica.valor + ') · ' : ''}Marselha: ${esc(c.correspondencias.escolas.marselha.nome)} ${esc(c.correspondencias.escolas.marselha.numero)} · Thoth: ${esc(c.correspondencias.escolas.thoth.nome)} ${esc(c.correspondencias.escolas.thoth.numero)}</p>` : ''}
    <p><b>Em pé:</b> ${esc(c.normal)}</p><p><b>Invertida:</b> ${esc(c.invertido)}</p>
    <table class="areas"><tr><th>Área</th><th>Em pé</th><th>Invertida</th></tr>${Object.entries(NOME_AREA).map(([k, n]) =>
      `<tr><td>${n}</td><td>${esc(c.areas[k])}</td><td>${esc(c.areas_inv[k])}</td></tr>`).join('')}</table>
    <p class="sub">Sentidos por área: ${esc(c.areas.fonte)}.</p>
    <p class="sub">Sim/não em pé: ${SN[c.sim_nao]}. Fonte: texto próprio a partir de Waite (1911, domínio público).</p>
    ${(h.sim || h.parte || h.nao) ? `<p class="sub">Nos seus retornos: fez sentido ${h.sim || 0}, em parte ${h.parte || 0}, não ${h.nao || 0}.</p>` : ''}
    <label>Seu sentido (em pé)</label><textarea id="msN" maxlength="500">${esc(c.meu_sentido)}</textarea>
    <label>Seu sentido (invertida)</label><textarea id="msI" maxlength="500">${esc(c.meu_invertido)}</textarea>
    <button class="btn" id="bMs">Salvar meu sentido</button></div></div>`;
  $('#bMs').onclick = () => seguro(async () => {
    await api('meu_sentido', {carta: id, invertida: false, texto: $('#msN').value});
    await api('meu_sentido', {carta: id, invertida: true, texto: $('#msI').value});
    c.meu_sentido = $('#msN').value.trim(); c.meu_invertido = $('#msI').value.trim();
    avisar('Seu sentido foi salvo.');
  });
  f.scrollIntoView({behavior: 'smooth', block: 'start'});
}

// ------------------------------------------------------------------ ASTRAL
APP.abrir.astral = async () => {
  await carregarInicio();
  $('#pLista').innerHTML = APP.ini.perfis.map(p => `<div class="lin-ret" data-id="${p.id}"><b>${esc(p.nome)}</b>
     <div class="sub">${p.nascimento ? esc(p.nascimento) + (p.hora ? ' · ' + esc(p.hora) : ' · sem hora') : 'sem data de nascimento'}${p.mao ? ' · mão ' + esc(p.mao) : ''}${p.baralho_padrao && (APP.ini.baralhos || {})[p.baralho_padrao] ? ' · baralho ' + esc(APP.ini.baralhos[p.baralho_padrao].nome) : ''}</div></div>`).join('');
  $('#pBar').innerHTML = '<option value="">automático (completo de 78)</option>' + Object.entries(APP.ini.baralhos || {}).map(([k, t]) => `<option value="${k}">${esc(t.nome)}</option>`).join('');
  $$('#pLista .lin-ret').forEach(d => d.onclick = () => verAstral(d.dataset.id));
};
$('#bPessoa').onclick = () => seguro(async () => {
  const r = await api('salvar_pessoa', {dados: {id: $('#pId').value, nome: $('#pNome').value, nascimento: $('#pNasc').value, hora: $('#pHora').value, mao: $('#pMao').value, baralho_padrao: $('#pBar').value}});
  $('#pNome').value = $('#pNasc').value = $('#pHora').value = $('#pId').value = $('#pMao').value = $('#pBar').value = '';
  avisar('Salvo.'); await APP.abrir.astral(); verAstral(r.pessoa);
});
async function verAstral(id) {
  const p = APP.ini.perfis.find(x => x.id === id);
  $('#pId').value = id; $('#pNome').value = p ? p.nome : ''; $('#pNasc').value = p ? p.nascimento : ''; $('#pHora').value = p ? p.hora : ''; $('#pMao').value = p ? (p.mao || '') : ''; $('#pBar').value = p ? (p.baralho_padrao || '') : '';
  if (p && !p.nascimento) { $('#astralRes').innerHTML = `<h2>${esc(p.nome)}</h2><p class="vazio">Escreva a data de nascimento ao lado e salve.</p>`; return; }
  const x = await seguro(() => api('astral', {dados: {pessoa: id}}));
  if (!x) return;
  const bloco = (titulo, a, m) => `<h3>${titulo}</h3><div class="leitura">${htmlItem(Object.assign({}, a, {posicao: 'Arcano maior do signo'}), 0)}${htmlItem(Object.assign({}, m, {posicao: 'Arcano menor do decanato'}), 1)}</div>`;
  $('#astralRes').innerHTML = `<h2>${esc(x.pessoa)}</h2>
    <p>Sol em <b>${esc(x.natal.signo)}</b> ${esc(x.natal.grau)} · ${x.natal.decanato}º decanato (regente ${esc(x.natal.regente)}).</p>
    ${x.natal.aviso ? `<p class="aviso">${esc(x.natal.aviso)}</p>` : ''}
    ${bloco('Cartas do nascimento', x.maior, x.menor)}
    ${bloco(`Céu de hoje: Sol em ${esc(x.hoje.signo)} ${esc(x.hoje.grau)}`, x.hoje_maior, x.hoje_menor)}
    <p class="aviso">Correspondências da tradição Golden Dawn (as fontes discordam em detalhes). Posição do Sol: ${esc(x.natal.fonte)}.</p>
    ${id !== 'doug' ? '<button class="btn s" id="bApagaP">Apagar esta pessoa</button>' : ''}`;
  if ($('#bApagaP')) $('#bApagaP').onclick = () => { const motivo = prompt('Apagar ' + x.pessoa + '? Escreva o motivo (fica registrado). As leituras antigas continuam no histórico.'); if (motivo) seguro(async () => { await api('apagar_pessoa', {id, motivo}); $('#astralRes').innerHTML = '<p class="vazio">Pessoa apagada.</p>'; APP.abrir.astral(); }); };
}

// ------------------------------------------------------------------ botão "📱 Celular" (07/12): painel com QR, endereço e PIN da vez; só no PC
// (no celular a ação volta 403 e o botão nem aparece). A peça é a comum: _COMUM\CELULAR\painel_celular.js.
async function celularInfo() {
  if (window.TARO_WEB) throw new Error('Disponível somente no computador instalado.');
  const r = await fetch('/api/taro', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({acao: 'celular_info', perfil: APP.perfil})});
  const j = await r.json().catch(() => ({erro: 'resposta inválida'}));
  if (!r.ok) { const e = new Error(j.erro || ('erro ' + r.status)); e.status = r.status; throw e; }
  return j;
}
(() => {
  const b = $('#bCelular'); if (!b) return;
  b.onclick = () => {
    modal('<div id="caixaCelular"></div><div class="linha"><button class="btn s" onclick="fecharModal()">Fechar</button></div>');
    if (window.montarPainelCelular) window.montarPainelCelular($('#caixaCelular'), celularInfo);
  };
  celularInfo().then(() => { b.hidden = false; }, () => { b.hidden = true; });      // 403 (celular) ou qualquer falha: o botão fica escondido
})();

APP.abrir.tiragens = async () => { if (!APP.ini) await carregarInicio(); const l=await api('bib_lista'); const e=$('#fAcervo'); e.innerHTML='<option value="">Tarô padrão</option>'+l.baralhos.filter(b=>['tarot78','maiores22'].includes(b.modelo)).map(b=>`<option value="${esc(b.nome)}">${esc(b.titulo||b.nome)}</option>`).join('');e.value=l.padrao||'';e.dataset.carregado='1'; };
window.addEventListener('DOMContentLoaded', () => seguro(async () => { await window.TaroOrientacao.aguardar(); await carregarInicio(); abrirAba('inicio'); if (window.carregarPontos) carregarPontos(); if (window.carregarPlaylist) carregarPlaylist(); if (window.abrirAbertura) { await window.TaroOrientacao.aguardar(); abrirAbertura(); } }));
