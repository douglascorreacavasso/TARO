// TARÔ · Pontuação estilo jogo na tela (feedback do doug, 02/12/2026). Claude.
// Mostrador no topo (nível, XP e sequência), "+pontos" voando a cada acerto, festa dourada ao subir de nível e ao ganhar medalha,
// e a aba Pontos com o caminho até o próximo nível, as medalhas e o histórico. O placar contra o acaso não muda.
'use strict';
APP.pontos = null;
(() => {
  const hud = document.createElement('button');
  hud.id = 'hudPontos'; hud.className = 'hud-pontos'; hud.title = 'Pontos e nível (abre a aba Pontos)';
  hud.onclick = () => abrirAba('pontos');
  const fita = document.querySelector('.fita');
  fita.insertBefore(hud, document.getElementById('selo'));
})();
function desenharHud(p) {
  if (!p) return;
  APP.pontos = p;
  const h = $('#hudPontos');
  if (!h) return;
  h.innerHTML = `<span class="anel" style="--p:${Math.round(p.progresso * 100)}"><b>${p.nivel}</b></span><span class="hud-txt"><b>${esc(p.titulo)}</b><small>${p.xp} XP${p.combo > 1 ? ` · 🔥 ${p.combo}` : ''}</small></span>`;
}
async function carregarPontos() {
  if (APP.perfil === 'visitante') { $('#hudPontos').innerHTML = '<span class="hud-txt"><small>visitante não pontua</small></span>'; return; }
  try { desenharHud(await api('pontos')); } catch (e) { /* sem pontos ainda */ }
}
function mostrarPontos(ev) {
  if (!ev) return;
  desenharHud(ev);
  if (ev.ganho) {
    const f = document.createElement('div');
    f.className = 'pontos-voando'; f.textContent = '+' + ev.ganho;
    document.body.appendChild(f); setTimeout(() => f.remove(), 1600);
  }
  if (ev.texto) avisar(ev.texto);
  if (ev.subiu || (ev.medalhas_novas || []).length) {
    const fe = document.createElement('div');
    fe.className = 'festa';
    fe.innerHTML = `<div class="festa-caixa">${ev.subiu ? `<div class="festa-n">${ev.nivel}</div><h2>Subiu de nível!</h2><p>Agora você é <b>${esc(ev.titulo)}</b>.</p>` : ''}
      ${(ev.medalhas_novas || []).map(m => `<p class="medalha-nova">🏅 ${esc(m)}</p>`).join('')}<p class="sub">clique para continuar</p></div>
      ${Array.from({length: 26}, (_, i) => `<i style="--a:${(i / 26) * 360}deg;--d:${(Math.random() * .3).toFixed(2)}s"></i>`).join('')}`;
    fe.onclick = () => fe.remove();
    document.body.appendChild(fe); setTimeout(() => fe.remove(), 5000);
  }
}
APP.abrir.pontos = async () => {
  const caixa = $('#aba-pontos');
  if (APP.perfil === 'visitante') { caixa.innerHTML = '<div class="vidro painel"><p class="vazio">Visitante não pontua (nada é gravado).</p></div>'; return; }
  const p = await api('pontos');
  desenharHud(p);
  caixa.innerHTML = `<div class="duas">
    <div class="vidro painel centro pontos-cartao"><div class="nivel-grande"><span class="anel g" style="--p:${Math.round(p.progresso * 100)}"><b>${p.nivel}</b></span></div>
      <h2>${esc(p.titulo)}</h2><p><b>${p.xp}</b> XP · faltam <b>${p.falta}</b> para o nível ${p.nivel + 1}</p>
      <div class="barra-xp"><i style="width:${Math.round(p.progresso * 100)}%"></i></div>
      <div class="numeros-jogo"><div><b>${p.acertos}</b><small>acertos</small></div><div><b>${p.tentativas}</b><small>tentativas</small></div>
        <div><b>🔥 ${p.combo}</b><small>sequência agora</small></div><div><b>${p.melhor_combo}</b><small>melhor sequência</small></div>
        <div><b>${p.blocos}</b><small>blocos completos</small></div><div><b>${p.leituras}</b><small>leituras guardadas</small></div></div>
      <div class="linha" style="justify-content:center"><button class="btn" onclick="abrirAba('treino')">Treinar agora</button><button class="btn s" onclick="abrirAba('dado')">Dado</button></div></div>
    <div><div class="vidro painel"><h3>Medalhas</h3>${p.medalhas.length ? `<div class="medalhas">${p.medalhas.map(m => `<div class="medalha"><span>🏅</span><b>${esc(m.nome)}</b><small>${esc(m.quando)}</small></div>`).join('')}</div>` : '<p class="sub">Nenhuma ainda: o primeiro acerto já dá uma.</p>'}</div>
      <div class="vidro painel"><h3>Como se ganha</h3><ul class="texto">
        <li>Acerto no treino: vale mais quando o acaso é menor (sim/não 14, naipe 20, Zener 22, dado e Zener 2.0 24, arcano 47, carta exata 88).</li>
        <li>Sequência de acertos multiplica: ×1,25 na 2ª, ×1,5 na 3ª… até ×3. Errar recomeça a sequência, mas nunca tira pontos (e dá +1 por treinar).</li>
        <li>Bloco completo +20; bloco acima da faixa do acaso +100. Exercício certo +3, leitura guardada +5, selada +8.</li>
        <li>Os pontos são só o jogo: o placar contra o acaso, na Precisão, continua sendo a medida de verdade.</li></ul></div>
      <div class="vidro painel"><h3>Últimos pontos</h3>${p.historico.length ? p.historico.map(h => `<div class="linha entre"><span>${esc(h.texto)}</span><span class="sub">${esc(h.quando)}</span></div>`).join('') : '<p class="sub">Nada ainda.</p>'}</div></div></div>`;
};
