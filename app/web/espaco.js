// TARÔ · Céu místico revisado (08/12/2026).
// Fundo com estrelas espaciais, brilhos dourados e movimentos em direções variadas.
// Também dispara uma única brisa mágica de lado a lado; depois ficam só os cintilantes contínuos.
'use strict';
(() => {
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cv = document.createElement('canvas');
  cv.id = 'ceu';
  cv.setAttribute('aria-hidden', 'true');
  document.body.prepend(cv);
  const g = cv.getContext('2d');
  let W=0,H=0,dpr=1,stars=[],dust=[],ripples=[],last=0,breeze=0;
  const rnd=(a,b)=>a+Math.random()*(b-a);
  const pick=a=>a[(Math.random()*a.length)|0];
  const starCols=['rgba(255,245,220,','rgba(235,223,255,','rgba(245,206,120,'];

  function resize(){
    dpr=Math.min(2,window.devicePixelRatio||1);
    W=innerWidth;H=innerHeight;
    cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+'px';cv.style.height=H+'px';
    g.setTransform(dpr,0,0,dpr,0,0);
    const n = Math.max(170, Math.round((W*H)/9000));
    stars=Array.from({length:n},()=>({x:rnd(0,W),y:rnd(0,H),r:rnd(.35,1.8),tw:rnd(.2,1.2),ph:rnd(0,6.28),vx:rnd(-.018,.018),vy:rnd(-.018,.018),tone:pick(starCols)}));
    dust=Array.from({length:Math.max(24,Math.round(n*.14))},()=>({x:rnd(0,W),y:rnd(0,H),r:rnd(1.2,3),vx:rnd(-.06,.06),vy:rnd(-.05,.05),ph:rnd(0,6.28)}));
    ripples=Array.from({length:10},()=>({x:rnd(0,W),y:rnd(0,H),r:rnd(18,52),grow:rnd(.12,.32),a:rnd(.03,.08),ph:rnd(0,6.28)}));
  }

  function nebula(x,y,r,cor){
    const gr=g.createRadialGradient(x,y,0,x,y,r);
    gr.addColorStop(0,cor); gr.addColorStop(1,'rgba(0,0,0,0)');
    g.fillStyle=gr; g.fillRect(0,0,W,H);
  }

  function magicBreeze(){
    if (document.getElementById('brisaPassa') || quieto) return;
    const el=document.createElement('div');
    el.id='brisaPassa';
    el.setAttribute('aria-hidden','true');
    document.body.appendChild(el);
    setTimeout(()=>el.classList.add('sumir'),1700);
    setTimeout(()=>el.remove(),3100);
  }

  function draw(t){
    requestAnimationFrame(draw);
    if(document.hidden)return;
    const eco=document.body.dataset.atQualidade==='economico';
    if (t-last < 1000/(eco?20:30)) return;
    const css=document.body.style;const intensidade=Number(css.getPropertyValue('--at-intensidade')||.45);const ondas=Number(css.getPropertyValue('--at-ondas')||.25);
    const dt=Math.min(.05,(t-last)/1000||0); last=t;
    const s=t/1000;
    breeze=Math.min(1,breeze+dt*.18);
    g.clearRect(0,0,W,H);
    g.fillStyle='#090611'; g.fillRect(0,0,W,H);
    nebula(W*.14,H*.14,Math.max(W,H)*.52,'rgba(137,84,228,.16)');
    nebula(W*.84,H*.72,Math.max(W,H)*.42,'rgba(246,210,120,.08)');
    nebula(W*.58,H*.28,Math.max(W,H)*.32,'rgba(85,120,205,.08)');

    for (const r of (quieto?[]:ripples.slice(0,eco?4:10))){
      const pulse=(Math.sin(s*.35+r.ph)+1)/2;
      const rr=r.r + pulse*22;
      g.globalAlpha=r.a*(.55+pulse*.45)*ondas*2;
      g.strokeStyle='rgba(222,196,255,.9)';
      g.lineWidth=.7;
      g.beginPath(); g.ellipse(r.x,r.y,rr,rr*.48,0,0,6.283); g.stroke();
    }

    for (const st of stars.slice(0,Math.round(stars.length*intensidade*(eco?.65:1)))){
      if (!quieto){
        st.x += st.vx*60*dt + Math.sin(s*.23+st.ph)*.01;
        st.y += st.vy*60*dt + Math.cos(s*.19+st.ph)*.01;
      }
      if (st.x< -10) st.x=W+10; else if (st.x>W+10) st.x=-10;
      if (st.y< -10) st.y=H+10; else if (st.y>H+10) st.y=-10;
      const tw=.28 + .72*((Math.sin(s*st.tw+st.ph)+1)/2);
      g.globalAlpha=.2 + tw*.85;
      g.fillStyle=st.tone + (0.55+tw*0.45) + ')';
      g.beginPath(); g.arc(st.x,st.y,st.r,0,6.283); g.fill();
      if (st.r>1.15 && tw>.75){
        g.globalAlpha=.26 + tw*.28;
        g.strokeStyle='rgba(255,246,205,.92)';
        g.lineWidth=.55;
        const sz=st.r*3.4;
        g.beginPath(); g.moveTo(st.x-sz,st.y); g.lineTo(st.x+sz,st.y); g.moveTo(st.x,st.y-sz); g.lineTo(st.x,st.y+sz); g.stroke();
      }
    }

    for (const p of dust.slice(0,Math.round(dust.length*intensidade*(eco?.65:1)))){
      if (!quieto){
        p.x += p.vx*60*dt + Math.sin(s*.7+p.ph)*.05;
        p.y += p.vy*60*dt + Math.cos(s*.55+p.ph)*.05;
      }
      if (p.x< -20) p.x=W+20; else if (p.x>W+20) p.x=-20;
      if (p.y< -20) p.y=H+20; else if (p.y>H+20) p.y=-20;
      const a=.15 + .45*((Math.sin(s*1.4+p.ph)+1)/2);
      const halo=p.r*4.2;
      const gr=g.createRadialGradient(p.x,p.y,0,p.x,p.y,halo);
      gr.addColorStop(0,'rgba(255,244,204,'+(a*.9)+')');
      gr.addColorStop(.38,'rgba(247,210,120,'+(a*.4)+')');
      gr.addColorStop(1,'rgba(247,210,120,0)');
      g.globalAlpha=1;
      g.fillStyle=gr; g.fillRect(p.x-halo,p.y-halo,halo*2,halo*2);
    }

    // pulsos suaves atravessando o fundo, em sentidos alternados
    if (!quieto && document.body.dataset.atVento!=='0' && ondas>0){
      for (let i=0;i<3;i++){
        const dir=i%2===0?1:-1;
        const prog=((s*.03 + i*.27) % 1);
        const x=dir>0 ? -W*.25 + prog*W*1.5 : W*1.25 - prog*W*1.5;
        const y=H*(.22 + i*.26) + Math.sin(s*.6+i)*24;
        const gr=g.createLinearGradient(x-140,y,x+140,y);
        gr.addColorStop(0,'rgba(255,230,170,0)');
        gr.addColorStop(.5,'rgba(255,220,145,'+(.10*ondas)+')');
        gr.addColorStop(1,'rgba(255,230,170,0)');
        g.fillStyle=gr;
        g.save();
        g.translate(x,y); g.rotate((i-1)*.08);
        g.fillRect(-180,-5,360,10);
        g.restore();
      }
    }
    g.globalAlpha=1;
  }
  resize();
  addEventListener('resize',resize);
  requestAnimationFrame(draw);
  let brisaFeita=false;window.TaroBrisa=()=>{if(brisaFeita)return;brisaFeita=true;if(document.body.dataset.atVento!=='0')magicBreeze();};
})();
