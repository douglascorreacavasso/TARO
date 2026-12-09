// TARÔ · Menu de bolinhas pela esquerda (feedback do doug, 02/12/2026). Claude.
// As bolinhas sobem devagar do pé da tela até o lugar delas e ficam flutuando; atrás delas, estrelinhas pulsantes e poeira cósmica continuam subindo (06/12: trocou as bolhas por estrelas).
// Cartas, Tiragens, Baralhos e Treino em cima (pedido do doug); depois Mesa, Dado, Pontos, Música e "Mais" (mostra todas as abas antigas).
'use strict';
const BOLINHAS = [
  ['mesa', '✦', 'Mesa'], ['cartas', '🂠', 'Cartas'], ['tiragens', '☾', 'Tiragens'], ['biblioteca', '❖', 'Baralhos'], ['treino', '◎', 'Treino'],
  ['dado', '⚅', 'Dado'], ['pontos', '★', 'Pontos'], ['musica', '♫', 'Música'], ['_mais', '☰', 'Mais']];
(() => {
  const nav = document.createElement('nav');
  nav.id = 'bolinhas'; nav.setAttribute('aria-label', 'Menu');
  nav.innerHTML = `<div class="bolhinhas" aria-hidden="true">${Array.from({length: 14}, (_, i) =>
      `<i class="est ${i % 3 === 0 ? 'est-o' : ''}" style="--x:${(Math.random() * 92).toFixed(0)}%;--t:${(18 + Math.random() * 18).toFixed(1)}s;--d:${(-Math.random() * 24).toFixed(1)}s;--s:${(7 + Math.random() * 9).toFixed(0)}px;--p:${(2.6 + Math.random() * 3.2).toFixed(1)}s">${i % 4 === 0 ? '✧' : '✦'}</i>`).join('')}</div>` +
    BOLINHAS.map(([aba, ic, nome], i) => `<button class="bolinha" data-bol="${aba}" style="--i:${i}" title="${nome}"><span class="bi">${ic}</span><span class="bn">${nome}</span></button>`).join('');
  document.body.appendChild(nav);
  nav.querySelectorAll('.bolinha').forEach(b => b.onclick = () => {
    if (b.dataset.bol === '_mais') { document.body.classList.toggle('mostrar-abas'); b.classList.toggle('on', document.body.classList.contains('mostrar-abas')); return; }
    abrirAba(b.dataset.bol);
  });
  document.body.classList.add('v2');
  // marca a bolinha da aba aberta
  const marcar = () => nav.querySelectorAll('.bolinha').forEach(b => b.classList.toggle('on', b.dataset.bol === APP.aba || (b.dataset.bol === '_mais' && document.body.classList.contains('mostrar-abas'))));
  const orig = window.abrirAba;
  window.abrirAba = function (nome) { orig(nome); marcar(); };
})();
