// TARÔ · modo instrução com balões numerados (01/12/2026; item "13 Instrução F1 com 9 balões numerados" da lista de domingo).
// Liga e desliga na tela Instrução (F1); fica ligado entre as telas. Balão cujo alvo não está na tela vai para o canto, para nenhum sumir.
'use strict';
(() => {
  const BALOES = [
    ['#bPerfil', 'Quem vai à mesa: troque o perfil aqui. Visitante vê tudo e não grava nada.'],
    ['#abas', 'Abas: cada tela do programa. A ordem segue o caminho de uso: Início, Mesa livre, Treino, Agenda, Precisão, Cartas, Tiragens, Baralhos, Conversões, Aulas, Exercícios.'],
    ['#abas [data-aba=mesa]', 'Mesa livre: o seu baralho físico. Digite a carta que saiu, arraste, gire, marque pulsos e anote.'],
    ['#abas [data-aba=treino]', 'Treino: o programa tranca o alvo antes, você sela o palpite com a confiança e só depois vê o alvo. O acaso é sempre mostrado.'],
    ['#abas [data-aba=precisao]', 'Precisão: cada série tem o seu acaso. Ficar dentro da faixa clara é igual a chutar; menos de 30 tentativas ainda é cedo.'],
    ['#abas [data-aba=aulas]', 'Aulas: contas passo a passo (baralho, numerologia, decanato, tiragens, acaso) e técnicas de concentração, cada uma com um botão para treinar.'],
    ['#selo', 'Aprendizado em grafo: mostra se o programa está guardando o que aprende (formato do cérebro do Nerael, sem modelo de IA).'],
    ['#bLetra', 'A+ aumenta a letra. Ajuda a leitura em qualquer tela.'],
    ['#rodape', 'Faixa de situação: perfil ativo, estado dos grafos e lembrete de que tudo roda sem internet.'],
  ];
  const chave = 'taro_baloes';
  function ligado() { try { return localStorage.getItem(chave) === '1'; } catch (e) { return false; } }
  function mostrar(liga) {
    if (liga !== undefined) { try { localStorage.setItem(chave, liga ? '1' : '0'); } catch (e) { /* sem armazenamento */ } }
    document.querySelectorAll('.balao').forEach(x => x.remove());
    if (!ligado()) return;
    const sobra = [], colocados = [];
    BALOES.forEach(([sel, txt], i) => {
      const alvo = document.querySelector(sel), b = document.createElement('div');
      b.className = 'balao'; b.innerHTML = `<b>${i + 1}</b><span>${esc(txt)}</span>`;
      if (alvo && alvo.getBoundingClientRect().width) {
        const r = alvo.getBoundingClientRect();
        b.style.left = Math.max(4, Math.min(window.innerWidth - 300, r.left + window.scrollX)) + 'px'; b.style.top = (r.bottom + window.scrollY + 6) + 'px';
        document.body.appendChild(b);
        // sem um balão por cima do outro: desce até achar lugar livre
        const livre = () => { const a = b.getBoundingClientRect(); return !colocados.some(o => !(a.right < o.left || a.left > o.right || a.bottom < o.top || a.top > o.bottom)); };
        let t = 0; while (!livre() && t++ < 60) b.style.top = (parseFloat(b.style.top) + 8) + 'px';
        colocados.push(b.getBoundingClientRect());
      } else sobra.push(b);
    });
    if (sobra.length) {
      const c = document.createElement('div'); c.className = 'balao canto'; c.innerHTML = '<small>Nesta tela não aparecem:</small>';
      sobra.forEach(b => { b.className = 'balao solto'; c.appendChild(b); }); document.body.appendChild(c);
    }
  }
  window.taroBaloes = mostrar;
  window.taroBaloesLigado = ligado;
  window.addEventListener('resize', () => mostrar());
  const abrirOriginal = window.abrirAba;
  window.abrirAba = function (nome) { const r = abrirOriginal.apply(this, arguments); setTimeout(() => mostrar(), 250); return r; };
  document.addEventListener('click', ev => {
    const b = ev.target.closest('button[data-baloes]'); if (!b) return;
    mostrar(b.dataset.baloes === '1');
  });
  setTimeout(() => mostrar(), 600);
})();
