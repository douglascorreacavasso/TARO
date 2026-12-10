// TARÔ · manual do baralho (06/12/2026): no fim da tela de cada baralho (aba Baralhos), um manual escrito por você: tipo, escola, descrição, como você lê
// com ele, observações e uma nota para cada carta. Pode virar um documento. O programa só guarda o texto; a pasta dos baralhos não é alterada.
'use strict';
(() => {
  const abrirOriginal = window.abrirBaralho;
  window.abrirBaralho = async function (nome, mesa) {
    const r = await abrirOriginal.apply(this, arguments);
    seguro(() => anexar(nome));
    return r;
  };

  async function anexar(nome) {
    const alvo = document.getElementById('barCorpo'); if (!alvo) return;
    const m = await api('mb_ver', { baralho: nome });
    const vis = APP.perfil === 'visitante';
    const tipos = Object.entries(m.tipos).map(([k, v]) => `<option value="${k}"${m.tipo === k ? ' selected' : ''}>${esc(v)}</option>`).join('');
    const escolas = m.escolas.map(e => `<option value="${e}"${m.escola === e ? ' selected' : ''}>${esc(e.charAt(0).toUpperCase() + e.slice(1))}</option>`).join('');
    const caixa = document.createElement('div');
    caixa.className = 'vidro painel'; caixa.id = 'mbCaixa'; caixa.style.marginTop = '1rem';
    caixa.innerHTML = `<details><summary><h2 style="display:inline">Manual deste baralho</h2> <span class="sub">${m.anotadas} de 78 cartas anotadas${m.atualizado ? ' · salvo em ' + esc(m.atualizado.slice(0, 16).replace('T', ' ')) : ''}</span></summary>
      <p class="sub">Escreva aqui o que é só seu sobre este baralho. ${vis ? 'Visitante pode ver, mas não grava.' : 'O programa guarda o texto e não mexe na pasta dos baralhos.'}</p>
      <div class="linha"><label>Tipo<select id="mbTipo"><option value="">não informado${m.tipo_sugerido.length ? ' (parece: ' + esc(m.tipo_sugerido.map(k => m.tipos[k]).join(' ou ')) + ')' : ''}</option>${tipos}</select></label>
        <label>Escola<select id="mbEscola"><option value="">não informada</option>${escolas}</select></label></div>
      <label>Descrição (quem fez, de onde veio, como é)</label><textarea id="mbDesc" rows="2" maxlength="500">${esc(m.descricao)}</textarea>
      <label>Como eu leio com este baralho</label><textarea id="mbRegras" rows="3" maxlength="1500">${esc(m.regras)}</textarea>
      <label>Observações</label><textarea id="mbNotas" rows="3" maxlength="3000">${esc(m.notas)}</textarea>
      <h3>Uma nota por carta <input id="mbBusca" placeholder="buscar carta" style="width:11rem;margin-left:.6rem"></h3>
      <div id="mbCartas" class="mb-cartas">${APP.cartas.map(c => `<div class="mb-linha" data-nome="${esc(c.nome.toLowerCase())}"><b>${esc(c.nome)}</b><input data-c="${c.id}" maxlength="300" value="${esc(m.cartas[c.id] || '')}" placeholder="como este baralho mostra esta carta"></div>`).join('')}</div>
      <div class="linha"><button class="btn" id="mbSalvar" ${vis ? 'disabled' : ''}>Salvar o manual</button><button class="btn s" id="mbDoc" ${vis ? 'disabled' : ''}>Gerar o documento</button></div>
      <div id="mbRes" class="sub"></div></details>`;
    const antigo = document.getElementById('mbCaixa'); if (antigo) antigo.remove();
    alvo.appendChild(caixa);
    const coletar = () => ({ tipo: $('#mbTipo').value, escola: $('#mbEscola').value, descricao: $('#mbDesc').value, regras: $('#mbRegras').value, notas: $('#mbNotas').value,
      cartas: Object.fromEntries([...document.querySelectorAll('#mbCartas input[data-c]')].filter(i => i.value.trim()).map(i => [i.dataset.c, i.value])) });
    $('#mbBusca').oninput = () => { const b = $('#mbBusca').value.trim().toLowerCase(); document.querySelectorAll('#mbCartas .mb-linha').forEach(l => { l.hidden = !!b && !l.dataset.nome.includes(b); }); };
    $('#mbSalvar').onclick = () => seguro(async () => { const r = await api('mb_salvar', { baralho: nome, dados: coletar() }); $('#mbRes').textContent = `Salvo. ${r.anotadas} de 78 cartas anotadas.`; avisar('Manual salvo.'); });
    $('#mbDoc').onclick = () => seguro(async () => {
      await api('mb_salvar', { baralho: nome, dados: coletar() });
      const r = await api('mb_documento', { baralho: nome });
      $('#mbRes').innerHTML = `Documento gerado (${esc(r.formato)}): <code>${esc(r.arquivo)}</code>`;
    });
  }
})();
