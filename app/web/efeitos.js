// TARÔ · efeitos complementares revisados (08/12/2026).
// Remove os focos estranhos de vento e deixa só um leve véu no feltro da mesa.
'use strict';
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  window.ventoTaro = (pai, cfg, estilo = {}, primeiro = false) => {
    if (!pai || typeof window.iniciarVentoCIS !== 'function') return null;
    const c = document.createElement('canvas');
    c.className = 'vento-fx vento-taro';
    c.setAttribute('aria-hidden', 'true');
    c.dataset.tipo = cfg.tipo;
    c.dataset.vento = JSON.stringify(Object.assign({tons: true}, cfg));
    Object.assign(c.style, {position: 'absolute', inset: '0', width: '100%', height: '100%'}, estilo);
    primeiro ? pai.prepend(c) : pai.appendChild(c);
    window.iniciarVentoCIS(pai);
    return c;
  };
  const fundo = document.createElement('div');
  fundo.id = 'ventoFundo';
  fundo.setAttribute('aria-hidden', 'true');
  fundo.innerHTML = '<i class="fumaca f1"></i><i class="fumaca f2"></i><i class="fumaca f3"></i>';
  document.body.prepend(fundo);
  const fita=document.querySelector('.fita');if(fita){const estrelas=document.createElement('div');estrelas.className='estrelas-topo';estrelas.setAttribute('aria-hidden','true');for(let i=0;i<9;i++){const e=document.createElement('i');e.textContent='★';e.style.setProperty('--y',(12+Math.random()*70)+'%');e.style.setProperty('--d',(-Math.random()*32)+'s');e.style.setProperty('--t',(25+Math.random()*16)+'s');e.style.setProperty('--s',(7+Math.random()*7)+'px');estrelas.append(e);}fita.prepend(estrelas);}


})();
