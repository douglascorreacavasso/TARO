// TARÔ · Menu de bolinhas pela esquerda (feedback do doug, 02/12/2026). Claude.
// As bolinhas sobem devagar do pé da tela até o lugar delas e ficam flutuando; atrás delas, estrelinhas pulsantes e poeira cósmica continuam subindo (06/12: trocou as bolhas por estrelas).
// Cartas, Tiragens, Baralhos e Treino em cima (pedido do doug); depois Mesa, Dado, Pontos, Música e "Mais" (mostra todas as abas antigas).
'use strict';
const BOLINHAS = [
  ['mesa', '✦', 'Mesa'], ['cartas', '🂠', 'Cartas'], ['tiragens', '☾', 'Tiragens'], ['biblioteca', '❖', 'Baralhos'], ['treino', '◎', 'Treino'],
  ['dado', '⚅', 'Dado'], ['pontos', '★', 'Pontos'], ['musica', '♫', 'Música'], ['_mais', '☰', 'Mais']];
(() => {
  const extras = [['inicio','⌂','Início'],['agenda','▦','Agenda'],['precisao','◉','Precisão'],['baralhos','▤','Acervo'],['conversoes','⇄','Conversões'],['aulas','✎','Aulas'],['exercicios','◇','Exercícios'],['numeros','#','Números'],['astral','☉','ASTRAL'],['config','⚙','Config.'],['ajuda','?','Instrução']];
  const nav = document.createElement('nav');
  nav.id = 'bolinhas'; nav.setAttribute('aria-label', 'Menu');
  nav.innerHTML = `<div class="bolhinhas" aria-hidden="true">${Array.from({length: 14}, (_, i) =>
      `<i class="est ${i % 3 === 0 ? 'est-o' : ''}" style="--x:${(Math.random() * 92).toFixed(0)}%;--t:${(18 + Math.random() * 18).toFixed(1)}s;--d:${(-Math.random() * 24).toFixed(1)}s;--s:${(7 + Math.random() * 9).toFixed(0)}px;--p:${(2.6 + Math.random() * 3.2).toFixed(1)}s">${i % 4 === 0 ? '✧' : '✦'}</i>`).join('')}</div>` +
    BOLINHAS.map(([aba, ic, nome], i) => `<button class="bolinha" data-bol="${aba}" style="--i:${i}" title="${nome}"><span class="bi">${ic}</span><span class="bn">${nome}</span></button>`).join('');
  const second=document.createElement('nav'); second.id='bolinhasExtras'; second.hidden=true; second.setAttribute('aria-label','Mais opções');
  second.innerHTML=extras.map(([aba,ic,nome])=>`<button class="bolinha" data-bol="${aba}" title="${nome}"><span class="bi">${ic}</span><span class="bn">${nome}</span></button>`).join('');
  document.body.append(nav,second);
  const mais=nav.querySelector('[data-bol="_mais"]'); mais.setAttribute('aria-expanded','false'); mais.setAttribute('aria-controls',second.id);
  const marcar=()=>document.querySelectorAll('[data-bol]').forEach(b=>b.classList.toggle('on',b.dataset.bol===APP.aba || (b===mais&&!second.hidden)));
  second.querySelectorAll('button').forEach(b=>b.onclick=()=>{abrirAba(b.dataset.bol);marcar();});
  nav.querySelectorAll('.bolinha').forEach(b => b.onclick = () => {
    if (b.dataset.bol === '_mais') { second.hidden=!second.hidden; document.body.classList.toggle('mais-bolinhas',!second.hidden); mais.setAttribute('aria-expanded',String(!second.hidden)); marcar(); return; }
    abrirAba(b.dataset.bol);
  });
  document.body.classList.add('v2');
  // marca a bolinha da aba aberta

  const orig = window.abrirAba;
  window.abrirAba = function (nome) { orig(nome); marcar(); };
})();
