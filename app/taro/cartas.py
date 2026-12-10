# -*- coding: utf-8 -*-
"""TARÔ (projeto 11) · banco das 78 cartas em português.

Escrito por Claude em 20/11/2026 (infraestrutura). Os sentidos são palavras-chave próprias, em português, na linha
do livro de A. E. Waite "The Pictorial Key to the Tarot" (1911, domínio público). Nada copiado de baralho com direitos.
Correspondências astrológicas: tradição Golden Dawn (a mesma que o ASTRAL usa na aba Tarô): arcano maior por signo,
planeta ou elemento; menores de 2 a 10 pelos 36 decanatos. As fontes discordam em detalhes (ver TELAS_V2/PESQUISA.md).

Cada carta: id, nome, numero (texto), naipe ('maiores', 'paus', 'copas', 'espadas', 'ouros'), normal, invertido,
sim_nao ('sim', 'nao', 'talvez'), astro (texto curto ou '').
"""

SIGNOS = ["Áries", "Touro", "Gêmeos", "Câncer", "Leão", "Virgem", "Libra", "Escorpião", "Sagitário", "Capricórnio", "Aquário", "Peixes"]

# (numero romano, nome, astro Golden Dawn, normal, invertido, sim_nao)
_MAIORES = [
    ("0", "O Louco", "Ar (elemento)", "começo, espontaneidade, salto de fé, liberdade", "imprudência, hesitação, risco mal pensado", "sim"),
    ("I", "O Mago", "Mercúrio", "habilidade, iniciativa, vontade, recursos à mão", "manipulação, talento desperdiçado, insegurança", "sim"),
    ("II", "A Sacerdotisa", "Lua", "intuição, silêncio, segredo, saber interior", "segredo guardado demais, longe da própria intuição", "talvez"),
    ("III", "A Imperatriz", "Vênus", "fertilidade, cuidado, abundância, criação", "bloqueio criativo, dependência, descuido consigo", "sim"),
    ("IV", "O Imperador", "Áries", "estrutura, autoridade, ordem, proteção", "rigidez, controle demais, falta de disciplina", "sim"),
    ("V", "O Hierofante", "Touro", "tradição, ensino, instituições, conselho", "rebeldia, regra vazia, caminho próprio", "talvez"),
    ("VI", "Os Enamorados", "Gêmeos", "união, escolha do coração, valores alinhados", "desarmonia, escolha adiada, desequilíbrio", "sim"),
    ("VII", "O Carro", "Câncer", "vitória, direção, força de vontade", "falta de rumo, agressividade, obstáculo", "sim"),
    ("VIII", "A Força", "Leão", "coragem, paciência, domínio gentil", "insegurança, descontrole, energia baixa", "sim"),
    ("IX", "O Eremita", "Virgem", "introspecção, busca, recolhimento, conselho sábio", "isolamento, solidão demais, fuga", "talvez"),
    ("X", "A Roda da Fortuna", "Júpiter", "ciclo, virada, sorte, destino", "azar passageiro, resistência à mudança", "sim"),
    ("XI", "A Justiça", "Libra", "equilíbrio, verdade, causa e efeito, decisão justa", "injustiça, desonestidade, fugir da responsabilidade", "talvez"),
    ("XII", "O Enforcado", "Água (elemento)", "pausa, entrega, outro ponto de vista", "atraso, estagnação, sacrifício inútil", "nao"),
    ("XIII", "A Morte", "Escorpião", "fim de ciclo, transformação, passagem", "apego, resistência ao fim, mudança travada", "nao"),
    ("XIV", "A Temperança", "Sagitário", "equilíbrio, moderação, paciência, mistura certa", "excesso, impaciência, desarmonia", "sim"),
    ("XV", "O Diabo", "Capricórnio", "apego, tentação, vício, materialismo", "libertação, romper correntes, retomar o controle", "nao"),
    ("XVI", "A Torre", "Marte", "ruptura súbita, revelação, queda do que é falso", "crise adiada, medo da mudança, evitar o desastre", "nao"),
    ("XVII", "A Estrela", "Aquário", "esperança, inspiração, cura, fé", "desânimo, falta de fé, desconexão", "sim"),
    ("XVIII", "A Lua", "Peixes", "ilusão, medo, ansiedade, intuição confusa", "confusão se desfazendo, verdade aparecendo", "nao"),
    ("XIX", "O Sol", "Sol", "alegria, sucesso, clareza, vitalidade", "alegria adiada, otimismo exagerado", "sim"),
    ("XX", "O Julgamento", "Fogo (elemento)", "despertar, chamado, renovação, balanço", "autocrítica dura, ignorar o chamado", "sim"),
    ("XXI", "O Mundo", "Saturno", "conclusão, realização, integração, viagem", "algo inacabado, atalho, falta de fechamento", "sim"),
]

NAIPES = {"paus": ("Paus", "Fogo"), "copas": ("Copas", "Água"), "espadas": ("Espadas", "Ar"), "ouros": ("Ouros", "Terra")}
POSTOS = ["Ás", "2", "3", "4", "5", "6", "7", "8", "9", "10", "Valete", "Cavaleiro", "Rainha", "Rei"]

# por naipe, 14 entradas: (normal, invertido, sim_nao)
_MENORES = {
    "paus": [
        ("inspiração, projeto novo, energia criativa", "atraso, falta de motivação, começo travado", "sim"),
        ("planejamento, decisão, olhar para o futuro", "medo do desconhecido, falta de plano", "talvez"),
        ("expansão, visão de longo prazo, esperar o retorno", "atraso, frustração, visão curta", "sim"),
        ("celebração, lar, harmonia, conquista", "falta de apoio, mudança em casa", "sim"),
        ("disputa, competição, choque de ideias", "evitar conflito, tensão por dentro", "nao"),
        ("vitória, reconhecimento, sucesso à vista", "orgulho ferido, fama passageira", "sim"),
        ("defender a posição, perseverança, desafio", "sentir-se acuado, desistir", "talvez"),
        ("rapidez, notícia, movimento", "atraso, pressa, frustração", "sim"),
        ("resistência, último esforço, cautela", "cansaço, defensiva, desconfiança", "talvez"),
        ("sobrecarga, responsabilidade, peso", "soltar o fardo, dividir a carga", "nao"),
        ("entusiasmo, curiosidade, boa notícia", "ideia sem direção, notícia atrasada", "sim"),
        ("ação, aventura, impulso", "impaciência, precipitação", "sim"),
        ("confiança, calor, determinação", "ciúme, insegurança, exigência", "sim"),
        ("liderança, visão, espírito empreendedor", "autoritarismo, expectativa alta demais", "sim"),
    ],
    "copas": [
        ("amor novo, emoção, compaixão", "sentimento bloqueado, vazio por dentro", "sim"),
        ("parceria, atração, união", "desencontro, separação, desequilíbrio", "sim"),
        ("amizade, festa, comunidade", "excesso, fofoca, isolamento", "sim"),
        ("apatia, contemplação, oferta ignorada", "despertar, aceitar uma nova chance", "nao"),
        ("perda, tristeza, arrependimento", "aceitação, seguir em frente, perdão", "nao"),
        ("lembrança, infância, reencontro", "preso ao passado, ingenuidade", "sim"),
        ("muitas opções, fantasia, ilusão", "clareza, escolha feita", "talvez"),
        ("partir, deixar o que não satisfaz, busca", "medo de mudar, ficar por hábito", "nao"),
        ("desejo realizado, satisfação, contentamento", "insatisfação, prazer vazio", "sim"),
        ("harmonia em família, felicidade, lar", "desarmonia em casa, valores desalinhados", "sim"),
        ("mensagem afetiva, intuição, criatividade", "imaturidade emocional, bloqueio criativo", "sim"),
        ("romance, convite, encanto", "humor instável, promessa vazia", "sim"),
        ("compaixão, acolhimento, intuição", "dependência emocional, anular-se", "sim"),
        ("equilíbrio emocional, diplomacia, generosidade", "frieza, manipulação, humor instável", "sim"),
    ],
    "espadas": [
        ("clareza, verdade, ideia nova", "confusão, ideia mal usada", "sim"),
        ("impasse, indecisão, trégua", "excesso de informação, decisão forçada", "talvez"),
        ("mágoa, tristeza, separação", "recuperação, perdão, a dor aliviando", "nao"),
        ("descanso, recuperação, pausa", "esgotamento, inquietação", "talvez"),
        ("conflito, vitória vazia, desonra", "reconciliação, arrependimento", "nao"),
        ("transição, deixar a dificuldade, viagem", "bagagem emocional, mudança adiada", "sim"),
        ("estratégia, segredo, esperteza", "consciência pesada, ser descoberto", "nao"),
        ("restrição, sentir-se preso, autolimitação", "libertação, novo ponto de vista", "nao"),
        ("ansiedade, preocupação, insônia", "esperança, o medo passando", "nao"),
        ("fim doloroso, fundo do poço, traição", "recuperação, o pior já passou", "nao"),
        ("curiosidade, vigilância, ideias novas", "fofoca, falar demais, defensiva", "talvez"),
        ("ação rápida, ambição, franqueza", "impulsividade, agressividade", "talvez"),
        ("clareza, independência, sinceridade", "frieza, amargura, crítica dura", "talvez"),
        ("lógica, autoridade, justiça", "tirania, manipulação pela palavra", "talvez"),
    ],
    "ouros": [
        ("oportunidade material, prosperidade, trabalho novo", "chance perdida, má gestão", "sim"),
        ("equilíbrio, prioridades, adaptação", "desorganização, sobrecarga", "talvez"),
        ("trabalho em equipe, aprendizado, competência", "falta de cooperação, desleixo", "sim"),
        ("segurança, poupar, controle", "avareza, apego, insegurança com dinheiro", "talvez"),
        ("dificuldade, falta, exclusão", "recuperação, ajuda chegando", "nao"),
        ("generosidade, dar e receber, partilha", "dívida, ajuda com condições", "sim"),
        ("paciência, investimento de longo prazo, avaliação", "impaciência, retorno baixo", "talvez"),
        ("dedicação, prática, aperfeiçoamento", "perfeccionismo, falta de foco", "sim"),
        ("independência, conforto, fruto do trabalho", "dependência, gastos demais", "sim"),
        ("patrimônio, família, estabilidade duradoura", "perda financeira, briga por herança", "sim"),
        ("estudo, meta nova, oportunidade prática", "falta de progresso, preguiça", "sim"),
        ("rotina, eficiência, responsabilidade", "tédio, estagnação, teimosia", "sim"),
        ("cuidado prático, prosperidade, segurança", "descuido consigo, trabalho demais", "sim"),
        ("abundância, segurança, liderança prática", "ganância, rigidez, materialismo", "sim"),
    ],
}

# Golden Dawn: 36 decanatos, em ordem de signo (Áries 1º, 2º, 3º; Touro...). (carta menor, regente caldeu).
# A mesma tabela está no ASTRAL (astral/tradicoes.py, DEC); o teste automático confere que as duas batem.
DECANATOS = [("2 de Paus", "Marte"), ("3 de Paus", "Sol"), ("4 de Paus", "Vênus"), ("5 de Ouros", "Mercúrio"), ("6 de Ouros", "Lua"), ("7 de Ouros", "Saturno"),
             ("8 de Espadas", "Júpiter"), ("9 de Espadas", "Marte"), ("10 de Espadas", "Sol"), ("2 de Copas", "Vênus"), ("3 de Copas", "Mercúrio"), ("4 de Copas", "Lua"),
             ("5 de Paus", "Saturno"), ("6 de Paus", "Júpiter"), ("7 de Paus", "Marte"), ("8 de Ouros", "Sol"), ("9 de Ouros", "Vênus"), ("10 de Ouros", "Mercúrio"),
             ("2 de Espadas", "Lua"), ("3 de Espadas", "Saturno"), ("4 de Espadas", "Júpiter"), ("5 de Copas", "Marte"), ("6 de Copas", "Sol"), ("7 de Copas", "Vênus"),
             ("8 de Paus", "Mercúrio"), ("9 de Paus", "Lua"), ("10 de Paus", "Saturno"), ("2 de Ouros", "Júpiter"), ("3 de Ouros", "Marte"), ("4 de Ouros", "Sol"),
             ("5 de Espadas", "Vênus"), ("6 de Espadas", "Mercúrio"), ("7 de Espadas", "Lua"), ("8 de Copas", "Saturno"), ("9 de Copas", "Júpiter"), ("10 de Copas", "Marte")]

# arcano maior de cada signo (Golden Dawn), índice 0 = Áries
MAIOR_DO_SIGNO = ["m04", "m05", "m06", "m07", "m08", "m09", "m11", "m13", "m14", "m15", "m17", "m18"]


def _montar():
    cartas = []
    for i, (num, nome, astro, n, inv, sn) in enumerate(_MAIORES):
        cartas.append({"id": f"m{i:02d}", "nome": nome, "numero": num, "valor": i, "naipe": "maiores", "elemento": "",
                       "normal": n, "invertido": inv, "sim_nao": sn, "astro": astro})
    decan = {}
    for k, (carta, regente) in enumerate(DECANATOS):
        decan[carta] = f"{k % 3 + 1}º decanato de {SIGNOS[k // 3]} ({regente})"
    for nk, (nnome, elem) in NAIPES.items():
        for r, (n, inv, sn) in enumerate(_MENORES[nk]):
            posto = POSTOS[r]
            nome = f"{posto} de {nnome}"
            if r == 0:
                astro = f"raiz do {elem} (elemento)" if elem in ("Fogo", "Ar") else f"raiz da {elem} (elemento)"
            else:
                astro = decan.get(nome, "")
            cartas.append({"id": f"{nk}_{r + 1:02d}", "nome": nome, "numero": posto, "valor": r + 1, "naipe": nk, "elemento": elem,
                           "normal": n, "invertido": inv, "sim_nao": sn, "astro": astro})
    return cartas


CARTAS = _montar()
POR_ID = {c["id"]: c for c in CARTAS}
POR_NOME = {c["nome"]: c for c in CARTAS}


def sentido(carta, invertida):
    return carta["invertido"] if invertida else carta["normal"]


def resposta_sim_nao(carta, invertida):
    """Regra simples e declarada (não é verdade universal): em pé vale a tendência da carta; invertida,
    'sim' vira 'talvez', 'talvez' vira 'não' e 'não' continua 'não'."""
    t = carta["sim_nao"]
    if not invertida:
        return t
    return {"sim": "talvez", "talvez": "nao", "nao": "nao"}[t]
