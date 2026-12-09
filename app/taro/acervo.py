# -*- coding: utf-8 -*-
"""TARÔ · acervo (desenho V2, telas 09 e 14): 31 tiragens, sentidos por área e perguntas de treino.
Claude, 21/11/2026. Os números das telas do desenho (31 tiragens, 1.264 perguntas) eram de exemplo; aqui estão
as 31 tiragens de verdade e um acervo inicial de perguntas escritas à mão, que o doug pode aumentar.

Sentidos por área: os 22 arcanos maiores foram escritos um a um (a partir das palavras-chave de Waite, 1911, domínio público);
os 56 menores usam a regra naipe × área junto das palavras-chave da carta (marcado como 'regra', para o doug revisar)."""
from . import cartas as C

# ---------------------------------------------------------------- 31 tiragens (grupo, nome, posições)
TIRAGENS = {
    # o jeito do doug
    "uma": ("jeito do doug", "1 carta", ["A mensagem"]),
    "pulso_unico": ("jeito do doug", "Pulso único (a carta que pulsou)", ["A carta que pulsou"]),
    "par_claro_escuro": ("jeito do doug", "Par claro / escuro (qualquer ordem)", ["Pulso claro: a favor", "Pulso escuro: contra"]),
    "tres_pares": ("jeito do doug", "Três pares claro / escuro", ["1º par · claro", "1º par · escuro", "2º par · claro", "2º par · escuro", "3º par · claro", "3º par · escuro"]),
    "sim_nao": ("jeito do doug", "Sim ou não (3 cartas)", ["Primeira carta", "Segunda carta", "Terceira carta"]),
    # clássicas
    "tres": ("clássicas", "3 cartas: passado, presente, futuro", ["Passado", "Presente", "Futuro"]),
    "situacao_acao": ("clássicas", "3 cartas: situação, ação, resultado", ["A situação", "O que fazer", "O resultado provável"]),
    "mente_corpo": ("clássicas", "3 cartas: mente, corpo, espírito", ["Mente", "Corpo", "Espírito"]),
    "cruz_simples": ("clássicas", "Cruz simples (5)", ["O centro (agora)", "O passado", "O futuro", "O que está consciente", "O que está escondido"]),
    "cruz_celta": ("clássicas", "Cruz Celta (Waite, 1911)", ["A situação", "O que cruza (desafio)", "A base (raiz)", "O passado recente",
                                                           "O que pode vir (coroa)", "O futuro próximo", "Você", "O ambiente e os outros",
                                                           "Esperanças e medos", "O resultado"]),
    "ferradura": ("clássicas", "Ferradura (7)", ["Passado", "Presente", "Futuro próximo", "Conselho", "Os outros", "Obstáculos", "Resultado"]),
    "estrela": ("clássicas", "Estrela (7)", ["Você agora", "O que dá força", "O que tira força", "O que aprender", "O que soltar", "O que buscar", "Síntese"]),
    "piramide": ("clássicas", "Pirâmide (6)", ["Base 1", "Base 2", "Base 3", "Meio 1", "Meio 2", "Topo: a resposta"]),
    "decisao": ("clássicas", "Dois caminhos (5)", ["A situação", "Caminho A", "Para onde leva A", "Caminho B", "Para onde leva B"]),
    "obstaculo": ("clássicas", "Obstáculo (3)", ["O problema", "A causa", "A saída"]),
    "conselho": ("clássicas", "Conselho do dia (1)", ["O conselho"]),
    "sombra_luz": ("clássicas", "Sombra e luz (2)", ["A sombra", "A luz"]),
    "desejo": ("clássicas", "Desejo (3)", ["O desejo", "O que ajuda", "O que falta"]),
    # por assunto
    "relacionamento": ("por assunto", "Relacionamento (6)", ["Você", "A outra pessoa", "O que une", "O que separa", "Como está", "Para onde vai"]),
    "trabalho": ("por assunto", "Trabalho (5)", ["Situação atual", "Desafio", "Recursos que você tem", "Conselho", "Resultado"]),
    "dinheiro": ("por assunto", "Dinheiro (4)", ["O que entra", "O que sai", "O bloqueio", "O conselho"]),
    "bem_estar": ("por assunto", "Bem-estar (4)", ["Corpo", "Mente", "Energia", "Cuidado que pede"]),
    "espiritual": ("por assunto", "Caminho espiritual (3)", ["A lição", "O guia", "O próximo passo"]),
    "outra_pessoa": ("por assunto", "Sobre outra pessoa (3)", ["Como ela está", "O que ela sente", "O que vem dela"]),
    # tempo
    "semana": ("tempo", "Semana (7)", ["Domingo", "Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado"]),
    "mes": ("tempo", "Mês por semanas (4)", ["1ª semana", "2ª semana", "3ª semana", "4ª semana"]),
    "lua": ("tempo", "Ciclo da Lua (4)", ["Lua nova: a intenção", "Crescente: o que semear", "Cheia: o que colher", "Minguante: o que soltar"]),
    "mandala_ano": ("tempo", "Mandala do ano (13)", ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto",
                                                     "Setembro", "Outubro", "Novembro", "Dezembro", "Síntese do ano"]),
    "zodiaco": ("tempo", "Zodíaco: as 12 casas", ["Casa 1: você", "Casa 2: dinheiro", "Casa 3: comunicação", "Casa 4: lar", "Casa 5: prazer",
                                                  "Casa 6: rotina e saúde", "Casa 7: parcerias", "Casa 8: crises e heranças", "Casa 9: estudos e viagens",
                                                  "Casa 10: carreira", "Casa 11: amigos", "Casa 12: o oculto"]),
    # esotéricas
    "chakras": ("esotéricas", "Chakras (7)", ["Raiz", "Sacro", "Plexo solar", "Coração", "Garganta", "Terceiro olho", "Coroa"]),
    "arvore_vida": ("esotéricas", "Árvore da Vida (10 sefirot)", ["Kether", "Chokmah", "Binah", "Chesed", "Geburah", "Tiphareth",
                                                                   "Netzach", "Hod", "Yesod", "Malkuth"]),
}
assert len(TIRAGENS) == 31

AREAS = {"geral": "Geral", "amor": "Amor", "trabalho": "Trabalho", "dinheiro": "Dinheiro", "bem_estar": "Bem-estar", "espiritual": "Espiritual"}

# ---------------------------------------------------------------- 22 maiores × 5 áreas (escritos à mão)
_MAIORES_AREA = {
    "m00": ("abrir-se a algo novo sem garantias", "começar um projeto ou mudar de rumo", "gasto por impulso ou aposta arriscada", "leveza; cuidado com descuidos", "confiar no caminho"),
    "m01": ("iniciativa e charme; dizer o que quer", "habilidade para resolver e vender a ideia", "criar renda com o que já sabe", "energia boa para agir", "a vontade que dá forma às coisas"),
    "m02": ("sentimento guardado; esperar", "saber mais do que mostra; observar", "não decidir agora; buscar informação", "ouvir o corpo e o sono", "intuição e silêncio"),
    "m03": ("carinho, cuidado, fertilidade", "projeto que cresce", "abundância e conforto", "cuidar do corpo com prazer", "a natureza como mestra"),
    "m04": ("relação estável, às vezes rígida", "chefia, regras, organização", "planejamento e controle", "disciplina e rotina", "ordem interior"),
    "m05": ("compromisso, tradição, casamento", "instituição, mentor, curso", "conselho de quem entende", "seguir orientação", "fé, rito e ensinamento"),
    "m06": ("escolha do coração, união", "parceria certa; decidir entre duas opções", "escolher com valores", "harmonia entre desejo e razão", "alinhamento com o que se ama"),
    "m07": ("tomar a dianteira na relação", "avanço, promoção, viagem a trabalho", "conquista pelo esforço", "força para seguir", "domínio de si"),
    "m08": ("paciência e doçura vencem", "coragem calma diante de pressão", "persistência sem forçar", "vitalidade; acalmar a raiva", "domar o instinto com amor"),
    "m09": ("tempo sozinho; amor maduro", "estudo, especialização, trabalho solitário", "prudência, guardar", "descanso e recolhimento", "busca interior, mestre"),
    "m10": ("virada; encontro do destino", "mudança de fase, oportunidade", "sorte que vai e vem", "ciclos do corpo", "o ritmo da vida"),
    "m11": ("relação justa, acordo", "contrato, decisão, processo", "contas certas", "equilíbrio", "causa e efeito"),
    "m12": ("esperar o outro; ver de outro jeito", "pausa, projeto parado", "dinheiro preso", "parar e repousar", "entrega e sacrifício"),
    "m13": ("fim de uma fase da relação", "encerrar um ciclo de trabalho", "cortar gastos e o que não serve", "renovação; largar hábitos", "morte e renascimento simbólicos"),
    "m14": ("acordo e reconciliação", "trabalho em equipe e ajuste fino", "gastar na medida", "moderação e cura", "alquimia interior"),
    "m15": ("paixão, apego, ciúme", "vínculo que prende; ganância", "dívida, consumo, vício", "excesso; dependências", "a sombra a encarar"),
    "m16": ("ruptura ou verdade que aparece", "mudança brusca, demissão, crise", "perda inesperada", "susto; cuidar do estresse", "queda do que é falso"),
    "m17": ("esperança, amor que cura", "projeto inspirado, reconhecimento", "melhora aos poucos", "cura e descanso", "fé e guia"),
    "m18": ("dúvida, ciúme, ilusão", "informação confusa; cuidado com enganos", "não assinar no escuro", "ansiedade e sono agitado", "sonhos e intuição profunda"),
    "m19": ("alegria e clareza a dois", "sucesso e reconhecimento", "boa fase", "vitalidade", "consciência clara"),
    "m20": ("reencontro, segunda chance", "chamado, nova função", "balanço e cobrança", "recuperação", "despertar"),
    "m21": ("relação completa", "conclusão, viagem, expansão", "objetivo atingido", "integração", "realização"),
}
# ---------------------------------------------------------------- menores: o que o naipe fala em cada área (regra)
_NAIPE_AREA = {
    "paus": {"amor": "desejo, iniciativa e entusiasmo na relação", "trabalho": "projetos, ação e ambição", "dinheiro": "investir energia para ganhar",
             "bem_estar": "energia física e disposição", "espiritual": "a vontade e o fogo interior"},
    "copas": {"amor": "sentimentos, afeto e entrega", "trabalho": "satisfação e clima entre as pessoas", "dinheiro": "o que o dinheiro faz sentir",
              "bem_estar": "emoções e sono", "espiritual": "intuição e sentir"},
    "espadas": {"amor": "conversas, conflitos e decisões a dois", "trabalho": "planos, decisões e disputas", "dinheiro": "contratos, contas e cortes",
                "bem_estar": "pensamentos, tensão e ansiedade", "espiritual": "clareza e verdade"},
    "ouros": {"amor": "segurança, presença e compromisso prático", "trabalho": "emprego, salário e resultado concreto", "dinheiro": "renda, bens e poupança",
              "bem_estar": "corpo, alimentação e rotina", "espiritual": "estar presente no corpo e no mundo"},
}


def sentidos_area(cid, invertida=False):
    c = C.POR_ID[cid]
    base = C.sentido(c, invertida)
    out = {"geral": base}
    if c["naipe"] == "maiores":
        for area, txt in zip(("amor", "trabalho", "dinheiro", "bem_estar", "espiritual"), _MAIORES_AREA[cid]):
            out[area] = (txt + (" (invertida: travado, em excesso ou atrasado)" if invertida else ""))
        out["fonte"] = "escrito à mão a partir de Waite (1911) · banco v1.1"
    else:
        for area, foco in _NAIPE_AREA[c["naipe"]].items():
            out[area] = f"{foco}: {base}"
        out["fonte"] = "regra naipe × área + palavras-chave (revisar) · banco v1.1"
    out["sim_nao"] = C.resposta_sim_nao(c, invertida)
    return out


# ---------------------------------------------------------------- perguntas de treino (escritas à mão; o doug pode somar mais)
_PERG = {
    "amor": ["Esta pessoa vai me procurar nesta semana?", "A conversa de hoje vai terminar bem?", "Ele(a) está pensando em mim agora?",
             "Vou receber uma mensagem carinhosa até sexta?", "O encontro marcado vai acontecer?", "Esta relação vai ficar mais leve neste mês?",
             "Vamos fazer as pazes até o fim de semana?", "Vou conhecer alguém novo neste mês?"],
    "trabalho": ["A reunião de amanhã vai ser boa para mim?", "Vou receber resposta do e-mail até amanhã?", "O projeto vai ser aprovado nesta semana?",
                 "O cliente vai fechar?", "Vou terminar a tarefa no prazo?", "Vai surgir uma oportunidade nova neste mês?",
                 "O chefe vai elogiar o trabalho desta semana?", "A entrega de hoje vai sair sem problema?"],
    "dinheiro": ["Vai entrar um dinheiro extra nesta semana?", "O pagamento vai cair no dia certo?", "Vou conseguir economizar neste mês?",
                 "Esta compra vai valer a pena?", "O valor que me devem vai voltar até o fim do mês?", "A conta de luz vai vir mais baixa?",
                 "Vou vender o item anunciado nesta semana?"],
    "bem_estar": ["Vou dormir bem esta noite?", "Amanhã vou acordar com disposição?", "A dor de cabeça vai passar hoje?",
                  "Vou conseguir fazer exercício três vezes nesta semana?", "Vou me sentir mais calmo depois da meditação?"],
    "cotidiano": ["Vai chover amanhã aqui?", "O ônibus vai chegar no horário?", "A encomenda chega até sexta?", "Vai ter fila no mercado hoje?",
                  "O telefone vai tocar na próxima hora?", "Alguém vai bater na porta hoje?", "O time vai ganhar o próximo jogo?",
                  "A primeira notícia que eu ler amanhã vai ser boa?"],
    "espiritual": ["Vou ter um sonho marcante esta noite?", "Vou sentir um sinal claro nesta semana?", "A meditação de hoje vai ser profunda?"],
}
FORMATOS = {"sim_nao": "Sim ou não (acaso 50%)", "aberta": "Aberta (sem conta de acerto)"}


def perguntas():
    lista = []
    for tema, ps in _PERG.items():
        for i, p in enumerate(ps):
            lista.append({"id": f"{tema}_{i + 1:02d}", "tema": tema, "pergunta": p, "formato": "sim_nao", "acaso": 0.5,
                          "conferivel": True, "dica": "Sele na Mesa livre com a data em que dá para saber a resposta."})
    abertas = ["O que preciso olhar hoje?", "O que esta situação quer me ensinar?", "Qual o melhor passo agora?", "O que está escondido nisto?",
               "Como posso ajudar esta pessoa?", "O que soltar nesta semana?"]
    for i, p in enumerate(abertas):
        lista.append({"id": f"aberta_{i + 1:02d}", "tema": "aberta", "pergunta": p, "formato": "aberta", "acaso": None, "conferivel": False,
                      "dica": "Sem conta de acerto: use o retorno 'fez sentido'."})
    from . import perguntas_grandes as PG      # 01/12: acervo grande (mais de mil perguntas conferíveis), ids fixos tema_gNNN
    lista.extend(PG.gerar())
    vistos = set()                                  # nenhuma pergunta repetida (as de antes ficam com os ids antigos)
    return [x for x in lista if not (x["pergunta"] in vistos or vistos.add(x["pergunta"]))]
