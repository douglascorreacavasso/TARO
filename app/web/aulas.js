// TARÔ · aulas (22/11/2026). Só liga os botões da aba Aulas; as contas, o teste e o registro vêm do programa (servidor local).
'use strict';
(() => {
  let timer = null;
  let licaoAtual = '';

  async function abrirAulas(lid) {
    licaoAtual = lid || '';
    const r = await api('aulas', {licao: licaoAtual || null});
    $('#aba-aulas').innerHTML = r.html + '<p><a class="btn s" href="manual.html#catalogo-tiragens" target="_blank" rel="noopener">Catálogo de tiragens: posições e instruções</a></p><details><summary>Prática do aprendiz — acervo e leitura</summary><ol><li>Abra a biblioteca e verifique se cartas e páginas do manual estão separadas.</li><li>Identifique uma carta pelo naipe e marque dois símbolos, indicando a fonte.</li><li>Escolha uma tiragem, confira a ordem das posições e processe uma leitura.</li><li>Registre uma anotação na agenda e compare o retorno sem alterar a leitura antiga.</li></ol><p>Atividade prática: não concede XP por si só.</p></details>'; 
    if(!window.TARO_WEB && !document.body.classList.contains("celular-vinculado") && !licaoAtual && APP.perfil!=="visitante") {
      const panel=document.createElement("section");panel.className="vidro painel";panel.id="cain-estudo";
      panel.innerHTML='<h2>CAIN R24 · Estudo de cartas</h2><p class="sub">Compare a classificação e crie uma narrativa fictícia com os nomes das cartas. Não é previsão, orientação clínica ou aposta.</p><select id="cain-tema"><option value="naipes">Naipes</option><option value="arcano">Arcanos e naipes</option><option value="contraste">Contraste entre naipes</option></select><button class="btn" id="cain-gerar">Criar exercícios variados</button><p role="status" id="cain-status"></p><div id="cain-result"></div>';
      $("#aba-aulas").prepend(panel);
      const status=$("#cain-status"),results=$("#cain-result"),button=$("#cain-gerar");
      function el(tag,text){const x=document.createElement(tag);x.textContent=text||"";return x;}
      button.onclick=async()=>{button.disabled=true;results.replaceChildren();status.textContent="Gerando...";
       try{const r=await api("cain_estudo",{theme:$("#cain-tema").value,n:3});status.textContent=r.variants.length+" exemplos de estudo";
       for(const v of r.variants){const card=el("div","");card.className="vidro painel";card.append(el("h3",v.source));
       const display=v.cards.slice().reverse();card.append(el("p",display.map(x=>x.nome).join(" · ")));
       if(v.id){const sels=[];for(const target of v.cards){card.append(el("label","Localize o grupo: "+target.naipe));const sel=el("select","");const empty=el("option","Escolha");empty.value="";sel.append(empty);for(const x of display){const o=el("option",x.nome);o.value=x.id;sel.append(o)}card.append(sel);sels.push(sel)}
       const check=el("button","Conferir classificação");check.className="btn";check.onclick=async()=>{try{const a=await api("cain_estudo_responder",{id:v.id,picks:sels.map(s=>s.value)});status.textContent="Classificação: "+a.score+"/3 (catálogo de cartas)."}catch(e){status.textContent=e.message}};
       const yes=el("button","Útil para estudo"),no=el("button","Não útil");yes.className=no.className="btn s";
       for(const [b,u] of [[yes,true],[no,false]])b.onclick=async()=>{yes.disabled=no.disabled=true;try{await api("cain_estudo_feedback",{id:v.id,useful:u});status.textContent="Preferência educativa salva na memória CAIN."}catch(e){status.textContent=e.message;yes.disabled=no.disabled=false}};
       card.append(check,yes,no)}else{card.append(el("p",v.cards.map(x=>x.nome+" = "+x.naipe).join(" · ")))}
       card.append(el("p","Exercício criativo: escreva uma cena fictícia contendo um objeto, uma escolha e uma mudança, inspirada apenas nos três nomes. Crie duas versões sem afirmar nada sobre o futuro de ninguém."));results.append(card)}
       }catch(e){status.textContent=e.message}finally{button.disabled=false}};
    }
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
