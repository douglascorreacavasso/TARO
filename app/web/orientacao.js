'use strict';
window.TaroOrientacao=(()=>{
 const mobile=document.body.classList.contains('celular-vinculado') || /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || (navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1) || (matchMedia('(pointer: coarse)').matches && Math.min(screen.width,screen.height)<700);
 if(mobile) document.body.classList.add('modo-mobile');
 const mq=matchMedia('(orientation: landscape)');
 const landscape=()=>screen.orientation?.type ? screen.orientation.type.startsWith('landscape') : (typeof window.orientation==='number' ? Math.abs(window.orientation)===90 : mq.matches);
 let pending=null,monitorar=false,cancelar=null;
 const padraoObrigatorio=()=>{
  if(document.body.classList.contains('paisagem-obrigatoria'))return true;
  try{return new URLSearchParams(window.location?.search||'').get('paisagem')==='1';}catch{return false;}
 };
 async function lock(){try{if(screen.orientation?.lock)await screen.orientation.lock('landscape');}catch(_){}
 }
 function aguardar(opcoes={}){
  const exigir=opcoes===true || opcoes?.paisagem===true || padraoObrigatorio();
  if(!mobile||!exigir||landscape())return Promise.resolve();
  if(pending)return pending;
  pending=new Promise(resolve=>{
   const el=document.createElement('div');el.id='girarTaro';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-labelledby','girarTitulo');
   el.innerHTML='<span class="girar-icone" aria-hidden="true">▯</span><h1 id="girarTitulo">Vire o celular para usar</h1><p>Gire o aparelho de lado. A abertura começa em paisagem.</p><button class="btn ouro">Girar / tela cheia</button>';
   document.body.append(el);
   const ocultados=[...document.body.children].filter(e=>e!==el&&!['SCRIPT','STYLE','LINK'].includes(e.tagName)&&!e.inert);
   ocultados.forEach(e=>e.inert=true);
   let finalizado=false;
   const concluir=()=>{if(finalizado)return;finalizado=true;window.removeEventListener('resize',done);window.removeEventListener('orientationchange',done);screen.orientation?.removeEventListener?.('change',done);mq.removeEventListener?.('change',done);el.remove();ocultados.forEach(e=>e.inert=false);pending=null;cancelar=null;requestAnimationFrame(()=>requestAnimationFrame(resolve));};
   const done=()=>{if(landscape())concluir();};cancelar=concluir;
   el.querySelector('button').onclick=async()=>{try{await document.documentElement.requestFullscreen?.();}catch(_){}await lock();done();};
   window.addEventListener('resize',done);window.addEventListener('orientationchange',done);screen.orientation?.addEventListener?.('change',done);mq.addEventListener?.('change',done);lock();done();
  });
  return pending;
 }
 function ativarPaisagem(sim=true){monitorar=Boolean(sim);if(monitorar){document.body.classList.add('paisagem-obrigatoria');return aguardar({paisagem:true});}document.body.classList.remove('paisagem-obrigatoria');cancelar?.();return Promise.resolve();}
 if(mobile){const conferir=()=>{if(monitorar||padraoObrigatorio())aguardar({paisagem:true});};window.addEventListener('resize',conferir);window.addEventListener('orientationchange',conferir);screen.orientation?.addEventListener?.('change',conferir);mq.addEventListener?.('change',conferir);}
 return {mobile,aguardar,ativarPaisagem,emPaisagem:landscape};
})();
