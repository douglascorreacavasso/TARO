const assert=require('node:assert/strict'), crypto=require('node:crypto'), G=require('../web/geometria_cartas.js'),sha=require('../web/sha256.js');
let checks=0;const test=(name,fn)=>{fn();checks++;console.log('PASS',name);};
test('SHA-256 UTF-8 e múltiplos blocos',()=>{for(const s of ['', 'abc','Tarô 🌙','a'.repeat(4096)])assert.equal(sha(s),crypto.createHash('sha256').update(s).digest('hex'));});
test('homografia de 4 vértices',()=>{for(let k=0;k<1000;k++){const q=[[10+k%3,20],[180+k%8,15],[160,280+k%10],[25,250]],f=G.homografia(q);[[0,0],[1,0],[1,1],[0,1]].forEach(([u,v],i)=>assert(Math.hypot(f(u,v)[0]-q[i][0],f(u,v)[1]-q[i][1])<1e-7));}});
test('rejeitar quadrilátero cruzado ou degenerado',()=>{assert.throws(()=>G.homografia([[0,0],[1,1],[1,0],[0,1]]));assert.throws(()=>G.homografia([[0,0],[1,0],[2,0],[3,0]]));});
test('recorte bilinear preserva pixels',()=>{const src={width:20,height:30,data:new Uint8ClampedArray(20*30*4).fill(127)},d=G.recortar(src,[[0,0],[19,0],[19,29],[0,29]]);assert(d.data.every(x=>x===127));assert(d.height>d.width);});
test('detector: duas cartas em fundo uniforme',()=>{const w=240,h=180,data=new Uint8ClampedArray(w*h*4);for(let y=0;y<h;y++)for(let x=0;x<w;x++){let i=(y*w+x)*4,v=(x>=20&&x<85&&y>=30&&y<140)||(x>=135&&x<205&&y>=20&&y<145)?240:20;data[i]=data[i+1]=data[i+2]=v;data[i+3]=255;}const q=G.detectar({width:w,height:h,data});assert.equal(q.length,2);for(const p of q)G.homografia(p);});
console.log(`${checks}/${checks} grupos JS, 1000 quadriláteros`);
