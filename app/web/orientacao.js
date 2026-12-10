'use strict';
window.TaroOrientacao=(()=>{
 const mobile=document.body.classList.contains('celular-vinculado') || /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || (navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1) || (matchMedia('(pointer: coarse)').matches && Math.min(screen.width,screen.height)<700);
 if(mobile) document.body.classList.add('modo-mobile');
 return {mobile,aguardar:()=>Promise.resolve()};
})();
