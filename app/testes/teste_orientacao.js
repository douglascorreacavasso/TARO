// Contrato de orientação em ambiente simulado; não equivale a aparelho físico.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const code=fs.readFileSync(require('node:path').join(__dirname,'../web/orientacao.js'),'utf8');
async function caso(mobile){
 let events=new Map(),el=null, lockCalls=0;const main={tagName:'MAIN',inert:false};
 const bind=(k,f)=>{if(!events.has(k))events.set(k,new Set());events.get(k).add(f);};const unbind=(k,f)=>events.get(k)?.delete(f);
 const orientation={type:'portrait-primary',lock:async()=>{lockCalls++;throw Error('não permitido')},addEventListener:bind,removeEventListener:unbind};
 const doc={documentElement:{requestFullscreen:async()=>{}},body:{children:[main],append:e=>{el=e;doc.body.children.push(e);}},createElement:()=>({tagName:'DIV',setAttribute(){},querySelector:()=>({}),remove(){doc.body.children=doc.body.children.filter(x=>x!==this);el=null;}})};
 const mq={matches:false,addEventListener:bind,removeEventListener:unbind};const ctx={document:doc,navigator:{userAgent:mobile?'Android Mobile':'Desktop',platform:'Win32',maxTouchPoints:0},screen:{width:390,height:844,orientation},matchMedia:()=>mq,requestAnimationFrame:f=>f()};ctx.window=ctx;ctx.addEventListener=bind;ctx.removeEventListener=unbind;vm.runInNewContext(code,ctx);
 let finished=false;const p=ctx.TaroOrientacao.aguardar().then(()=>finished=true);await Promise.resolve();
 if(mobile){assert(el&&el.id==='girarTaro');assert(main.inert);assert(!finished);orientation.type='landscape-primary';for(const f of [...events.get('change')])f();await p;assert(!el&&!main.inert);assert(lockCalls);orientation.type='portrait-primary';for(const f of [...events.get('change')])f();assert(el&&main.inert);orientation.type='landscape-primary';for(const f of [...events.get('change')])f();assert(!el&&!main.inert);}else{await p;assert(!el&&finished);}
}
(async()=>{await caso(true);await caso(false);console.log('PASS retrato bloqueia, paisagem libera, retorno ao retrato bloqueia, desktop livre (simulação)');})().catch(e=>{console.error(e);process.exitCode=1;});
