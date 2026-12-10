'use strict';
// Incluído apenas na edição pública. O servidor local nunca usa este adaptador.
window.TARO_WEB = true;
const TaroWeb = (() => {
  let py, fila=Promise.resolve();
  const CDN='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
  const pronto=(async()=>{
    const script=document.createElement('script');script.src=CDN+'pyodide.js';
    await new Promise((ok,erro)=>{script.onload=ok;script.onerror=()=>erro(new Error('Não foi possível carregar o motor web. Confira a conexão.'));document.head.append(script);});
    py=await loadPyodide({indexURL:CDN});
    const r=await fetch('./motor-python.zip');if(!r.ok)throw new Error('Motor Python não encontrado');
    py.FS.mkdir('/app');py.unpackArchive(await r.arrayBuffer(),'zip',{extractDir:'/app'});
    if(navigator.locks){await new Promise((ok,err)=>{navigator.locks.request('taro-web:'+location.pathname,{ifAvailable:true},lock=>{if(!lock){err(new Error('O TARÔ já está aberto em outra aba. Feche-a antes de continuar.'));return;}ok();return new Promise(()=>{});}).catch(err);});}
    py.FS.mkdir('/dados-taro');py.FS.mount(py.FS.filesystems.IDBFS,{},'/dados-taro');
    await sync(true);
    await py.runPythonAsync(`import sys, os, json\nsys.path.insert(0,'/app')\nos.environ['TARO_HOME']='/dados-taro'\nos.environ['TARO_DADOS']='/dados-taro/DADOS'\nos.environ['TARO_SAIDA']='/dados-taro/SAIDA'\nimport main\nprograma=main.ProgramaTaro('tarot','Tarô web','/app',0)\nmain.B.TRAVAS='/tmp/taro-travas-web'\n`);
  })();
  pronto.catch(()=>{});
  function sync(populate=false){return new Promise((ok,err)=>py.FS.syncfs(populate,e=>e?err(e):ok()));}
  function api(rota,corpo){const trabalho=fila.then(async()=>{await pronto; if(corpo.acao==='celular_info')throw new Error('Acesso remoto só no programa instalado.');py.globals.set('_pedido_json',JSON.stringify(corpo));py.globals.set('_rota_web',rota);const result=await py.runPythonAsync('json.dumps(programa.api(_rota_web,json.loads(_pedido_json)),ensure_ascii=False)');await sync();return JSON.parse(result);});fila=trabalho.catch(()=>{});return trabalho;}
  const urls=new Map();
  function media(path){
    if(!path.startsWith('/saida/')&&urls.has(path))return urls.get(path);
    if(urls.has(path)){URL.revokeObjectURL(urls.get(path));urls.delete(path);}
    try{py.globals.set('_media_path',path);const info=JSON.parse(py.runPython(`from urllib.parse import unquote
_p=unquote(_media_path)
if _p.startswith('/baralho/'):
    _nome,_rel=_p[len('/baralho/'):].split('/',1)
    _f,_mime=main.B.caminho_imagem(_nome,_rel)
elif _p.startswith('/musica/'):
    _f,_mime=main.PL.caminho(programa.dados,_p[len('/musica/'):])
else:
    import pathlib, mimetypes
    _base=pathlib.Path(programa.saida).resolve()
    _f=(_base/_p.removeprefix('/saida/')).resolve()
    assert _f.is_relative_to(_base)
    _mime=mimetypes.guess_type(str(_f))[0] or 'application/octet-stream'
json.dumps([str(_f),_mime])`));const url=URL.createObjectURL(new Blob([py.FS.readFile(info[0])],{type:info[1]}));urls.set(path,url);return url;}catch(e){console.warn('Mídia indisponível',path,e);return '';}
  }
  function baixar(path,nome){const url=media(path);if(!url)throw new Error('Arquivo indisponível');const a=document.createElement('a');a.href=url;a.download=nome;a.click();}
  return {api,pronto,media,baixar};
})();
