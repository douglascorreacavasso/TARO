// TARÔ · Biblioteca de baralhos (feedback do doug, 02/12/2026). Claude.
// Cada pasta de D:\TAROT vira um baralho com fotos das cartas, naipes e significados. O significado pode vir do manual em foto:
// o programa lê o texto da foto (OCR, Tesseract no PC) e corta pelos nomes das cartas; o doug confere e aceita.
// Modelos: tarô 78, só maiores 22, cigano 36, baralho comum 52, baralho de 55 (52 + 2 curingas + 1 extra) e livre.
'use strict';
const BIB = {lista: null, b: null, filtro: ''};
const urlBar = (nome, rel) => {const u='/baralho/' + encodeURIComponent(nome) + '/' + rel.split('/').map(encodeURIComponent).join('/');return window.TARO_WEB?TaroWeb.media(u):u;};

APP.abrir.biblioteca = async () => {
  BIB.lista = await api('bib_lista');
  BIB.b=null; BIB.filtro='';
  desenharListaBib();
};
function desenharListaBib() {
  const L = BIB.lista;
  $('#aba-biblioteca').innerHTML = `<div class="vidro painel">
    <div class="linha entre"><h2>❖ Biblioteca de baralhos</h2><span class="sub">Acervo interno · originais preservados</span></div>
    ${!L.baralhos.length ? '<p class="sub">O baralho padrão está disponível. Se seus baralhos anteriores estiverem apenas em pastas externas, use Recuperar acervo legado.</p>' : ''}
    <p class="sub">Acervo interno. Abra um baralho para ver as cartas, escolher o modelo completo (ou oráculo livre),
      ligar cada foto à carta e guardar o significado, escrito por você ou lido do manual em foto ${L.ocr ? '(leitor de texto OCR pronto)' : '<b>(o leitor de texto OCR não foi achado)</b>'}.</p>
    <p>Baralho visual padrão: <b>${esc(L.baralhos.find(b=>b.nome===L.padrao)?.titulo||L.padrao||'Tarô padrão')}</b></p><button class="btn s" id="bibResetPadrao">Usar desenho padrão</button> <button class="btn s" id="bibBuscaSimbolos">Pesquisar símbolos no acervo</button> <button class="btn ouro" id="bibImportar">Adicionar baralho / cartas</button> <button class="btn s" id="bibLegado">Recuperar acervo legado (opcional)</button><div class="bib-grade"><button class="bib-baralho" id="bibOriginal"><small class="bib-status">${L.padrao?'Original':'Padrão'}</small><div class="bib-capa">${svgCarta('m18')}</div><b>Tarô original</b><small>78 cartas · desenho interno</small></button>${L.baralhos.map(b => `<button class="bib-baralho" data-b="${esc(b.nome)}">
      <small class="bib-status">${b.nome===L.padrao?'Padrão':b.classe==='manual'?'Manual':b.classe==='outros'?'Outro':b.legado?'Legado':''}</small><div class="bib-capa" data-capa="${esc(b.nome)}">${b.capa ? `<img loading="lazy" src="${urlBar(b.nome, b.capa)}" alt="">` : '<span>❖</span>'}</div>
      <b>${esc(b.titulo||b.nome)}${b.nome===L.padrao?' · padrão':''}</b><small>${b.imagens_cartas??b.imagens} cartas em fotos · ${b.paginas_manual||0} páginas de manual · ${esc(b.modelo_nome)}${b.modelo_confirmado ? '' : ' (sugerido)'}</small>
      <small>${b.ligadas} ligadas · ${b.significados} significados</small></button>`).join('')}</div>
    <p class="sub">Adicione cartas diretamente ao acervo interno. Não há nova busca automática no computador.
      A antiga tela de tipos de baralho continua em <a href="#" id="bibAntiga">Mais → Baralhos</a>.</p></div>`;
  $$('.bib-baralho[data-b]').forEach(x => x.onclick = () => seguro(() => abrirBaralhoBib(x.dataset.b)));
  $('#bibOriginal').onclick=()=>abrirOriginalBib();
  $('#bibImportar').onclick=()=>oficinaImportar();
  $('#bibResetPadrao').onclick=()=>seguro(async()=>{await api('bib_padrao_salvar',{baralho:''});await APP.abrir.biblioteca();});
  $('#bibBuscaSimbolos').onclick=()=>{
    modal('<h2>Pesquisa cruzada de símbolos</h2><p>Busca suas marcações em todos os baralhos, por palavra-chave, identificação, descrição ou etiquetas.</p><div class="linha"><input id="busSim" placeholder="Ex.: ametista, sefira, caminho"><button class="btn ouro" id="busSimOk">Pesquisar</button></div><div id="busSimRes"></div>');
    $('#busSimOk').onclick=()=>seguro(async()=>{const r=await api('bib_simbolos_buscar',{termo:$('#busSim').value});$('#busSimRes').innerHTML=r.resultados.map((x,i)=>`<div class="vidro painel"><b>${esc(x.titulo)} · ${esc(x.nome_carta)}</b><p>${esc(x.regiao.nome)} · ${esc(x.regiao.identidade||'não identificado')} — ${esc(x.regiao.descricao||x.regiao.nota||'')}</p><small>${esc(x.regiao.associacoes||'')}</small><button class="btn s" data-hit="${i}">Abrir carta</button></div>`).join('')||'<p>Nenhuma marcação correspondente.</p>';$$('[data-hit]').forEach(b=>b.onclick=()=>seguro(async()=>{const x=r.resultados[+b.dataset.hit];fecharModal();await abrirBaralhoBib(x.baralho);fichaCartaBib(x.carta);}));});
    $('#busSim').onkeydown=e=>{if(e.key==='Enter')$('#busSimOk').click();};
  };
  $('#bibLegado').onclick=()=>seguro(async()=>{const l=await api('bib_legado_lista');modal('<h2>Recuperar baralho legado</h2><p>Somente se as fotos antigas ainda estiverem fora do banco interno. A cópia não altera os originais.</p><p>Marque os baralhos a recuperar. Nenhum original será modificado.</p><div id="legNome">'+l.baralhos.map(b=>`<label class="caixinha"><input type="checkbox" value="${esc(b.nome)}">${esc(b.nome)}</label>`).join('')+'</div><button class="btn s" id="legTodos">Selecionar todos</button> <button class="btn ouro" id="legOk">Copiar selecionados</button>');$('#legTodos').onclick=()=>$$('#legNome input').forEach(x=>x.checked=true);$('#legOk').onclick=()=>seguro(async()=>{for(const e of $$('#legNome input:checked'))await api('bib_legado_importar',{baralho:e.value});fecharModal();BIB.b=null;await APP.abrir.biblioteca();});});
  $('#bibAntiga').onclick = e => { e.preventDefault(); abrirAba('baralhos'); };
  // capa provisória: a primeira carta; se não houver cartas, usa a capa/página inicial do manual.
  L.baralhos.filter(b => !b.capa && b.imagens).forEach(b => api('bib_abrir', {baralho: b.nome}).then(x => {
    const el = $(`.bib-capa[data-capa="${CSS.escape(b.nome)}"]`);
    const capa = x.capa || x.arquivos?.[0]?.arquivo || x.manual_paginas?.[0] || '';
    if (el && capa) el.innerHTML = `<img loading="lazy" src="${urlBar(b.nome, capa)}" alt="Capa do baralho ou manual">`;
  }).catch(() => {}));
}
async function abrirBaralhoBib(nome) {
  BIB.b = await api('bib_abrir', {baralho: nome});
  if(BIB.b.classe==='outros')return desenharDocumentoBib();
  desenharBaralhoBib();
}
function desenharBaralhoBib() {
  const B = BIB.b, f = BIB.filtro;
  const usados = new Set(B.cartas.map(c => c.foto).filter(Boolean));
  const soltas = B.arquivos.filter(a => !usados.has(a.arquivo));
  const naipes = [...new Set(B.cartas.map(c => c.naipe))];
  const tarot = B.modelo === 'tarot78' || B.modelo === 'maiores22';
  $('#aba-biblioteca').innerHTML = `<div class="vidro painel">
    <div class="linha entre"><h2>❖ ${esc(B.titulo||B.baralho)}</h2><button class="btn s" id="bibVolta">◀ Todos os baralhos</button></div>
    <div class="linha"><button class="btn s" id="bibNome">✎ Informações do baralho</button><button class="btn ouro" id="bibAdd" title="Adicionar carta ao baralho" aria-label="Adicionar carta ao baralho">＋</button>${B.modelo==='livre'?'<button class="btn s" id="bibNomes">Nomear cartas do oráculo</button>':''}</div><div class="linha">Modelo: <select id="bibModelo">${Object.entries(B.modelos).map(([k, m]) => `<option value="${k}"${k === B.modelo ? ' selected' : ''}>${esc(m.nome)}</option>`).join('')}
        <option value="livre"${B.modelo === 'livre' ? ' selected' : ''}>Oráculo / divinatório livre (eu digo quantas)</option></select>
      ${B.modelo === 'livre' ? `<input id="bibN" type="number" min="1" max="200" value="${B.n_livre || B.arquivos.length}" style="min-width:5rem;width:6rem">` : ''}
      <button class="btn s" id="bibModeloOk">${B.modelo_confirmado ? 'Trocar modelo' : 'Confirmar modelo'}</button>
      <button class="btn s" id="bibOrdem" title="Liga as fotos às cartas na ordem dos arquivos; depois confira uma a uma">Ligar fotos em ordem</button>
      ${tarot ? `<button class="btn ouro" id="bibMesa">${B.padrao===B.baralho?'✓ Baralho visual padrão':'Definir como padrão (mesa e tiragens)'}</button>` : '<button class="btn ouro" id="bibOraculo">Consultar este oráculo</button><span class="sub">Sem equivalência automática com os 78 arcanos.</span>'}</div>
    <div class="manual-pastas"><button class="btn s" id="bibManualPags">📁 Manual em fotos / PDF (${(B.manual_paginas?.length||0)+(B.manual_anexos?.length||0)})</button><button class="btn s" id="bibManualText">📄 Manual em texto (${B.manual.length})</button></div><details><summary>Conferir cartas faltantes (${B.cartas.filter(c=>!c.foto).length}) e duplicatas (${B.copias.length})</summary><p>${B.cartas.filter(c=>!c.foto).map(c=>esc(c.nome)).join(', ')||'Nenhuma carta faltando'}</p>${B.copias.map(g=>`<p>${esc(g.join(', '))}</p>`).join('')}</details><p class="sub">${B.arquivos.length} fotos de cartas · ${B.cartas.filter(c => c.foto).length} de ${B.total||B.cartas.length} cartas com foto · ${B.cartas.filter(c => c.significado).length} com significado · ${esc(B.uso)}</p>
    <div class="linha">Naipe: <button class="opc${!f ? ' on' : ''}" data-nf="">todos</button>${naipes.map(n => `<button class="opc${f === n ? ' on' : ''}" data-nf="${esc(n)}">${esc(SIMBOLO_NAIPE[n] || ({copas: '♥', ouros: '♦', paus: '♣', espadas: '♠'}[n]) || '✧')} ${esc(n)}</button>`).join('')}</div>
    <div class="bib-cartas">${B.arquivos.length?'':'<p class="sub">Nenhuma imagem de carta. Use ＋ para adicionar cartas ao baralho.</p>'}${soltas.filter(()=>!f).map(a=>`<button class="bib-carta bib-solta" data-a="${esc(a.arquivo)}"><div class="bib-foto"><img loading="lazy" src="${urlBar(B.baralho,a.arquivo)}" alt="Foto sem identificação"></div><b>Sem identificação</b><small>${esc(a.arquivo.split('/').pop())}</small></button>`).join('')}${B.cartas.filter(c => c.foto && (!f || c.naipe === f)).map(c => `<button class="bib-carta${c.foto ? '' : ' sem-foto'}" data-c="${esc(c.id)}">
      <div class="bib-foto">${c.foto ? `<img loading="lazy" src="${urlBar(B.baralho, c.foto)}" alt="">` : (tarot ? svgCarta(c.id) : `<span class="naipe-grande n-${esc(c.naipe)}">${esc(c.simbolo)}</span>`)}</div>
      <span class="naipe-selo n-${esc(c.naipe)}">${esc(c.simbolo)}</span><b>${esc(c.nome)}</b>${c.significado ? `<small>${esc(c.significado.slice(0, 70))}${c.significado.length > 70 ? '…' : ''}</small>` : '<small class="sub">sem significado</small>'}</button>`).join('')}</div>
  </div>
  <div class="duas">
    <div class="vidro painel"><h3>📖 Manual do baralho · foto, PDF ou texto</h3>
      <p class="sub">Escolha as fotos das páginas do manual (do computador ou da própria pasta do baralho). O programa lê o texto, corta pelos nomes das cartas e mostra
        cada pedaço para você aceitar como significado. ${B.ocr ? '' : '<b>O leitor de texto (Tesseract) não foi achado neste PC.</b>'}</p>
      <label class="btn s" style="cursor:pointer">Enviar fotos ou PDF do manual<input type="file" id="bibFotos" accept="image/*,.pdf,application/pdf" multiple hidden></label>
      <button class="btn s" id="bibTexto">Colar texto do manual</button><button class="btn s" id="bibSug">Cortar de novo o texto já lido</button>
      <div id="bibOcr">${B.manual.length ? `<p class="sub">${B.manual.length} página(s) já lida(s).</p>` : ''}</div></div>
    <div class="vidro painel"><h3>Fotos sem carta (${soltas.length})</h3><p class="sub">Clique numa foto para dizer que carta ela é, usar como capa ou ler como página do manual.</p>
      ${B.arquivadas?.length?`<details><summary>Fotos originais arquivadas (${B.arquivadas.length})</summary>${B.arquivadas.map(a=>`<button class="btn s" data-rest="${esc(a)}">Restaurar ${esc(a)}</button>`).join('')}</details>`:''}<p class="sub">As fotos não identificadas aparecem na grade acima. As cartas ausentes estão na lista de conferência.</p></div>
  </div>`;
  $('#bibNome').onclick=()=>editarInfoBib(B);
  $('#bibManualPags').onclick=()=>abrirPastaManual(B);
  $('#bibManualText').onclick=()=>abrirTextoManual(B);
  $('#bibAdd').onclick=()=>seguro(async()=>{await garantirInternoBib(B);oficinaImportar(B.baralho);});
  if($('#bibNomes'))$('#bibNomes').onclick=()=>{modal('<h2>Nomes das cartas do oráculo</h2>'+B.cartas.map(c=>`<label>${esc(c.id)}<input data-livre="${esc(c.id)}" value="${esc(c.nome)}"></label>`).join('')+'<button class="btn ouro" id="nomesOk">Salvar</button>');$('#nomesOk').onclick=()=>seguro(async()=>{await api('bib_catalogo',{baralho:B.baralho,nomes:Object.fromEntries($$('[data-livre]').map(e=>[e.dataset.livre,e.value]))});fecharModal();await abrirBaralhoBib(B.baralho);});};
  $('#bibTexto').onclick=()=>{modal('<h2>Texto do manual</h2><textarea id="manualTxt" rows="12" placeholder="Cole o texto com os nomes das cartas nos títulos"></textarea><button class="btn ouro" id="manualOk">Processar texto</button>');$('#manualOk').onclick=()=>seguro(async()=>{const r=await api('bib_texto_manual',{baralho:B.baralho,texto:$('#manualTxt').value});fecharModal();mostrarSugestoesBib(r.sugestoes,r.texto);});};
  $$('[data-rest]').forEach(e=>e.onclick=()=>seguro(async()=>{await api('bib_restaurar',{baralho:B.baralho,arquivo:e.dataset.rest});await abrirBaralhoBib(B.baralho);}));
  $('#bibVolta').onclick = () => seguro(async()=>{BIB.b=null;BIB.filtro='';await APP.abrir.biblioteca();});
  $('#bibModelo').onchange = () => { if ($('#bibModelo').value === 'livre' && !$('#bibN')) { B.modelo = 'livre'; desenharBaralhoBib(); } };
  $('#bibModeloOk').onclick = () => seguro(async () => { await api('bib_modelo', {baralho: B.baralho, modelo: $('#bibModelo').value, n_livre: $('#bibN') ? +$('#bibN').value : null}); avisar('Modelo guardado.'); await abrirBaralhoBib(B.baralho); });
  $('#bibOrdem').onclick = () => seguro(async () => { if (!confirm('Ligar as fotos às cartas na ordem dos arquivos? As ligações atuais deste baralho serão trocadas.')) return; const r = await api('bib_ordem', {baralho: B.baralho}); avisar(r.ligadas + ' fotos ligadas em ordem. Confira uma a uma.'); await abrirBaralhoBib(B.baralho); });
  if($('#bibOraculo'))$('#bibOraculo').onclick=()=>{
    let escolhidas=[];
    modal(`<h2>Consulta independente · ${esc(B.titulo)}</h2><p>Digite o nome da carta do seu baralho e escolha a correspondência. A consulta usa somente o manual e as marcações deste acervo, sem atribuir arcanos automaticamente.</p><label>Carta<input id="oraNome" list="oraLista" placeholder="Nome ou número"></label><datalist id="oraLista">${B.cartas.map(c=>`<option value="${esc(c.nome)} · ${esc(c.id)}"></option>`).join('')}</datalist><div class="linha"><button class="btn s" id="oraAdd">Adicionar carta</button><button class="btn ouro" id="oraLer">Processar consulta</button></div><div id="oraSel"></div><div id="oraRes"></div>`);
    const draw=()=>{$('#oraSel').innerHTML=escolhidas.map((c,i)=>`<button class="opc" data-ora-del="${i}">${esc(c.nome)} ×</button>`).join('');$$('[data-ora-del]').forEach(b=>b.onclick=()=>{escolhidas.splice(+b.dataset.oraDel,1);draw();$('#oraRes').innerHTML='';});};
    $('#oraAdd').onclick=()=>{const q=$('#oraNome').value.trim().toLowerCase();if(!q)return;const c=B.cartas.find(c=>[c.nome,c.id,c.nome+' · '+c.id].some(n=>String(n).toLowerCase()===q));if(!c)return avisar('Selecione uma carta da lista.',true);if(escolhidas.some(x=>x.id===c.id)||escolhidas.length>=30)return avisar('Carta já selecionada ou limite de 30.',true);escolhidas.push(c);$('#oraNome').value='';$('#oraRes').innerHTML='';draw();};
    $('#oraLer').onclick=()=>seguro(async()=>{const r=await api('bib_oraculo_consultar',{baralho:B.baralho,cartas:escolhidas.map(c=>c.id)});$('#oraRes').innerHTML=r.cartas.map(c=>`<div class="vidro painel"><h3>${esc(c.nome)}</h3>${c.foto?`<div class="bib-foto grande"><img src="${esc(urlBar(B.baralho,c.foto))}" alt="${esc(c.nome)}"></div>`:''}<p>${esc(c.manual||'Sem significado cadastrado no manual.')}</p>${htmlSimbolos({regioes_simbolicas:c.regioes})}</div>`).join('')+'<p class="sub">Consulta de referência, sem medição estatística e sem gravação no diário clássico.</p>';});
  };
  if ($('#bibMesa')) $('#bibMesa').onclick = () => seguro(async () => { await api('bib_padrao_salvar', {baralho: B.baralho}); avisar('Baralho padrão salvo para seu perfil.'); await abrirBaralhoBib(B.baralho); });
  $$('[data-nf]').forEach(b => b.onclick = () => { BIB.filtro = b.dataset.nf; desenharBaralhoBib(); });
  $$('.bib-carta[data-c]').forEach(x => x.onclick = () => fichaCartaBib(x.dataset.c));
  $$('.bib-solta').forEach(x => x.onclick = () => fotoSoltaBib(x.dataset.a));
  $('#bibSug').onclick = () => seguro(async () => mostrarSugestoesBib((await api('bib_sugerir', {baralho: B.baralho})).sugestoes, ''));
  $('#bibFotos').onchange = e => seguro(async () => {
    const fs = [...e.target.files];
    let ultimo = null;
    for (let i = 0; i < fs.length; i++) {
      $('#bibOcr').innerHTML = `<p class="sub">Lendo a foto ${i + 1} de ${fs.length}… (pode levar uns segundos)</p>`;
      const b64 = await new Promise((ok, erro) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => erro(new Error('não consegui abrir a foto')); r.readAsDataURL(fs[i]); });
      ultimo = await api(/\.pdf$/i.test(fs[i].name)?'bib_pdf_manual':'bib_foto_manual', {baralho: B.baralho, arquivo: fs[i].name, base64: b64});
    }
    if (ultimo) { BIB.b = await api('bib_abrir', {baralho: B.baralho}); mostrarSugestoesBib((await api('bib_sugerir', {baralho: B.baralho})).sugestoes, ultimo.texto); }
  });
}
function mostrarSugestoesBib(sug, texto) {
  const B = BIB.b;
  $('#bibOcr').innerHTML = `${texto ? `<details><summary>Texto lido da última foto (${texto.length} letras)</summary><pre class="ocr-txt">${esc(texto)}</pre></details>` : ''}
    ${sug.length ? `<p><b>${sug.length}</b> carta(s) achada(s) no texto. Confira e aceite:</p><button class="btn" id="bibAceitaTodas">Aceitar todas</button>
      ${sug.map((s, i) => `<div class="sug-ocr"><b>${esc(s.nome)}</b><textarea data-si="${i}" maxlength="4000">${esc(s.texto)}</textarea><button class="btn s peq" data-ac="${i}">Aceitar</button></div>`).join('')}`
    : '<p class="sub">Nenhum nome de carta achado no texto. Dica: a foto precisa estar reta e com boa luz; o nome da carta deve aparecer como título.</p>'}`;
  const aceitar = async i => { const s = sug[i]; await api('bib_significado', {baralho: B.baralho, carta: s.carta, texto: $(`[data-si="${i}"]`).value, fonte: 'manual (OCR)'}); };
  $$('[data-ac]').forEach(b => b.onclick = () => seguro(async () => { await aceitar(+b.dataset.ac); b.textContent = '✓ aceito'; b.disabled = true; }));
  if ($('#bibAceitaTodas')) $('#bibAceitaTodas').onclick = () => seguro(async () => { for (let i = 0; i < sug.length; i++) await aceitar(i); avisar(sug.length + ' significados guardados (fonte: manual).'); await abrirBaralhoBib(B.baralho); });
}
function fichaCartaBib(id) {
  const B = BIB.b, c = B.cartas.find(x => x.id === id);
  modal(`<h2><span class="naipe-selo n-${esc(c.naipe)}">${esc(c.simbolo)}</span> ${esc(c.nome)}</h2>
    <div class="ficha-bib"><div class="bib-foto grande">${c.foto ? `<img src="${urlBar(B.baralho, c.foto)}" alt="">` : '<p class="sub">sem foto</p>'}</div>
    <div>${c.foto?`${miniIdentBib(B,c.id)}<button class="btn s" id="bsIdentOk">Confirmar identificação</button>${B.modelo==='maiores22'?'<button class="btn s" id="bs78">Usar modelo completo de 78 cartas</button>':''}`:""}<label>Significado ${c.fonte ? `<span class="tag">${esc(c.fonte)}</span>` : ''}</label><textarea id="bsTxt" maxlength="4000" rows="8">${esc(c.significado)}</textarea>
      <div class="linha"><button class="btn" id="bsOk">Guardar significado</button>${c.foto?'<button class="btn s" id="bsReg">Marcar símbolos na carta</button><button class="btn s" id="bsCorte">Recortar / separar</button>':''}<button class="btn s" onclick="fecharModal()">Fechar</button></div></div></div>
    <h3>Qual foto é esta carta?</h3><div class="bib-soltas escolher">${B.arquivos.map(a => `<button class="bib-solta${a.arquivo === c.foto ? ' on' : ''}" data-esc="${esc(a.arquivo)}" title="${esc(a.arquivo)}${a.carta && a.carta !== id ? ' (já ligada a outra carta)' : ''}"><img loading="lazy" src="${urlBar(B.baralho, a.arquivo)}" alt="">${a.carta && a.carta !== id ? '<i>•</i>' : ''}</button>`).join('')}</div>
    ${c.foto ? '<button class="btn s" id="bsSolta">Tirar a foto desta carta</button>' : ''}`);
  if(c.foto)ligarMiniIdentBib(B,'bsIdent',c.id);
  if($('#bs78'))$('#bs78').onclick=()=>seguro(async()=>{await api('bib_modelo',{baralho:B.baralho,modelo:'tarot78'});await abrirBaralhoBib(B.baralho);fichaCartaBib(id);});
  if ($('#bsCorte')) $('#bsCorte').onclick=()=>seguro(async()=>{await garantirInternoBib(B);await oficinaSeparar(B,c.foto);});
  if($('#bsIdentOk'))$('#bsIdentOk').onclick=()=>seguro(async()=>{if(!$('#bsIdent').value)throw Error('Escolha uma carta.');const idNovo=$('#bsIdent').value;await api('bib_ligar',{baralho:B.baralho,arquivo:c.foto,carta:idNovo});fecharModal();await abrirBaralhoBib(B.baralho);fichaCartaBib(idNovo);});
  if ($('#bsReg')) $('#bsReg').onclick=()=>seguro(()=>oficinaRegioes(B.baralho,id,urlBar(B.baralho,c.foto)));
  $('#bsOk').onclick = () => seguro(async () => { await api('bib_significado', {baralho: B.baralho, carta: id, texto: $('#bsTxt').value}); avisar('Significado guardado.'); fecharModal(); await abrirBaralhoBib(B.baralho); });
  $$('[data-esc]').forEach(b => b.onclick = () => seguro(async () => { await api('bib_ligar', {baralho: B.baralho, arquivo: b.dataset.esc, carta: id}); fecharModal(); await abrirBaralhoBib(B.baralho); }));
  if ($('#bsSolta')) $('#bsSolta').onclick = () => seguro(async () => { await api('bib_ligar', {baralho: B.baralho, arquivo: c.foto, carta: ''}); fecharModal(); await abrirBaralhoBib(B.baralho); });
}
function fotoSoltaBib(arq) {
  const B=BIB.b;
  modal(`<h2>Detalhes da carta</h2><div class="ficha-bib detalhes-acervo"><div class="bib-foto grande"><img src="${urlBar(B.baralho,arq)}" alt="Foto completa"></div><div><p class="sub">${esc(arq)}</p>${miniIdentBib(B)}<button class="btn ouro" id="fsOk">Salvar identificação</button><button class="btn s" id="fsCorte">✎ Editar / cortar imagem</button>${B.modelo==='maiores22'?'<button class="btn s" id="fs78">Mostrar os 78 arcanos</button>':''}<button class="btn s" id="fsCapa">Usar como capa</button><button class="btn s" id="fsOcr">Mover para manual e ler (OCR)</button><button class="btn s" id="fsArquivar">Arquivar foto</button><button class="btn s" onclick="fecharModal()">Fechar</button></div></div>`);
  ligarMiniIdentBib(B,'fsCarta','');
  $('#fsCorte').onclick=()=>seguro(async()=>{await garantirInternoBib(B);await oficinaSeparar(B,arq);});
  if($('#fs78'))$('#fs78').onclick=()=>seguro(async()=>{await api('bib_modelo',{baralho:B.baralho,modelo:'tarot78'});await abrirBaralhoBib(B.baralho);fotoSoltaBib(arq);});
  $('#fsOk').onclick=()=>seguro(async()=>{if(!$('#fsCarta').value)throw Error('Escolha a carta.');const idNovo=$('#fsCarta').value;await api('bib_ligar',{baralho:B.baralho,arquivo:arq,carta:idNovo});fecharModal();await abrirBaralhoBib(B.baralho);fichaCartaBib(idNovo);});
  $('#fsCapa').onclick=()=>seguro(async()=>{await api('bib_capa',{baralho:B.baralho,arquivo:arq});fecharModal();await abrirBaralhoBib(B.baralho);});
  $('#fsArquivar').onclick=()=>seguro(async()=>{if(!confirm('Arquivar esta foto? O original permanece disponível para restauração.'))return;await api('bib_arquivar',{baralho:B.baralho,arquivo:arq});fecharModal();await abrirBaralhoBib(B.baralho);});
  $('#fsOcr').onclick=()=>seguro(async()=>{await api('bib_pagina_classificar',{baralho:B.baralho,arquivo:arq,manual:true});const r=await api('bib_ocr',{baralho:B.baralho,arquivo:arq});fecharModal();await abrirBaralhoBib(B.baralho);mostrarSugestoesBib(r.sugestoes,r.texto);});
}
function opcoesCartaBib(B,sel=''){
 const grupos=[['maiores','Arcanos maiores'],['paus','Arcanos menores · Paus'],['copas','Arcanos menores · Copas'],['espadas','Arcanos menores · Espadas'],['ouros','Arcanos menores · Ouros']];
 const conhecidos=new Set(grupos.map(g=>g[0]));return '<option value="">— sem identificação —</option>'+[...grupos,['outros','Outros / oráculo']].map(([k,n])=>{const cs=B.cartas.filter(c=>k==='outros'?!conhecidos.has(c.naipe):c.naipe===k);return cs.length?`<optgroup label="${n}">${cs.map(c=>`<option value="${esc(c.id)}" ${c.id===sel?'selected':''}>${esc(c.nome)}${c.foto&&c.id!==sel?' (já tem foto)':''}</option>`).join('')}</optgroup>`:'';}).join('');
}
async function garantirInternoBib(B){const l=await api('bib_lista');if(l.baralhos.find(b=>b.nome===B.baralho)?.legado){if(!confirm('Copiar este baralho antigo para o acervo interno antes de editar? Os originais ficam intactos.'))throw Error('Edição cancelada');await api('bib_legado_importar',{baralho:B.baralho});}}
function abrirOriginalBib(){BIB.b=null;$('#aba-biblioteca').innerHTML=`<div class="vidro painel"><div class="linha entre"><h2>Tarô original · 78 cartas</h2><button class="btn s" id="origVolta">◀ Biblioteca</button><button class="btn ouro" id="origPadrao">Definir como padrão</button></div><div class="bib-cartas">${APP.cartas.map(c=>`<button class="bib-carta" data-original="${esc(c.id)}"><div class="bib-foto">${c.svg}</div><b>${esc(c.nome)}</b></button>`).join('')}</div></div>`;$('#origVolta').onclick=()=>APP.abrir.biblioteca();$('#origPadrao').onclick=()=>seguro(async()=>{await api('bib_padrao_salvar',{baralho:''});await APP.abrir.biblioteca();});$$('[data-original]').forEach(b=>b.onclick=()=>{const c=APP.cartas.find(x=>x.id===b.dataset.original);modal(`<h2>${esc(c.nome)}</h2><div class="ficha-bib"><div class="bib-foto grande">${c.svg}</div><div><p><b>Em pé:</b> ${esc(c.normal)}</p><p><b>Invertida:</b> ${esc(c.invertido)}</p><button class="btn s" onclick="fecharModal()">Fechar</button></div></div>`);});}
function editarInfoBib(B){modal(`<h2>Informações do acervo</h2><label>Nome<input id="biTitulo" value="${esc(B.titulo||B.baralho)}"></label><label>Classificação<select id="biClasse"><option value="baralho">Baralho</option><option value="manual">Manual</option><option value="outros">Outros documentos</option></select></label><label>Quantidade prevista de cartas (se for baralho)<input id="biTotal" type="number" min="1" max="200" value="${B.total||B.cartas.length}"></label><label>Manual de qual baralho?<select id="biVinculo"><option value="">Sem vínculo</option>${(BIB.lista?.baralhos||[]).filter(x=>x.nome!==B.baralho&&x.classe==='baralho').map(x=>`<option value="${esc(x.nome)}">${esc(x.titulo)}</option>`).join('')}</select></label><button class="btn ouro" id="biSave">Salvar informações</button>`);$('#biClasse').value=B.classe||'baralho';$('#biVinculo').value=B.manual_de||'';$('#biSave').onclick=()=>seguro(async()=>{await api('bib_catalogo',{baralho:B.baralho,titulo:$('#biTitulo').value,classe:$('#biClasse').value,total:+$('#biTotal').value,manual_de:$('#biVinculo').value});fecharModal();await abrirBaralhoBib(B.baralho);});}
function desenharDocumentoBib(){const B=BIB.b;$('#aba-biblioteca').innerHTML=`<div class="vidro painel"><div class="linha entre"><h2>${esc(B.titulo)} · ${esc(B.classe)}</h2><button id="docVolta" class="btn s">◀ Biblioteca</button><button id="docEdit" class="btn s">✎ Informações</button></div><p>Vínculo: ${esc(B.manual_de||'sem baralho associado')}. Ordene as páginas e selecione as que pertencem ao manual.</p><div id="docPags">${B.arquivos.map((a,i)=>`<div class="linha doc-pag"><input type="checkbox" checked value="${esc(a.arquivo)}"><img loading="lazy" src="${urlBar(B.baralho,a.arquivo)}" alt="Página ${i+1}"><span>${esc(a.arquivo)}</span><button class="btn s" data-doc-up>↑</button><button class="btn s" data-doc-down>↓</button></div>`).join('')}</div><button class="btn ouro" id="docPDF">Montar PDF e extrair texto</button><div id="docEstado"></div></div>`;$('#docVolta').onclick=()=>APP.abrir.biblioteca();$('#docEdit').onclick=()=>editarInfoBib(B);$$('[data-doc-up]').forEach(b=>b.onclick=()=>{let p=b.closest('.doc-pag');if(p.previousElementSibling)p.parentElement.insertBefore(p,p.previousElementSibling);});$$('[data-doc-down]').forEach(b=>b.onclick=()=>{let p=b.closest('.doc-pag');if(p.nextElementSibling)p.parentElement.insertBefore(p.nextElementSibling,p);});$('#docPDF').onclick=()=>seguro(async()=>{const bot=$('#docPDF');bot.disabled=true;try{const arquivos=$$('#docPags input:checked').map(e=>e.value),destino=B.manual_de||B.baralho;const r=await api('bib_manual_compilar',{baralho:B.baralho,destino,arquivos});$('#docEstado').innerHTML=`<p>PDF com ${r.paginas} páginas: <a href="/saida/${encodeURIComponent(r.arquivo)}" download>Baixar manual</a></p><div id="docOCR"></div>`;let falhas=0;for(let i=0;i<arquivos.length;i++){try{await api('bib_manual_pagina',{baralho:B.baralho,destino,arquivo:arquivos[i]});}catch(e){falhas++;}$('#docOCR').textContent=`Páginas processadas: ${i+1}/${arquivos.length} · falhas: ${falhas}`;}if(B.manual_de){avisar('Manual vinculado. Confira as sugestões de significado no baralho.');}else avisar('Manual preservado. Vincule-o a um baralho para cruzar os significados.');}finally{bot.disabled=false;}});}

function miniIdentBib(B,sel=''){
 const grupos=[['maiores','✦','Arcanos maiores'],['ouros','♦','Ouros'],['espadas','♠','Espadas'],['paus','♣','Paus'],['copas','♥','Copas'],['outros','…','Outros']];
 const conhecidos=new Set(grupos.slice(0,5).map(x=>x[0]));
 return `<div class="mini-ident"><h3>Qual é a carta?</h3><div class="mini-ident-grid">${grupos.map(([k,ic,n])=>{const cs=B.cartas.filter(c=>k==='outros'?!conhecidos.has(c.naipe):c.naipe===k);return `<label class="mini-lista" title="${n}"><span>${ic} ${k==='maiores'||k==='outros'?n:''}</span><select data-mini="${k}" aria-label="${n}" ${cs.length?'':'disabled'}><option value="">${cs.length?'Escolher…':'Sem cartas'}</option>${cs.map(c=>`<option value="${esc(c.id)}" ${c.id===sel?'selected':''}>${esc(c.nome)}</option>`).join('')}</select></label>`}).join('')}</div><input type="hidden" id="miniIdentValor" value="${esc(sel)}"><div id="miniSentido" aria-live="polite"></div></div>`;
}
function ligarMiniIdentBib(B,id,sel){
 const v=$('#miniIdentValor');v.id=id;
 const update=()=>{const c=B.cartas.find(x=>x.id===v.value),pad=APP.cartas.find(x=>x.id===v.value),e=$('#miniSentido');if(!c){e.innerHTML='';return;}const m=c.significado||pad?.normal||'';e.innerHTML=`<p><b>${esc(c.nome)}</b></p><p>${esc(m||'Sem significado cadastrado.')}</p><small>${esc(c.significado?(c.fonte||'Acervo'):(pad?'Significado original · não veio do manual':'Sem fonte cadastrada'))}</small>`;if($('#bsTxt'))$('#bsTxt').value=c.significado||'';};
 $$('[data-mini]').forEach(el=>el.onchange=()=>{if(el.value)$$('[data-mini]').filter(x=>x!==el).forEach(x=>x.value='');v.value=el.value;update();if(el.value&&el.value!==sel){const c=B.cartas.find(x=>x.id===el.value);if(c?.foto&&!confirm('Esta carta já tem uma foto. Substituir o vínculo? A foto antiga será preservada.')){v.value=sel;$$('[data-mini]').forEach(x=>x.value=Array.from(x.options).some(o=>o.value===sel)?sel:'');update();return;}$(id==='fsCarta'?'#fsOk':'#bsIdentOk')?.click();}});
 update();
 const img=$('#modalCorpo .bib-foto.grande img');if(img){const box=img.parentElement;const controls=document.createElement('div');controls.className='zoom-carta';controls.innerHTML='<label>Zoom <input type="range" min="100" max="300" value="100" step="10" aria-label="Zoom da carta"></label><button class="btn s" type="button">Ajustar inteira</button>';const wrap=document.createElement('div');wrap.className='zoom-coluna';box.before(wrap);wrap.append(box,controls);const r=controls.querySelector('input');box.classList.add('zoom-area');const zoom=()=>{box.classList.toggle('ampliada',+r.value>100);img.style.width=+r.value>100?r.value+'%':'';img.style.maxWidth=+r.value>100?'none':'';img.style.maxHeight=+r.value>100?'none':'';};r.oninput=zoom;controls.querySelector('button').onclick=()=>{r.value=100;zoom();box.scrollTo(0,0);};}
}

function baixarTextoBib(texto,nome){const u=URL.createObjectURL(new Blob([texto],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download=nome;a.click();setTimeout(()=>URL.revokeObjectURL(u),3000);}
function abrirPreviewManual(B,arquivo,lista){
  const paginas=lista?.length?lista:(B.manual_paginas||[]);let i=paginas.indexOf(arquivo);if(i<0)return;
  if($('#manualViewer'))return;
  const anterior=document.activeElement, el=document.createElement('section');el.id='manualViewer';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-labelledby','pvTitulo');
  el.innerHTML=`<header><div><h2 id="pvTitulo">${esc(B.titulo)}</h2><p id="pvInfo" aria-live="polite"></p></div><button class="btn s" id="pvFechar">Voltar às páginas ✕</button></header><div id="pvArea" tabindex="0" aria-label="Página ampliável e rolável"><img id="pvImagem" alt="Página do manual"></div><footer><button class="btn s" id="pvPrev">◀ Anterior</button><button class="btn s" id="pvMenos" aria-label="Reduzir zoom">−</button><input id="pvZoom" type="range" min="100" max="600" step="25" value="100" aria-label="Zoom da página"><button class="btn s" id="pvMais" aria-label="Aumentar zoom">+</button><button class="btn s" id="pvFit">Imagem inteira</button><button class="btn s" id="pvCapa">Usar como capa</button><button class="btn s" id="pvNext">Próxima ▶</button></footer><p id="pvStatus" role="status"></p>`;
  document.body.append(el);const q=x=>el.querySelector(x), img=q('#pvImagem'), area=q('#pvArea'), range=q('#pvZoom'), modalAntigo=$('#modal');
  modalAntigo.inert=true;
  const zoom=()=>{if(!img.naturalWidth)return;const fit=Math.min(area.clientWidth/img.naturalWidth,area.clientHeight/img.naturalHeight);img.style.width=Math.max(1,Math.floor(img.naturalWidth*fit*(+range.value/100)))+'px';img.style.height='auto';q('#pvFit').textContent=range.value+'% · Inteira';};
  const render=()=>{const atual=paginas[i];q('#pvInfo').textContent=`Página ${i+1} / ${paginas.length} · ${atual}`;q('#pvStatus').textContent='';q('#pvPrev').disabled=i===0;q('#pvNext').disabled=i===paginas.length-1;range.value=100;area.scrollTop=area.scrollLeft=0;img.style.width='';img.src=urlBar(B.baralho,atual);if(img.complete)zoom();};
  const close=()=>{window.removeEventListener('resize',zoom);document.removeEventListener('keydown',keys,true);el.remove();modalAntigo.inert=false;anterior?.focus();};
  const step=d=>{if(i+d>=0&&i+d<paginas.length){i+=d;render();}};
  const keys=e=>{if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();}else if(e.target!==range&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();e.stopImmediatePropagation();step(e.key==='ArrowLeft'?-1:1);}else if(e.key==='Tab'){const f=[...el.querySelectorAll('button:not(:disabled),input,[tabindex="0"]')];if(e.shiftKey&&document.activeElement===f[0]){e.preventDefault();f.at(-1).focus();}else if(!e.shiftKey&&document.activeElement===f.at(-1)){e.preventDefault();f[0].focus();}}};
  img.onload=zoom;img.onerror=()=>q('#pvStatus').textContent='Não foi possível abrir a imagem original.';range.oninput=zoom;
  q('#pvMenos').onclick=()=>{range.value=Math.max(100,+range.value-25);zoom();};q('#pvMais').onclick=()=>{range.value=Math.min(600,+range.value+25);zoom();};q('#pvFit').onclick=()=>{range.value=100;zoom();area.scrollTop=area.scrollLeft=0;};
  q('#pvPrev').onclick=()=>step(-1);q('#pvNext').onclick=()=>step(1);q('#pvFechar').onclick=close;
  q('#pvCapa').onclick=()=>seguro(async()=>{const arq=paginas[i];await api('bib_capa',{baralho:B.baralho,arquivo:arq});B.capa=arq;if(BIB.b?.baralho===B.baralho)BIB.b.capa=arq;q('#pvStatus').textContent='Capa do baralho atualizada.';});
  window.addEventListener('resize',zoom);document.addEventListener('keydown',keys,true);render();q('#pvFechar').focus();
}

async function abrirTextoManual(B){return seguro(async()=>{const r=await api('bib_manual_texto_integral',{baralho:B.baralho});modal(`<h2>Manual convertido em texto</h2><p class="sub">${r.paginas} registros · texto original preservado</p><pre class="ocr-txt">${esc(r.texto||'Nenhuma página foi convertida ainda.')}</pre><button class="btn ouro" id="baixarManualTxt" ${r.texto?'':'disabled'}>Baixar TXT</button> <button class="btn s" onclick="fecharModal()">Fechar</button>`);$('#baixarManualTxt').onclick=()=>baixarTextoBib(r.texto,'manual.txt');});}
function abrirPastaManual(B){
 const paginas=B.manual_paginas||[];
 modal(`<h2>📁 Manual em fotos · ${esc(B.titulo)}</h2><p class="sub">Somente páginas do manual. As cartas ficam na galeria do baralho. Clique na miniatura para expandir bem grande.</p><div class="linha"><button class="btn s" id="pgTodos">Selecionar todos</button><button class="btn s" id="pgNenhum">Desmarcar todos</button><button class="btn ouro" id="pgConverter">Converter selecionadas</button><button class="btn s" id="pgSalvarOrdem">Salvar ordem</button></div><div id="pgEstado" role="status"></div><div id="pgLista">${paginas.map((a,i)=>`<div class="linha doc-pag"><input type="checkbox" checked value="${esc(a)}" aria-label="Selecionar página ${i+1}"><button class="thumb-manual" type="button" data-preview="${i}" title="Expandir página ${i+1}"><img loading="lazy" src="${urlBar(B.baralho,a)}" alt="Página ${i+1}"></button><span>${esc(a)}</span><button class="btn s" data-up>↑</button><button class="btn s" data-down>↓</button><button class="btn s" data-carta="${esc(a)}">Mover para cartas</button></div>`).join('')||'<p>Nenhuma página de foto neste grupo.</p>'}</div><h3>Arquivos do manual</h3>${(B.manual_anexos||[]).map(v=>`<p><button class="btn s" data-anexo="${esc(v.arquivo)}">Abrir / baixar ${esc(v.arquivo)}</button> · ${Math.ceil(v.bytes/1024)} KB</p>`).join('')||'<p class="sub">Nenhum arquivo registrado.</p>'}<button class="btn s" onclick="fecharModal()">Fechar</button>`);
 $$('[data-anexo]').forEach(b=>b.onclick=()=>seguro(async()=>{const r=await api('bib_manual_baixar',{baralho:B.baralho,arquivo:b.dataset.anexo});const raw=Uint8Array.from(atob(r.base64),c=>c.charCodeAt(0));const u=URL.createObjectURL(new Blob([raw],{type:r.mime}));const a=document.createElement('a');a.href=u;a.download=r.arquivo;a.click();setTimeout(()=>URL.revokeObjectURL(u),3000);}));
 $$('#pgLista [data-preview]').forEach(b=>b.onclick=()=>abrirPreviewManual(B,paginas[+b.dataset.preview],$$('#pgLista .doc-pag input').map(e=>e.value)));
 $('#pgSalvarOrdem').onclick=()=>seguro(async()=>{const arquivos=$$('#pgLista .doc-pag input').map(e=>e.value);await api('bib_manual_ordem',{baralho:B.baralho,arquivos});B.manual_paginas=arquivos;$('#pgEstado').textContent='Ordem das páginas salva.';});
 $('#pgTodos').onclick=()=>$$('#pgLista input').forEach(e=>e.checked=true);$('#pgNenhum').onclick=()=>$$('#pgLista input').forEach(e=>e.checked=false);
 $$('#pgLista [data-up]').forEach(b=>b.onclick=()=>{const p=b.closest('.doc-pag');if(p.previousElementSibling)p.parentNode.insertBefore(p,p.previousElementSibling);});$$('#pgLista [data-down]').forEach(b=>b.onclick=()=>{const p=b.closest('.doc-pag');if(p.nextElementSibling)p.parentNode.insertBefore(p.nextElementSibling,p);});
 $$('#pgLista [data-carta]').forEach(b=>b.onclick=()=>seguro(async()=>{if(!confirm('Esta página é uma carta?'))return;await api('bib_pagina_classificar',{baralho:B.baralho,arquivo:b.dataset.carta,manual:false});await abrirBaralhoBib(B.baralho);abrirPastaManual(BIB.b);}));
 $('#pgConverter').onclick=()=>seguro(async()=>{const arquivos=$$('#pgLista input:checked').map(e=>e.value);if(!arquivos.length)throw Error('Selecione páginas.');const bot=$('#pgConverter'),estado=$('#pgEstado');bot.disabled=true;let falhas=[];try{const destino=B.manual_de||B.baralho;const r=await api('bib_manual_compilar',{baralho:B.baralho,destino,arquivos});estado.textContent='PDF salvo. Convertendo texto…';for(let i=0;i<arquivos.length;i++){try{const pg=await api('bib_manual_pagina',{baralho:B.baralho,destino,arquivo:arquivos[i]});if(!pg.texto)falhas.push(arquivos[i]);}catch(e){falhas.push(arquivos[i]);}estado.textContent=`Páginas ${i+1}/${arquivos.length} · sem texto/falhas ${falhas.length}`;}BIB.b=await api('bib_abrir',{baralho:B.baralho});desenharBaralhoBib();estado.textContent=`PDF salvo · ${arquivos.length-falhas.length} páginas com texto · ${falhas.length} sem texto. ${falhas.join(', ')}`;const t=await api('bib_manual_texto_integral',{baralho:B.baralho});if(t.texto){const x=document.createElement('button');x.className='btn s';x.textContent='Baixar texto convertido';x.onclick=()=>baixarTextoBib(t.texto,'manual.txt');estado.append(x);} }finally{bot.disabled=false;}});
}
