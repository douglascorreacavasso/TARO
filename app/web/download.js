'use strict';
window.addEventListener('DOMContentLoaded',()=>{
 if(!window.TARO_WEB || window.TaroOrientacao.mobile)return;
 const b=document.createElement('button');b.className='b';b.id='taroDownload';b.textContent='⬇ Baixar programa';document.querySelector('.fita').append(b);
 b.onclick=()=>seguro(async()=>{
  b.disabled=true;try{
  const m={instaladores:{}};
  try{const r=await fetch('./release.json',{cache:'no-store'});if(r.ok)Object.assign(m,await r.json());}catch(_){}
  m.instaladores=m.instaladores||{};
  if(location.hostname.endsWith('.github.io')){
   const owner=location.hostname.split('.')[0], first=location.pathname.split('/').filter(Boolean)[0],repo=first&&first!=='app'?first:owner+'.github.io';
   try{const rr=await fetch('https://api.github.com/repos/'+encodeURIComponent(owner)+'/'+encodeURIComponent(repo)+'/releases/latest');if(rr.ok){const rel=await rr.json();for(const a of rel.assets||[]){const match=a.name.match(/^TARO-(windows|linux|macos)-(x64|arm64)(?:-setup)?\.(?:exe|sh|pkg)$/);if(match&&a.browser_download_url?.startsWith('https://github.com/'))m.instaladores[match[1]+'-'+match[2]]=a.browser_download_url;}}}catch(e){console.warn('Release indisponível',e);}
  }
  const p=navigator.userAgentData?.platform||navigator.platform||navigator.userAgent||'';const os=/win/i.test(p)?'windows':/mac/i.test(p)?'macos':/linux/i.test(p)?'linux':'';
  let hi=null;try{hi=await navigator.userAgentData?.getHighEntropyValues?.(['architecture','bitness']);}catch(_){}
  const arq=hi?.architecture==='arm'&&hi?.bitness==='64'?'arm64':hi?.architecture==='x86'&&hi?.bitness==='64'?'x64':/aarch64|arm64/i.test(p)?'arm64':/x86_64|win64|amd64/i.test(p)?'x64':'';
  const valido=u=>{try{const x=new URL(u,location.href);return x.protocol==='https:'&&(x.hostname==='github.com'||x.origin===location.origin);}catch(_){return false;}};
  const direto=m.instaladores[os+'-'+arq];if(direto&&valido(direto)){location.assign(direto);return;}
  const entries=Object.entries(m.instaladores).filter(([k,u])=>u&&valido(u)&&/^(windows|linux|macos)-(x64|arm64)$/.test(k)).sort((a,b)=>Number(b[0].startsWith(os+'-'))-Number(a[0].startsWith(os+'-')));
  modal('<h2>Baixar TARÔ</h2><p>Confirme a versão para seu computador. A versão web continua disponível.</p><p>Detectado: '+esc(os||'não identificado')+' '+esc(arq||'(arquitetura não informada)')+'</p><p>Windows: 10/11 x64. Linux e macOS: conforme os pacotes publicados.</p><div id="opInst"></div>');
  const list=document.getElementById('opInst');for(const [k,url] of entries){const a=document.createElement('a');a.className='btn';a.textContent=k;a.href=url;list.append(a,document.createElement('br'));}if(!list.children.length)list.textContent='Instaladores ainda não publicados. Continue usando a edição online.';
  }finally{b.disabled=false;}
 });
});
