// TARÔ · editor de tiragens próprias (01/12/2026): crie, ordene, duplique e apague as suas tiragens. Elas entram na lista «Tiragem» (grupo «Minhas tiragens»).
// As tiragens do acervo nunca são alteradas aqui. Apagar só esconde: as leituras antigas continuam abrindo.
'use strict';
(() => {
  const ED = { id: null, nome: '', pos: ['', ''], lista: [], limites: { max_posicoes: 12, max_texto: 60, max_nome: 60 } };
  const abrirSubOriginal = window.abrirSub;
  window.abrirSub = function (nome) { const r = abrirSubOriginal.apply(this, arguments); if (nome === 'editor') seguro(abrir); return r; };

  function ler() {            // passa o que está nos campos para o estado
    const n = document.getElementById('edNome'); if (n) ED.nome = n.value;
    document.querySelectorAll('#edPos input').forEach((el, i) => { ED.pos[i] = el.value; });
  }

  function feltro() {
    return `<div class="feltro-prev">${ED.pos.map((p, i) => `<div class="slot"><b>${i + 1}</b><span>${esc(p || '…')}</span></div>`).join('')}</div>`;
  }

  function desenhar() {
    const acervo = Object.entries(APP.ini.tiragens || {}).filter(([k, t]) => !k.startsWith('u_') && k !== 'do_dia');
    $('#sub-editor').innerHTML = `<div class="duas">
      <div class="vidro painel form"><h2>${ED.id ? 'Editar tiragem' : 'Nova tiragem'}</h2>
        <label>Nome da tiragem</label><input id="edNome" maxlength="${ED.limites.max_nome}" value="${esc(ED.nome)}" placeholder="Ex.: Meu caminho em 4 passos">
        <label>Posições (arraste para mudar a ordem)</label>
        <div id="edPos">${ED.pos.map((p, i) => `<div class="ed-linha" draggable="true" data-i="${i}"><span class="ed-num">${i + 1}</span>
          <input maxlength="${ED.limites.max_texto}" value="${esc(p)}" placeholder="O que esta posição quer dizer"><button class="btn s" data-ed="sobe" data-i="${i}" title="subir">↑</button><button class="btn s" data-ed="desce" data-i="${i}" title="descer">↓</button><button class="btn s" data-ed="tira" data-i="${i}" title="tirar">✕</button></div>`).join('')}</div>
        <div class="linha"><button class="btn s" data-ed="mais" ${ED.pos.length >= ED.limites.max_posicoes ? 'disabled' : ''}>+ posição</button>
          <select id="edAcervo"><option value="">Copiar posições de uma tiragem do acervo…</option>${acervo.map(([k, t]) => `<option value="${esc(k)}">${esc(t.nome)} (${t.posicoes.length})</option>`).join('')}</select></div>
        <div class="linha"><button class="btn" data-ed="salvar">${ED.id ? 'Salvar alterações' : 'Salvar tiragem'}</button><button class="btn s" data-ed="nova">Começar outra</button></div>
        <p class="sub">De 1 a ${ED.limites.max_posicoes} posições. A tiragem aparece em Tiragens → Tirar no programa, no grupo «Minhas tiragens».</p>
      </div>
      <div class="vidro painel"><h2>Como fica na mesa</h2>${feltro()}
        <h3>Minhas tiragens</h3>${ED.lista.length ? ED.lista.map(t => `<div class="lin-ret" data-id="${esc(t.id)}"><b>${esc(t.nome)}</b> <span class="sub">${t.posicoes.length} posição(ões)</span>
          <div class="linha"><button class="btn s" data-ed="editar" data-id="${esc(t.id)}">Editar</button><button class="btn s" data-ed="duplicar" data-id="${esc(t.id)}">Duplicar</button><button class="btn s" data-ed="apagar" data-id="${esc(t.id)}">Apagar</button></div></div>`).join('') : '<p class="vazio">Você ainda não criou nenhuma.</p>'}
      </div></div>`;
    const prev = () => { ler(); document.querySelector('#sub-editor .feltro-prev').outerHTML = feltro(); };
    document.querySelectorAll('#edPos input').forEach(el => el.addEventListener('input', prev));
    document.getElementById('edAcervo').onchange = ev => {
      const t = (APP.ini.tiragens || {})[ev.target.value]; if (!t) return;
      ler(); ED.pos = t.posicoes.slice(0, ED.limites.max_posicoes); if (!ED.nome) ED.nome = t.nome + ' (minha)'; desenhar();
    };
    let arrastando = null;
    document.querySelectorAll('#edPos .ed-linha').forEach(l => {
      l.addEventListener('dragstart', () => { arrastando = +l.dataset.i; });
      l.addEventListener('dragover', ev => ev.preventDefault());
      l.addEventListener('drop', ev => { ev.preventDefault(); const para = +l.dataset.i; if (arrastando === null || arrastando === para) return; ler(); const [x] = ED.pos.splice(arrastando, 1); ED.pos.splice(para, 0, x); arrastando = null; desenhar(); });
    });
  }

  async function abrir() {
    if (!APP.ini) await carregarInicio();
    const r = await api('tp_lista');
    ED.lista = r.tiragens; ED.limites = r.limites;
    desenhar();
  }

  document.addEventListener('click', ev => {
    const b = ev.target.closest('#sub-editor [data-ed]'); if (!b) return;
    const a = b.dataset.ed, i = +b.dataset.i;
    seguro(async () => {
      ler();
      if (a === 'mais') { ED.pos.push(''); return desenhar(); }
      if (a === 'tira') { if (ED.pos.length <= 1) { avisar('A tiragem precisa de pelo menos 1 posição.', true); return; } ED.pos.splice(i, 1); return desenhar(); }
      if (a === 'sobe' && i > 0) { [ED.pos[i - 1], ED.pos[i]] = [ED.pos[i], ED.pos[i - 1]]; return desenhar(); }
      if (a === 'desce' && i < ED.pos.length - 1) { [ED.pos[i + 1], ED.pos[i]] = [ED.pos[i], ED.pos[i + 1]]; return desenhar(); }
      if (a === 'nova') { ED.id = null; ED.nome = ''; ED.pos = ['', '']; return desenhar(); }
      if (a === 'salvar') {
        const r = await api('tp_salvar', { dados: { id: ED.id, nome: ED.nome, posicoes: ED.pos } });
        ED.id = r.id; avisar('Tiragem salva.'); await carregarInicio(); return abrir();
      }
      if (a === 'editar' || a === 'duplicar') {
        const t = ED.lista.find(x => x.id === b.dataset.id); if (!t) return;
        ED.id = a === 'editar' ? t.id : null; ED.nome = a === 'editar' ? t.nome : t.nome + ' (cópia)'; ED.pos = t.posicoes.slice(); return desenhar();
      }
      if (a === 'apagar') {
        if (!confirm('Apagar esta tiragem? Ela some da lista; as leituras que já usaram continuam abrindo.')) return;
        await api('tp_apagar', { id: b.dataset.id }); if (ED.id === b.dataset.id) { ED.id = null; ED.nome = ''; ED.pos = ['', '']; }
        avisar('Tiragem apagada.'); await carregarInicio(); return abrir();
      }
    });
  });
})();
