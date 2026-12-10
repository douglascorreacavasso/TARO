// TARÔ · Abertura revisada (08/12/2026).
// Cartas grandes vêm girando dos dois lados, passam em profundidades diferentes,
// se alinham no centro e abrem em leque antes da pergunta.
'use strict';
const ABERTURA = {fase: 0};
function abrirAbertura() {
  if (document.getElementById('abertura')) return;
  document.body.classList.add('abertura-on');
  const verso = (APP.ini && APP.ini.verso) || '';
  const N = 16;
  const cartas = Array.from({length: N}, (_, i) => {
    const left = i % 2 === 0;
    const sx = left ? (-72 - Math.random() * 26) : (72 + Math.random() * 26);
    const sy = -22 + Math.random() * 44;
    const scale = (.72 + Math.random() * .7).toFixed(2);
    const spin = Math.round((left ? 1 : -1) * (300 + Math.random() * 700));
    const depth = (i - (N - 1) / 2) * 7.6;
    const far = (Math.random() * 2 - 1) * 80;
    return `<div class="voa" style="--sx:${sx}vw;--sy:${sy}vh;--spin:${spin}deg;--scale0:${scale};--leque:${depth}deg;--depth:${far}px;--d:${(i * 0.08).toFixed(2)}s">${verso}</div>`;
  }).join('');
  const el = document.createElement('div');
  el.id = 'abertura';
  el.innerHTML = `<div class="ab-cartas"><div class="ab-baralho-centro"></div>${cartas}</div>
    <div class="ab-titulo"><span class="ab-estrela">✦</span><h1>TARÔ</h1><p>o que as cartas querem mostrar?</p></div>
    <form class="ab-pergunta" id="abForm" autocomplete="off">
      <label for="abTxt">Qual é a sua pergunta?</label>
      <input id="abTxt" maxlength="300" placeholder="escreva ou fale a sua pergunta…">
      <label class="caixinha ab-treino"><input type="checkbox" id="abTreino"> treino (a tiragem entra como treino, com a resposta correta para conferir)</label>
      <div class="ab-botoes">
        <button type="submit" class="btn ouro" data-ir="mesa">✦ Jogar as cartas</button>
        <button type="button" class="btn s" data-ir="tiragens">Escolher tiragem</button>
        <button type="button" class="btn s" data-ir="treino">◎ Treino medido</button>
      </div>
      <button type="button" class="ab-pular" data-ir="">entrar sem pergunta</button>
    </form>
    <button class="ab-pular canto" id="abPula" title="Pular (Esc)">pular ›</button>`;
  document.body.appendChild(el);
  window.TaroBrisa?.();
  ABERTURA.fase = 1;
  const mostrarPergunta = () => {
    if (ABERTURA.fase >= 2) return;
    ABERTURA.fase = 2;
    el.classList.add('pergunta');
    setTimeout(() => {
      const i = document.getElementById('abTxt');
      if (i && !window.TaroOrientacao?.mobile) i.focus();
    }, 350);
  };
  ABERTURA.t = setTimeout(mostrarPergunta, 5100);
  el.addEventListener('pointerdown', e => { if (ABERTURA.fase === 1 && !e.target.closest('form')) mostrarPergunta(); });
  document.getElementById('abPula').onclick = () => (ABERTURA.fase === 1 ? mostrarPergunta() : fecharAbertura(''));
  const ir = destino => {
    APP.mesaTreino = destino === 'mesa' && document.getElementById('abTreino').checked;
    fecharAbertura(destino, document.getElementById('abTxt').value.trim());
  };
  el.querySelector('#abForm').onsubmit = e => { e.preventDefault(); ir('mesa'); };
  el.querySelectorAll('[data-ir]').forEach(b => { if (b.type !== 'submit') b.onclick = () => ir(b.dataset.ir); });
  ABERTURA.teclas = e => {
    if (e.key === 'Escape') { e.preventDefault(); ABERTURA.fase === 1 ? mostrarPergunta() : fecharAbertura(''); }
    else if (ABERTURA.fase === 1 && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); mostrarPergunta(); }
  };
  document.addEventListener('keydown', ABERTURA.teclas, true);
}
function fecharAbertura(destino, pergunta = '') {
  const el = document.getElementById('abertura');
  if (!el) return;
  clearTimeout(ABERTURA.t);
  document.removeEventListener('keydown', ABERTURA.teclas, true);
  el.classList.add('saindo');
  document.body.classList.remove('abertura-on');
  setTimeout(() => el.remove(), 700);
  if (destino === 'mesa') MESA.foco = true;
  ABERTURA.fase = 3;
  if (pergunta && destino === 'mesa') APP.perguntaInicial = pergunta;
  if (pergunta && destino === 'tiragens') { const f = $('#fPergunta'); if (f) f.value = pergunta; }
  if (destino === 'tiragens') { abrirAba('tiragens'); }
  else if (destino) abrirAba(destino);
}
