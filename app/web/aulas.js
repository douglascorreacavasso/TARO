// TARÔ · aulas (22/11/2026). Só liga os botões da aba Aulas; as contas, o teste e o registro vêm do programa (servidor local).
'use strict';
(() => {
  let timer = null;
  let licaoAtual = '';

  async function abrirAulas(lid) {
    licaoAtual = lid || '';
    const r = await api('aulas', {licao: licaoAtual || null});
    $('#aba-aulas').innerHTML = r.html + '<p><a class="btn s" href="manual.html#catalogo-tiragens" target="_blank" rel="noopener">Catálogo de tiragens: posições e instruções</a></p><details><summary>Prática do aprendiz — acervo e leitura</summary><ol><li>Abra a biblioteca e verifique se cartas e páginas do manual estão separadas.</li><li>Identifique uma carta pelo naipe e marque dois símbolos, indicando a fonte.</li><li>Escolha uma tiragem, confira a ordem das posições e processe uma leitura.</li><li>Registre uma anotação na agenda e compare o retorno sem alterar a leitura antiga.</li></ol><p>Atividade prática: não concede XP por si só.</p></details>'; 
    window.scrollTo(0, 0);
  }
  APP.abrir.aulas = () => abrirAulas(licaoAtual);

  document.addEventListener('click', ev => {
    const b = ev.target.closest('#aba-aulas button[data-aula]');
    if (!b) return;
    seguro(async () => {
      const a = b.dataset.aula;
      if (a === 'abrir') return abrirAulas(b.dataset.id);
      if (a === 'indice') return abrirAulas('');
      if (a === 'passo') { await api('aula_passo', {licao: b.dataset.id, passo: +b.dataset.passo}); b.textContent = '✓ entendi'; return; }
      if (a === 'treinar') { EXE.pedido = b.dataset.tipo || ''; abrirAba('exercicios'); return; }
      if (a === 'foco-ini') return iniciarFoco(b);
      if (a === 'foco-gravar') {
        await api('aula_foco', {dados: {tecnica: b.dataset.tec, antes: +b.dataset.antes, depois: +$('#foco-depois-' + b.dataset.tec).value}});
        avisar('Registro gravado.'); return abrirAulas('C1');
      }
    });
  });

  document.addEventListener('submit', ev => {
    const f = ev.target.closest('#aba-aulas form[data-aula=quiz]');
    if (!f) return;
    ev.preventDefault();
    seguro(async () => {
      const n = f.querySelectorAll('.opcoes').length, r = [];
      for (let i = 0; i < n; i++) {
        const x = f.querySelector(`input[name=q${i}]:checked`);
        if (!x) { avisar('Responda todas as perguntas.', true); return; }
        r.push(+x.value);
      }
      const j = await api('aula_quiz', {licao: f.dataset.id, respostas: r});
      f.parentElement.querySelector('.resultado-quiz').innerHTML = `<p><b>${j.acertos} de ${j.total}</b>${j.gravado ? ` (melhor: ${j.melhor}/${j.total})` : ' · Visitante: nada é gravado'}</p>` +
        j.detalhe.map((d, i) => `<p class="${d.ok ? 'ok-txt' : 'erro-txt'}">${i + 1}. ${d.ok ? 'certo' : 'errado'} · resposta: ${esc(d.certa)}<br><span class="sub">${esc(d.explicacao)}</span></p>`).join('');
    });
  });

  // Concentração: respiração 4-2-6 guiada (devagar, sem piscar) e contagem para as outras técnicas
  function iniciarFoco(b) {
    const tec = b.dataset.tec, min = +b.dataset.min, palco = $('#palco-' + tec);
    const antes = +$('#foco-antes-' + tec).value;
    clearInterval(timer);
    let resta = min * 60;
    palco.innerHTML = `<div id="ar-${tec}" style="width:90px;height:90px;border-radius:50%;margin:12px auto;background:rgba(202,138,4,.28);border:1px solid rgba(234,179,8,.5);transition:transform 4s ease-in-out"></div>
      <p class="sub" id="fase-${tec}" style="text-align:center"></p><p id="rel-${tec}" style="text-align:center;font-size:1.2em"></p><div class="linha"><button class="btn s" id="parar-${tec}">Parar</button></div>`;
    const ar = $('#ar-' + tec), fase = $('#fase-' + tec), rel = $('#rel-' + tec);
    const ciclo = [['Inspire', 4, 1.5], ['Segure', 2, 1.5], ['Solte devagar', 6, 1]];
    const textos = {
      carta: 'Olhe uma carta só. Cores, figuras, ação, o sentimento, um símbolo. Escreva uma frase para cada item. Só depois leia o sentido.',
      pergunta: 'Escreva a pergunta em uma frase. Diga se é sim/não ou aberta e o que vai valer como resposta, ANTES de tirar.',
      pomodoro: 'Uma aula só, sem trocar de aba. Depois, 5 minutos de pausa.'
    };
    let c = 0, t = 0;
    const passo = () => {
      resta--; rel.textContent = `${Math.floor(resta / 60)}:${String(resta % 60).padStart(2, '0')}`;
      if (tec === 'resp') {
        if (t === 0) { const [nome, dur, esc2] = ciclo[c]; fase.textContent = nome + '…'; ar.style.transitionDuration = dur + 's'; ar.style.transform = `scale(${esc2})`; }
        t++; if (t >= ciclo[c][1]) { t = 0; c = (c + 1) % 3; }
      } else if (resta === min * 60 - 1) { fase.textContent = textos[tec] || ''; ar.style.display = 'none'; }
      if (resta <= 0) fim();
    };
    const fim = () => {
      clearInterval(timer);
      palco.innerHTML = `<p>Terminou. Como está a concentração agora? (0 a 5)</p><div class="linha"><select id="foco-depois-${tec}">${[0, 1, 2, 3, 4, 5].map(i => `<option>${i}</option>`).join('')}</select>
        <button class="btn" data-aula="foco-gravar" data-tec="${tec}" data-antes="${antes}">Gravar o registro</button></div>`;
    };
    $('#parar-' + tec).onclick = () => { clearInterval(timer); palco.innerHTML = '<p class="sub">Parado. Nada foi gravado.</p>'; };
    rel.textContent = `${min}:00`; timer = setInterval(passo, 1000);
  }
})();
