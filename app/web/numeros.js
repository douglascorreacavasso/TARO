// TARÔ · tela «Números» (01/12/2026). Só o perfil do dono vê esta aba. Nenhum texto desta tela descreve a finalidade (pedido do doug).
// O programa só descreve as cartas em números; os números escolhidos e o correto são do dono; a base mede contra o acaso.
'use strict';
(() => {
  const FAIXA = 60, TAM_CORRETO = 6;
  const NUM = { id: null, escolhidos: new Set(), correto: new Set(), cartas: [], manual: [] };

  window.numerosVisibilidade = () => {
    const b = document.getElementById('bNumeros'); if (!b) return;
    b.hidden = !!window.TARO_WEB || APP.perfil !== 'doug';
    if (b.hidden && APP.aba === 'numeros') abrirAba('inicio');
  };

  function grade(alvo, conjunto, limite, aoMudar) {
    alvo.innerHTML = Array.from({ length: FAIXA }, (_, i) => `<button type="button" class="num-b" data-n="${i + 1}">${i + 1}</button>`).join('');
    const pinta = () => alvo.querySelectorAll('.num-b').forEach(b => b.classList.toggle('on', conjunto.has(+b.dataset.n)));
    alvo.onclick = ev => {
      const b = ev.target.closest('.num-b'); if (!b) return;
      const n = +b.dataset.n;
      if (conjunto.has(n)) conjunto.delete(n); else if (conjunto.size < limite) conjunto.add(n); else { avisar(`No máximo ${limite} números aqui.`, true); return; }
      pinta(); aoMudar && aoMudar();
    };
    pinta();
    return pinta;
  }

  function tabelaCartas(infos, resumo) {
    return `<table class="tab"><tr><th>Carta</th><th>Nº</th><th>1 a 9</th><th>até 22</th><th>Naipe</th><th>Sentido</th></tr>${infos.map(c =>
      `<tr><td><b>${esc(c.nome)}</b>${c.invertida ? ' <span class="sub">(invertida)</span>' : ''}</td><td>${c.valor}</td><td>${c.red9}</td><td>${c.red22}</td><td>${esc(c.naipe)}${c.elemento ? ' · ' + esc(c.elemento) : ''}</td><td class="sub">${esc(c.sentido)}</td></tr>`).join('')}</table>
      <p class="sub">Juntas: soma ${resumo.soma} (reduzida: ${resumo.soma_red9} e ${resumo.soma_red22}) · ${Object.entries(resumo.naipes).map(([k, v]) => `${esc(k)} ${v}`).join(', ')}${resumo.invertidas ? ' · invertidas ' + resumo.invertidas : ''}${resumo.repetidos.length ? ' · repetidos: ' + resumo.repetidos.join(', ') : ''}</p>`;
  }

  async function abrir() {
    if (!APP.ini) await carregarInicio();
    const tipos = Object.entries(APP.ini.baralhos || {}).map(([k, t]) => `<option value="${k}">${esc(t.nome)}</option>`).join('');
    const nomes = (APP.cartas || []).map(c => `<option value="${esc(c.nome)}">`).join('');
    $('#aba-numeros').innerHTML = `
      <div class="duas">
        <div class="vidro painel"><h2>Nova leitura</h2>
          <div class="linha"><label>Baralho<select id="nmBar">${tipos}</select></label><label>Cartas<input id="nmQtd" type="number" min="1" max="20" value="3" style="width:5rem"></label>
            <label class="chk"><input type="checkbox" id="nmInv" checked> invertidas</label><button class="btn" id="nmTirar">Tirar</button></div>
          <details><summary class="sub">Ou digitar as cartas que tirei no baralho físico</summary>
            <div class="linha"><input id="nmNome" list="nmLista" placeholder="nome da carta" style="min-width:14rem"><datalist id="nmLista">${nomes}</datalist>
              <label class="chk"><input type="checkbox" id="nmManInv"> invertida</label><button class="btn s" id="nmAdd">Juntar</button></div>
            <div id="nmMan" class="sub"></div><button class="btn s" id="nmUsar" hidden>Usar estas cartas</button></details>
        </div>
        <div class="vidro painel" id="nmPlacar"></div>
      </div>
      <div class="vidro painel" id="nmMarcar"></div>
      <div class="vidro painel" id="nmLeitura"><p class="vazio">Tire as cartas ou abra uma leitura da lista.</p></div>
      <div class="vidro painel"><h2>Leituras</h2><div id="nmLista2"></div></div>`;
    $('#nmTirar').onclick = () => seguro(async () => {
      const r = await api('num_nova', { dados: { tipo_baralho: $('#nmBar').value, quantidade: +$('#nmQtd').value, invertidas: $('#nmInv').checked } });
      await mostrar(r.id); await lista();
    });
    $('#nmAdd').onclick = () => {
      const nome = $('#nmNome').value.trim().toLowerCase();
      const c = (APP.cartas || []).find(x => x.nome.toLowerCase() === nome);
      if (!c) { avisar('Escolha o nome na lista de cartas.', true); return; }
      if (NUM.manual.some(x => x.id === c.id)) { avisar('Essa carta já está.', true); return; }
      NUM.manual.push({ id: c.id, invertida: $('#nmManInv').checked }); $('#nmNome').value = '';
      $('#nmMan').textContent = NUM.manual.map(x => nomeCarta(x.id) + (x.invertida ? ' (inv.)' : '')).join(' · '); $('#nmUsar').hidden = false;
    };
    $('#nmUsar').onclick = () => seguro(async () => {
      const r = await api('num_nova', { dados: { cartas: NUM.manual } });
      NUM.manual = []; $('#nmMan').textContent = ''; $('#nmUsar').hidden = true; await mostrar(r.id); await lista();
    });
    marcar();
    await lista();
  }

  // ---------------------------------------------------------------- marcar as cartas na ordem: por clique ou por fala (06/12)
  const SEL = [];                          // [{id, invertida}] na ordem em que foram marcadas
  const ESC = { ouvindo: false, fila: Promise.resolve(), fluxo: null, ctx: null, rec: null, timer: null };
  const GRUPOS = [['m', 'Arcanos maiores'], ['paus', 'Paus'], ['copas', 'Copas'], ['espadas', 'Espadas'], ['ouros', 'Ouros']];

  function marcar() {
    const cartas = APP.cartas || [];
    $('#nmMarcar').innerHTML = `<h2>Marcar as cartas na ordem</h2>
      <p class="sub">Clique nas cartas na ordem em que saíram, ou fale. Clique outra vez para tirar. Depois é só calcular.</p>
      <div class="mk-lista" id="mkLista"></div>
      <div class="linha"><button class="btn" id="mkCalc">Calcular</button><button class="btn s" id="mkDesf">Desfazer a última</button><button class="btn s" id="mkLimpa">Limpar</button></div>
      <div class="mk-voz">
        <div class="linha"><button class="btn s" id="mkMic">🎤 Falar</button><span class="sub" id="mkEstado"></span></div>
        <div class="linha"><input id="mkTexto" placeholder="ou digite como falaria: três de espadas, a lua invertida e calcular" style="flex:1;min-width:18rem" maxlength="600"><button class="btn s" id="mkEnviar">Enviar</button></div>
        <div id="mkEco" class="sub" aria-live="polite"></div>
      </div>
      <details open><summary class="sub">Todas as cartas</summary><div id="mkGrade">${GRUPOS.map(([g, nome]) => `<h3>${nome}</h3><div class="mk-grade">${cartas.filter(c => (g === 'm' ? c.id.startsWith('m') && !c.id.includes('_') : c.id.startsWith(g + '_'))).map(c =>
        `<button type="button" class="mk-c" data-id="${c.id}" title="${esc(c.nome)}"><span class="mk-n">${esc(c.nome)}</span><span class="mk-o"></span></button>`).join('')}</div>`).join('')}</div></details>`;
    $('#mkGrade').onclick = ev => {
      const b = ev.target.closest('.mk-c'); if (!b) return;
      const i = SEL.findIndex(x => x.id === b.dataset.id);
      if (i >= 0) SEL.splice(i, 1);
      else if (SEL.length >= 20) { avisar('No máximo 20 cartas.', true); return; }
      else SEL.push({ id: b.dataset.id, invertida: false });
      pintar();
    };
    $('#mkLista').onclick = ev => {
      const t = ev.target.closest('[data-inv]'); if (t) { SEL[+t.dataset.inv].invertida = !SEL[+t.dataset.inv].invertida; pintar(); return; }
      const x = ev.target.closest('[data-rem]'); if (x) { SEL.splice(+x.dataset.rem, 1); pintar(); }
    };
    $('#mkDesf').onclick = () => { SEL.pop(); pintar(); };
    $('#mkLimpa').onclick = () => { SEL.length = 0; pintar(); $('#mkEco').textContent = ''; };
    $('#mkCalc').onclick = () => seguro(calcularSel);
    $('#mkEnviar').onclick = () => seguro(enviarTexto);
    $('#mkTexto').onkeydown = ev => { if (ev.key === 'Enter') seguro(enviarTexto); };
    $('#mkMic').onclick = () => seguro(alternarMic);
    pintar();
    api('num_voz_estado').then(r => {
      $('#mkEstado').textContent = r.disponivel ? 'Voz local pronta (nada sai deste computador).' : (r.motivo + ' Dá para digitar a frase ao lado.'); if (!r.disponivel) $('#mkMic').disabled = true;
      if (r.disponivel && !window.isSecureContext) {                       // celular pela rede de casa: o navegador só libera o microfone em conexão segura
        $('#mkMic').disabled = true; $('#mkEstado').textContent = 'Aqui o microfone do navegador fica bloqueado (conexão não segura). Use o ditado do teclado do celular no campo ao lado.';
      }
    })
      .catch(() => { $('#mkEstado').textContent = ''; });
  }

  function pintar() {
    const lista = $('#mkLista'); if (!lista) return;
    lista.innerHTML = SEL.length ? SEL.map((c, i) => `<span class="mk-chip${c.invertida ? ' inv' : ''}"><b>${i + 1}</b> ${esc(nomeCarta(c.id))}${c.invertida ? ' <i>(invertida)</i>' : ''}
        <button type="button" class="mk-x" data-inv="${i}" title="virar de cabeça para baixo">⟲</button><button type="button" class="mk-x" data-rem="${i}" title="tirar">✕</button></span>`).join('') : '<span class="sub">Nenhuma carta marcada ainda.</span>';
    $$('#mkGrade .mk-c').forEach(b => {
      const i = SEL.findIndex(x => x.id === b.dataset.id);
      b.classList.toggle('on', i >= 0); b.querySelector('.mk-o').textContent = i >= 0 ? String(i + 1) : '';
    });
    $('#mkCalc').disabled = !SEL.length;
  }

  async function calcularSel() {
    if (!SEL.length) { avisar('Marque pelo menos uma carta.', true); return; }
    const r = await api('num_nova', { dados: { cartas: SEL.map(c => ({ id: c.id, invertida: c.invertida })) } });
    SEL.length = 0; pintar(); $('#mkEco').textContent = ''; await mostrar(r.id); await lista();
  }

  async function aplicarFala(r) {
    SEL.length = 0; r.cartas.forEach(c => SEL.push({ id: c.id, invertida: !!c.invertida })); pintar();
    const partes = [];
    if (r.texto) partes.push(`Ouvi: «${esc(r.texto)}»`);
    if (r.nao_entendi && r.nao_entendi.length) partes.push(`<span class="mk-aviso">Não entendi: ${r.nao_entendi.map(esc).join(', ')}</span>`);
    (r.avisos || []).forEach(a => partes.push(`<span class="mk-aviso">${esc(a)}</span>`));
    $('#mkEco').innerHTML = partes.join('<br>');
    if (r.leitura) { SEL.length = 0; pintar(); await mostrar(r.leitura); await lista(); }
  }

  function enviarPedido(extra) {
    // um pedido por vez e na ordem em que foram falados: cada um parte das cartas que o anterior deixou
    ESC.fila = ESC.fila.then(async () => {
      try { await aplicarFala(await api('num_falar', { dados: Object.assign({ cartas: SEL.map(c => ({ id: c.id, invertida: c.invertida })) }, extra) })); }
      catch (e) { avisar(e.message, true); }
    });
    return ESC.fila;
  }
  async function enviarTexto() {
    const t = $('#mkTexto').value.trim(); if (!t) return;
    $('#mkTexto').value = ''; await enviarPedido({ texto: t });
  }

  // ---- microfone: cada frase vira um pedacinho de áudio que vai para o motor LOCAL; o corte é pelo silêncio
  async function alternarMic() {
    if (ESC.ouvindo) { pararMic(); return; }
    if (!navigator.mediaDevices || !window.MediaRecorder) { avisar('Este navegador não deixa usar o microfone. Digite a frase ao lado.', true); return; }
    try { ESC.fluxo = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }); }
    catch (e) { avisar('Não consegui abrir o microfone. Confira a permissão, ou digite a frase ao lado.', true); return; }
    ESC.ctx = new (window.AudioContext || window.webkitAudioContext)();
    const an = ESC.ctx.createAnalyser(); an.fftSize = 1024; ESC.ctx.createMediaStreamSource(ESC.fluxo).connect(an);
    const buf = new Float32Array(an.fftSize);
    ESC.ouvindo = true; $('#mkMic').textContent = '⏹ Parar de ouvir'; $('#mkEstado').textContent = 'Ouvindo… fale uma carta ou várias e diga «calcular» no fim.';
    let gravando = false, ini = 0, ultimoSom = 0, pedacos = [], limiar = 0.02;
    const mime = ['audio/webm;codecs=opus', 'audio/webm', 'audio/ogg;codecs=opus', 'audio/mp4'].find(m => MediaRecorder.isTypeSupported(m)) || '';
    const ext = mime.includes('ogg') ? 'ogg' : mime.includes('mp4') ? 'mp4' : 'webm';
    const comecar = () => {
      pedacos = []; ESC.rec = new MediaRecorder(ESC.fluxo, mime ? { mimeType: mime } : undefined);
      ESC.rec.ondataavailable = e => { if (e.data && e.data.size) pedacos.push(e.data); };
      ESC.rec.onstop = () => { const blob = new Blob(pedacos, { type: mime || 'audio/webm' }); if (blob.size > 2500 && ESC.ouvindo !== 'cancelado') mandarAudio(blob, ext); };
      ESC.rec.start(); gravando = true; ini = performance.now(); $('#mkEstado').textContent = 'Ouvindo você…';
    };
    const parar = () => { gravando = false; if (ESC.rec && ESC.rec.state !== 'inactive') ESC.rec.stop(); $('#mkEstado').textContent = 'Entendendo…'; };
    ESC.timer = setInterval(() => {
      an.getFloatTimeDomainData(buf); let s = 0; for (let i = 0; i < buf.length; i++) s += buf[i] * buf[i];
      const rms = Math.sqrt(s / buf.length), agora = performance.now();
      if (rms > limiar) { ultimoSom = agora; if (!gravando) comecar(); }
      else if (gravando && (agora - ultimoSom > 1100 || agora - ini > 20000)) parar();
      if (gravando && agora - ini > 20000) parar();
    }, 80);
  }
  function pararMic() {
    ESC.ouvindo = 'cancelado'; clearInterval(ESC.timer);
    try { if (ESC.rec && ESC.rec.state !== 'inactive') ESC.rec.stop(); } catch (e) { /* já parado */ }
    if (ESC.fluxo) ESC.fluxo.getTracks().forEach(t => t.stop());
    if (ESC.ctx) ESC.ctx.close().catch(() => {});
    ESC.ouvindo = false; ESC.fluxo = ESC.ctx = ESC.rec = null;
    const b = $('#mkMic'); if (b) b.textContent = '🎤 Falar'; const e = $('#mkEstado'); if (e) e.textContent = 'Microfone desligado.';
  }
  function mandarAudio(blob, ext) {
    const fr = new FileReader();
    fr.onload = () => {
      const b64 = String(fr.result).split(',')[1] || '';
      enviarPedido({ audio_b64: b64, ext }).then(() => { if (ESC.ouvindo === true) $('#mkEstado').textContent = 'Ouvindo… fale a próxima carta.'; });
    };
    fr.readAsDataURL(blob);
  }
  window.numerosParar = () => { if (ESC.ouvindo) pararMic(); };

  async function mostrar(id) {
    const e = await api('num_ver', { id });
    NUM.id = id; NUM.escolhidos = new Set(e.escolhidos || []); NUM.correto = new Set(e.correto || []);
    const fechada = !!(e.correto && e.correto.length);
    $('#nmLeitura').innerHTML = `<h2>Leitura ${esc(e.criado.replace('T', ' '))}</h2>${tabelaCartas(e.cartas_info, e.resumo)}
      <p class="sub">O programa só descreve as cartas. Os números abaixo são seus.</p>
      <h3>Meus números <span class="sub" id="nmQE"></span></h3><div class="num-grade" id="nmGradeE"></div>
      <div class="linha"><input id="nmNota" placeholder="anotação (opcional)" maxlength="300" style="min-width:18rem" value="${esc(e.nota || '')}" ${fechada ? 'disabled' : ''}>
        <button class="btn" id="nmGuardar" ${fechada ? 'disabled' : ''}>Guardar meus números</button></div>
      <h3>O correto era isto <span class="sub" id="nmQC"></span></h3><div class="num-grade" id="nmGradeC"></div>
      <div class="linha"><button class="btn" id="nmFechar">Fechar a leitura</button></div><div id="nmRes">${fechada ? resultadoTxt(e) : ''}</div>`;
    const qe = () => { $('#nmQE').textContent = `(${NUM.escolhidos.size} marcados)`; }, qc = () => { $('#nmQC').textContent = `(${NUM.correto.size} de ${TAM_CORRETO})`; };
    if (!fechada) grade($('#nmGradeE'), NUM.escolhidos, 30, qe); else grade($('#nmGradeE'), NUM.escolhidos, 0, null);
    grade($('#nmGradeC'), NUM.correto, TAM_CORRETO, qc);
    qe(); qc();
    $('#nmGuardar').onclick = () => seguro(async () => {
      await api('num_escolher', { id, numeros: [...NUM.escolhidos].sort((a, b) => a - b), nota: $('#nmNota').value }); avisar('Guardado.'); await lista();
    });
    $('#nmFechar').onclick = () => seguro(async () => {
      if (NUM.correto.size !== TAM_CORRETO) { avisar(`Marque exatamente ${TAM_CORRETO} números.`, true); return; }
      if (!fechada && !confirm('Depois de fechar, os seus números desta leitura ficam travados. Fechar?')) return;
      const r = await api('num_correto', { id, numeros: [...NUM.correto].sort((a, b) => a - b) });
      await mostrar(id); await lista();
    });
  }

  function resultadoTxt(e) {
    return `<p><b>${e.acertos} acerto(s)</b> com ${(e.escolhidos || []).length} números (acaso: ${Number(e.esperado).toFixed(2)})${e.acertos_crus === null || e.acertos_crus === undefined ? '' : ` · só os números das cartas: ${e.acertos_crus}`}.</p>`;
  }

  async function lista() {
    const r = await api('num_lista');
    const p = r.placar;
    const linha = (rot, b) => b ? `<tr><td>${rot}</td><td>${b.n}</td><td>${b.acertos}</td><td>${b.esperado_acaso}</td><td>${b.z}</td><td>${b.p_exato}</td></tr>` : '';
    $('#nmPlacar').innerHTML = `<h2>Base e medição</h2><p class="sub">${p.n_leituras} leitura(s) · ${p.n_medidas} medida(s) · ${p.aguardando} aguardando o correto</p>
      ${p.meus ? `<table class="tab"><tr><th></th><th>Leituras</th><th>Acertos</th><th>Acaso</th><th>z</th><th>p exato</th></tr>${linha('Meus números', p.meus)}${linha('Só os números das cartas', p.crus)}</table>` : ''}
      <p>${esc(p.texto)}</p>${p.tendencia ? `<p class="sub">${esc(p.tendencia.texto)}</p>` : ''}`;
    $('#nmLista2').innerHTML = r.entradas.length ? `<table class="tab"><tr><th>Quando</th><th>Cartas</th><th>Meus</th><th>Acertos</th><th></th></tr>${r.entradas.map(e =>
      `<tr><td>${esc(e.criado.replace('T', ' '))}</td><td class="sub">${(e.cartas || []).map(c => esc(nomeCarta(c.id))).join(', ')}</td><td>${e.escolhidos ? e.escolhidos.length : '—'}</td>
       <td>${e.correto ? e.acertos + ' (acaso ' + Number(e.esperado).toFixed(2) + ')' : '<span class="sub">aguardando</span>'}</td>
       <td><button class="btn s" data-nabrir="${e.id}">abrir</button> <button class="btn s" data-nrem="${e.id}">remover</button></td></tr>`).join('')}</table>` : '<p class="vazio">Nenhuma leitura ainda.</p>';
    $$('#nmLista2 [data-nabrir]').forEach(b => b.onclick = () => seguro(() => mostrar(b.dataset.nabrir)));
    $$('#nmLista2 [data-nrem]').forEach(b => b.onclick = () => seguro(async () => {
      const motivo = prompt('Remover esta leitura? Escreva o motivo (fica registrado).'); if (!motivo) return;
      await api('num_remover', { id: b.dataset.nrem, motivo }); $('#nmLeitura').innerHTML = '<p class="vazio">Removida.</p>'; await lista();
    }));
  }

  APP.abrir.numeros = abrir;
})();
