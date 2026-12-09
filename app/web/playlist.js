// TARÔ · Playlist de fundo com corte e colagem simples (feedback do doug, 02/12/2026). Claude.
// Cortar = escolher onde o trecho começa e termina (o arquivo original não muda). Colar = pôr os trechos em fila; eles tocam um
// depois do outro, com entrada e saída suaves, e a fila repete se "repetir" estiver ligado. O botão ♫ do topo liga e desliga o fundo.
'use strict';
const PLAY = {lista: {trechos: [], repetir: true, volume: 0.5, ligada: false}, musicas: [], i: 0, audio: new Audio(), tocando: false, rampa: null, prev: new Audio()};
const SUAVE_S = 0.8;
PLAY.audio.preload = 'auto';
const urlMusica = a => {const u='/musica/' + encodeURIComponent(a);return window.TARO_WEB?TaroWeb.media(u):u;};
const fmtT = s => { s = Math.max(0, +s || 0); return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`; };

(() => {
  const b = document.createElement('button');
  b.id = 'bMusica'; b.className = 'b musica-topo'; b.title = 'Música de fundo: tocar ou parar (a aba Música corta e cola os trechos)'; b.textContent = '♫';
  b.onclick = () => { if (!PLAY.lista.trechos.length) return abrirAba('musica'); PLAY.tocando ? pararFundo() : tocarFundo(); };
  document.querySelector('.fita').insertBefore(b, document.getElementById('bLetra'));
})();
async function carregarPlaylist() {
  try { const r = await api('musicas'); PLAY.musicas = r.musicas; PLAY.pasta = r.pasta; PLAY.lista = r.lista; } catch (e) { /* sem músicas ainda */ }
  if (PLAY.lista.ligada && PLAY.lista.trechos.length && !PLAY.tocando) {
    // o navegador só deixa tocar depois do primeiro toque do doug na janela
    const comecar = () => { document.removeEventListener('pointerdown', comecar, true); document.removeEventListener('keydown', comecar, true); if (PLAY.lista.ligada && !PLAY.tocando) tocarFundo(); };
    document.addEventListener('pointerdown', comecar, true); document.addEventListener('keydown', comecar, true);
  }
}
function volumeAlvo() { const t = PLAY.lista.trechos[PLAY.i]; return Math.max(0, Math.min(1, PLAY.lista.volume * (t ? t.volume : 1))); }
function rampa(de, para, s, depois) {
  clearInterval(PLAY.rampa);
  const a = PLAY.audio, t0 = performance.now();
  a.volume = de;
  PLAY.rampa = setInterval(() => { const k = Math.min(1, (performance.now() - t0) / (s * 1000)); a.volume = de + (para - de) * k; if (k >= 1) { clearInterval(PLAY.rampa); if (depois) depois(); } }, 40);
}
function tocarTrecho(i) {
  const L = PLAY.lista.trechos;
  if (!L.length) return pararFundo();
  if (i >= L.length) { if (!PLAY.lista.repetir) return pararFundo(); i = 0; }
  PLAY.i = i;
  const t = L[i], a = PLAY.audio;
  a.onloadedmetadata = () => { a.currentTime = t.inicio || 0; a.play().then(() => rampa(0, volumeAlvo(), SUAVE_S)).catch(() => avisar('Clique na janela para a música começar.', true)); };
  a.onended = () => tocarTrecho(PLAY.i + 1);
  a.ontimeupdate = () => {
    const fim = t.fim || a.duration;
    if (!PLAY.saindo && fim && a.currentTime >= fim - SUAVE_S) { PLAY.saindo = true; rampa(a.volume, 0, SUAVE_S, () => { PLAY.saindo = false; tocarTrecho(PLAY.i + 1); }); }
    const el = $('#plAgora'); if (el) el.textContent = `${t.nome || t.arquivo} · ${fmtT(a.currentTime)} (${fmtT(t.inicio)}–${fmtT(fim)})`;
  };
  PLAY.saindo = false;
  a.src = urlMusica(t.arquivo);
  marcarTopo();
}
function tocarFundo() { PLAY.tocando = true; tocarTrecho(PLAY.i < PLAY.lista.trechos.length ? PLAY.i : 0); marcarTopo(); }
function pararFundo() { PLAY.tocando = false; rampa(PLAY.audio.volume, 0, 0.4, () => PLAY.audio.pause()); marcarTopo(); }
function marcarTopo() { const b = $('#bMusica'); if (b) { b.classList.toggle('on', PLAY.tocando); b.textContent = PLAY.tocando ? '♫ ❚❚' : '♫'; } }
async function salvarPlaylist(msg) {
  PLAY.lista = await api('playlist_salvar', {dados: PLAY.lista});
  if (msg) avisar(msg);
}

// ------------------------------------------------------------------ aba Música
APP.abrir.musica = async () => { await carregarPlaylist(); desenharMusica(); };
function desenharMusica() {
  const L = PLAY.lista;
  $('#aba-musica').innerHTML = `<div class="duas">
   <div class="vidro painel form"><h2>♫ Cortar um trecho</h2>
     <p class="sub">As músicas ficam em <b>${esc(PLAY.pasta || 'MUSICAS')}</b>. Ponha os arquivos lá ou envie por aqui (mp3, ogg, wav, m4a, flac).</p>
     <label class="btn s" style="cursor:pointer">＋ Enviar músicas<input type="file" id="plEnviar" accept="audio/*" multiple hidden></label>
     <label>Música</label><select id="plArq">${PLAY.musicas.length ? PLAY.musicas.map(m => `<option>${esc(m.arquivo)}</option>`).join('') : '<option value="">(nenhuma música na pasta)</option>'}</select>
     <audio id="plPrev" controls preload="metadata" style="width:100%;margin-top:.6rem"></audio>
     <div class="corte"><div class="corte-barra" id="plBarra"><i id="plFaixa"></i><b id="plCursor"></b></div>
       <div class="linha entre"><span>Início <input id="plIni" type="number" min="0" step="0.5" value="0" style="min-width:6rem;width:6rem"> s</span>
         <span>Fim <input id="plFim" type="number" min="0" step="0.5" value="" placeholder="até o fim" style="min-width:6rem;width:7rem"> s</span></div>
       <div class="linha"><button class="btn s" id="plMarcaIni">⟦ marcar início agora</button><button class="btn s" id="plMarcaFim">marcar fim agora ⟧</button><button class="btn s" id="plOuvir">▶ ouvir o trecho</button></div>
       <label>Nome do trecho (opcional)</label><input id="plNome" maxlength="60" placeholder="ex.: abertura calma">
       <label>Volume deste trecho</label><input id="plVol" type="range" min="0" max="1" step="0.05" value="1">
       <button class="btn grande" id="plColar">✂ Colar na playlist</button></div></div>
   <div class="vidro painel"><div class="linha entre"><h2>Playlist de fundo (colagem)</h2><button class="btn${PLAY.tocando ? ' s' : ''}" id="plTocar">${PLAY.tocando ? '❚❚ Parar' : '▶ Tocar'}</button></div>
     <p class="sub" id="plAgora">${PLAY.tocando ? '' : 'parada'}</p>
     <div class="linha"><label class="caixinha"><input type="checkbox" id="plRep"${L.repetir ? ' checked' : ''}> repetir a fila</label>
       <label class="caixinha"><input type="checkbox" id="plLig"${L.ligada ? ' checked' : ''}> tocar sempre ao abrir o programa</label>
       <span>Volume geral <input id="plVolG" type="range" min="0" max="1" step="0.05" value="${L.volume}" style="min-width:8rem;width:9rem"></span></div>
     <ol class="fila-trechos">${L.trechos.map((t, i) => `<li class="${PLAY.tocando && PLAY.i === i ? 'agora' : ''}"><div><b>${esc(t.nome || t.arquivo)}</b><small>${esc(t.arquivo)} · ${fmtT(t.inicio)} → ${t.fim ? fmtT(t.fim) : 'fim'} · volume ${Math.round(t.volume * 100)}%</small></div>
       <span class="linha"><button class="opc" data-t="tocar" data-i="${i}" title="tocar a partir daqui">▶</button><button class="opc" data-t="sobe" data-i="${i}" title="subir">↑</button><button class="opc" data-t="desce" data-i="${i}" title="descer">↓</button>
       <button class="opc" data-t="dup" data-i="${i}" title="duplicar">⧉</button><button class="opc" data-t="tira" data-i="${i}" title="tirar da fila">✕</button></span></li>`).join('') || '<p class="sub">Corte um trecho à esquerda e cole aqui. Pode colar vários pedaços da mesma música ou de músicas diferentes.</p>'}</ol></div></div>`;
  const prev = $('#plPrev');
  const carregar = () => { const a = $('#plArq').value; if (a) prev.src = urlMusica(a); };
  $('#plArq').onchange = () => { $('#plIni').value = 0; $('#plFim').value = ''; carregar(); };
  carregar();
  const barra = () => {
    const d = prev.duration || 0; if (!d) return;
    const ini = +$('#plIni').value || 0, fim = +$('#plFim').value || d;
    $('#plFaixa').style.left = (ini / d * 100) + '%'; $('#plFaixa').style.width = (Math.max(0, fim - ini) / d * 100) + '%';
    $('#plCursor').style.left = (prev.currentTime / d * 100) + '%';
  };
  prev.ontimeupdate = () => { barra(); if (PLAY.ouvindo && $('#plFim').value && prev.currentTime >= +$('#plFim').value) { prev.pause(); PLAY.ouvindo = false; } };
  prev.onloadedmetadata = barra;
  $('#plIni').oninput = $('#plFim').oninput = barra;
  $('#plBarra').onpointerdown = e => { const r = e.currentTarget.getBoundingClientRect(); if (prev.duration) prev.currentTime = (e.clientX - r.left) / r.width * prev.duration; };
  $('#plMarcaIni').onclick = () => { $('#plIni').value = prev.currentTime.toFixed(1); barra(); };
  $('#plMarcaFim').onclick = () => { $('#plFim').value = prev.currentTime.toFixed(1); barra(); };
  $('#plOuvir').onclick = () => { if (PLAY.tocando) pararFundo(); prev.currentTime = +$('#plIni').value || 0; PLAY.ouvindo = true; prev.play(); };
  $('#plColar').onclick = () => seguro(async () => {
    const a = $('#plArq').value; if (!a) throw new Error('Ponha uma música na pasta primeiro.');
    const ini = +$('#plIni').value || 0, fim = $('#plFim').value ? +$('#plFim').value : null;
    if (fim !== null && fim <= ini + 0.4) throw new Error('O fim tem de vir depois do início.');
    PLAY.lista.trechos.push({arquivo: a, inicio: ini, fim, volume: +$('#plVol').value, nome: $('#plNome').value.trim()});
    await salvarPlaylist('Trecho colado na playlist.'); desenharMusica();
  });
  $('#plEnviar').onchange = e => seguro(async () => {
    for (const f of e.target.files) {
      avisar('Enviando ' + f.name + '…');
      const b64 = await new Promise((ok, erro) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => erro(new Error('não consegui abrir ' + f.name)); r.readAsDataURL(f); });
      await api('musica_enviar', {arquivo: f.name, base64: b64});
    }
    avisar('Músicas enviadas.'); await APP.abrir.musica();
  });
  $('#plTocar').onclick = () => { PLAY.tocando ? pararFundo() : (PLAY.lista.trechos.length ? tocarFundo() : avisar('A playlist está vazia.', true)); desenharMusica(); };
  $('#plRep').onchange = () => seguro(async () => { PLAY.lista.repetir = $('#plRep').checked; await salvarPlaylist(); });
  $('#plLig').onchange = () => seguro(async () => { PLAY.lista.ligada = $('#plLig').checked; await salvarPlaylist(PLAY.lista.ligada ? 'A música toca ao abrir o programa (depois do primeiro clique).' : ''); });
  $('#plVolG').oninput = () => { PLAY.lista.volume = +$('#plVolG').value; if (PLAY.tocando) PLAY.audio.volume = volumeAlvo(); clearTimeout(PLAY.tv); PLAY.tv = setTimeout(() => seguro(() => salvarPlaylist()), 500); };
  $$('.fila-trechos [data-t]').forEach(b => b.onclick = () => seguro(async () => {
    const i = +b.dataset.i, T = PLAY.lista.trechos;
    if (b.dataset.t === 'tocar') { PLAY.tocando = true; tocarTrecho(i); return desenharMusica(); }
    if (b.dataset.t === 'sobe' && i > 0) [T[i - 1], T[i]] = [T[i], T[i - 1]];
    if (b.dataset.t === 'desce' && i < T.length - 1) [T[i + 1], T[i]] = [T[i], T[i + 1]];
    if (b.dataset.t === 'dup') T.splice(i + 1, 0, Object.assign({}, T[i]));
    if (b.dataset.t === 'tira') T.splice(i, 1);
    await salvarPlaylist(); desenharMusica();
  }));
}
