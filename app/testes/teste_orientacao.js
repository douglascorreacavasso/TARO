// O modo aprovado continua sem bloqueio. A capacidade antiga de exigir paisagem voltou como opção explícita.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const code=fs.readFileSync(require('node:path').join(__dirname,'../web/orientacao.js'),'utf8');
function ambiente(ua,pin){
 const cls=new Set(pin?['celular-vinculado']:[]),events=new Map(),main={tagName:'MAIN',inert:false};let overlay=null,lockCalls=0;
 const bind=(k,f)=>{if(!events.has(k))events.set(k,new Set());events.get(k).add(f);},unbind=(k,f)=>events.get(k)?.delete(f);
 const orientation={type:'portrait-primary',lock:async()=>{lockCalls++;throw Error('bloqueado pelo navegador')},addEventListener:bind,removeEventListener:unbind};
 const doc={documentElement:{requestFullscreen:async()=>{}},body:{children:[main],classList:{contains:x=>cls.has(x),add:x=>cls.add(x),remove:x=>cls.delete(x)},append:e=>{overlay=e;doc.body.children.push(e);}},createElement:()=>({tagName:'DIV',setAttribute(){},querySelector:()=>({}),remove(){doc.body.children=doc.body.children.filter(x=>x!==this);overlay=null;}})};
 const mq={matches:false,addEventListener:bind,removeEventListener:unbind};
 const ctx={document:doc,navigator:{userAgent:ua,platform:'Win32',maxTouchPoints:0},screen:{width:390,height:844,orientation},matchMedia:()=>mq,URLSearchParams,requestAnimationFrame:f=>f(),location:{search:''}};ctx.window=ctx;ctx.addEventListener=bind;ctx.removeEventListener=unbind;vm.runInNewContext(code,ctx);
 return {ctx,cls,main,orientation,events,get overlay(){return overlay},get lockCalls(){return lockCalls}};
}
(async()=>{
 for(const [ua,pin,esperado] of [['Android Mobile',false,true],['Desktop',true,true],['Desktop',false,false]]){const a=ambiente(ua,pin);await a.ctx.TaroOrientacao.aguardar();assert.equal(a.ctx.TaroOrientacao.mobile,esperado);assert.equal(a.cls.has('modo-mobile'),esperado);assert.equal(a.overlay,null);}
 const a=ambiente('Android Mobile',false);let terminou=false;const espera=a.ctx.TaroOrientacao.ativarPaisagem().then(()=>terminou=true);await Promise.resolve();assert(a.overlay&&a.overlay.id==='girarTaro');assert(a.main.inert);assert(!terminou);assert(a.lockCalls>0);
 a.orientation.type='landscape-primary';for(const f of [...(a.events.get('change')||[])])f();await espera;assert(!a.overlay&&!a.main.inert&&terminou);assert(a.ctx.TaroOrientacao.emPaisagem());
 a.orientation.type='portrait-primary';for(const f of [...(a.events.get('change')||[])])f();assert(a.overlay&&a.main.inert);
 await a.ctx.TaroOrientacao.ativarPaisagem(false);assert(!a.overlay&&!a.main.inert&&!a.cls.has('paisagem-obrigatoria'));
 console.log('PASS modo aprovado sem bloqueio + paisagem opcional restaurada (simulação)');
})().catch(e=>{console.error(e);process.exitCode=1;});
