# -*- coding: utf-8 -*-
"""TARÔ · SISTEMA DE AULAS (pedido do doug, 22/11/2026). Claude (infraestrutura).

Ensina, passo a passo, as contas e as técnicas do programa: o baralho (78 = 22 + 56), sentido em pé e invertido e a regra de sim/não,
numerologia das cartas e a carta de nascimento, decanato (do grau do Sol à carta menor), conversão entre baralhos (22/56/78),
tiragens e a conta do "sem repor", escolas (Waite, Marselha, Thoth), como medir sem se enganar (acaso, z, p) e técnicas diferentes de leitura.
Há também a aula de concentração (4 técnicas e um registro honesto de antes e depois).
Cada aula mostra as contas com os números das tabelas do próprio programa; o teste de 3 perguntas é CALCULADO na hora (sem gabarito digitado);
no fim, um botão leva ao exercício do assunto (aba Exercícios). Tudo offline."""
import datetime
import html
import math
import random

from . import acervo as AC
from . import astral_ponte as AP
from . import cartas as C
from . import tipos_baralho as TB

ESC = html.escape
NAIPE_NOME = {"paus": "Paus", "copas": "Copas", "espadas": "Espadas", "ouros": "Ouros"}


def _opcoes(rng, certa, erradas, n=4):
    erradas = [e for e in dict.fromkeys(erradas) if e != certa]
    rng.shuffle(erradas)
    ops = [certa] + erradas[: n - 1]
    rng.shuffle(ops)
    return ops, ops.index(certa)


def _q(chave, texto, certa, erradas, expl):
    ops, i = _opcoes(random.Random("taro-aula|" + chave), certa, erradas)
    if len(ops) < 4:
        raise ValueError("poucas opções em " + chave)
    return {"p": texto, "ops": ops, "c": i, "e": expl}


def _passo(t, txt, conta=None):
    return {"t": t, "txt": txt, "conta": conta or []}


def reduz22(n):
    """redução do tarô: soma dos dígitos até ficar em 22 ou menos (22 = O Louco)"""
    while n > 22:
        n = sum(int(c) for c in str(n))
    return n


def carta_por_valor(v):
    return C.POR_ID["m00" if v in (0, 22) else f"m{v:02d}"]


class Ctx:
    def __init__(self, nascimento=None):
        self.demo = not nascimento
        self.nasc = nascimento or "1993-07-29"
        self.d = datetime.date.fromisoformat(self.nasc)
        self.tir = None

    def tirada(self, tipo="completo_78", n=3, semente=7):
        cs, _ = TB.sortear_tipo(semente, tipo, n, True)
        return [(C.POR_ID[c["id"]], c["invertida"]) for c in cs]


# ---------------------------------------------------------------------------------------------- T1 baralho
def T1(c):
    cont = {k: sum(1 for x in C.CARTAS if x["naipe"] == k) for k in ("maiores", "paus", "copas", "espadas", "ouros")}
    passos = [
        _passo("1. O baralho tem 78 cartas: 22 arcanos maiores e 56 menores", "Os maiores são as cartas 'de figura' numeradas de 0 a 21. Os menores são 4 naipes de 14 cartas.",
               [f"maiores: {cont['maiores']}", f"menores: 4 naipes × 14 = {4 * 14}", f"total = {cont['maiores']} + {4 * 14} = {len(C.CARTAS)}"]),
        _passo("2. Os 14 de cada naipe", "Ás (1), 2 a 10, e quatro figuras da corte: Valete (11), Cavaleiro (12), Rainha (13) e Rei (14). Em alguns baralhos o Valete se chama Pajem ou Princesa.",
               ["Ás + 9 numeradas (2 a 10) = 10 cartas", "+ 4 figuras = 14", "numerados (Ás a 10) × 4 naipes = 40; figuras × 4 = 16; 40 + 16 = 56"]),
        _passo("3. Cada naipe é um elemento", "Paus = Fogo (ação, vontade), Copas = Água (emoção), Espadas = Ar (mente), Ouros = Terra (matéria, dinheiro).",
               [f"{NAIPE_NOME[k]} = {C.NAIPES[k][1]}" for k in C.NAIPES]),
    ]
    quiz = [_q("T1a", "Quantas cartas tem o baralho completo?", "78", ["72", "56", "80", "64"], "22 maiores + 4 × 14 menores = 78."),
            _q("T1b", "Que elemento tem o naipe de Copas?", "Água", ["Fogo", "Ar", "Terra"], "Paus=Fogo, Copas=Água, Espadas=Ar, Ouros=Terra."),
            _q("T1c", "Quantas cartas têm os menores numerados (Ás a 10) nos 4 naipes?", "40", ["36", "44", "56", "52"], "10 cartas × 4 naipes = 40.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Baralhos só de maiores (22), só de menores (56), de decanos (36) e outros recortes: veja a aba Conversões.",
                                                           "Em alguns baralhos a Força é VIII e a Justiça XI (Waite); em outros é o contrário (Marselha). Veja a aula das escolas."]}


# ---------------------------------------------------------------------------------------------- T2 sentidos
def T2(c):
    a, b = C.POR_ID["m17"], C.POR_ID["copas_05"]
    sn = lambda cart, inv: C.resposta_sim_nao(cart, inv)
    passos = [
        _passo("1. Cada carta tem dois sentidos: em pé e invertida", "Em pé mostra a energia da carta fluindo; invertida mostra a mesma energia travada, em excesso, atrasada ou voltada para dentro. Não é o 'oposto exato'.",
               [f"{a['nome']} em pé: {a['normal']}", f"{a['nome']} invertida: {a['invertido']}", f"{b['nome']} em pé: {b['normal']}", f"{b['nome']} invertida: {b['invertido']}"]),
        _passo("2. A regra de sim ou não (declarada, não é verdade universal)", "Cada carta tem uma tendência (sim, não ou talvez). Em pé, vale a tendência. Invertida, 'sim' vira 'talvez', 'talvez' vira 'não' e 'não' continua 'não'.",
               [f"{a['nome']}: tendência {a['sim_nao']} → em pé {sn(a, False)}, invertida {sn(a, True)}", f"{b['nome']}: tendência {b['sim_nao']} → em pé {sn(b, False)}, invertida {sn(b, True)}"]),
        _passo("3. Sentido por área da vida", "O mesmo arcano fala diferente em amor, trabalho, dinheiro, bem-estar e espiritual. Os 22 maiores foram escritos um a um; os menores usam o que cada naipe fala de cada área.",
               [f"{a['nome']} em amor: {AC.sentidos_area(a['id'])['amor']}", f"{a['nome']} em dinheiro: {AC.sentidos_area(a['id'])['dinheiro']}"]),
    ]
    quiz = [_q("T2a", f"{a['nome']} tem tendência «{a['sim_nao']}». Invertida, a resposta de sim/não pela regra do programa é…", sn(a, True).upper(), [x for x in ("SIM", "NAO", "TALVEZ") if x != sn(a, True).upper()] + ["NENHUMA"],
               "Invertida: sim→talvez, talvez→não, não→não."),
            _q("T2b", "A carta invertida significa…", "a mesma energia travada, em excesso ou atrasada", ["o oposto exato da carta em pé", "que a carta não vale", "sempre uma resposta negativa"], "É a energia da carta com dificuldade, não o oposto."),
            _q("T2c", f"Pela regra, {b['nome']} (tendência {b['sim_nao']}) em pé responde…", sn(b, False).upper(), [x for x in ("SIM", "NAO", "TALVEZ") if x != sn(b, False).upper()] + ["NENHUMA"], "Em pé vale a tendência da carta.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Leitura sem invertidas: muitos leitores só usam cartas em pé. O programa deixa desligar as invertidas ao tirar.",
                                                           "Invertida como 'energia interna' (em vez de bloqueio): outra tradição; use o campo 'meu sentido' para registrar o seu."]}


# ---------------------------------------------------------------------------------------------- T3 numerologia das cartas
def T3(c):
    d = c.d
    soma = d.day + d.month + d.year
    pers = reduz22(soma)
    alma = pers if pers < 10 else sum(int(x) for x in str(pers))
    cp, ca = carta_por_valor(pers), carta_por_valor(alma)
    estrela, rei = C.POR_ID["m17"], C.POR_ID["copas_14"]
    passos = [
        _passo("1. Cada carta tem um número", "Arcanos maiores: o próprio número (0 a 21). Menores: Ás = 1, 2 a 10, Valete 11, Cavaleiro 12, Rainha 13, Rei 14.",
               [f"{estrela['nome']} = {estrela['numero']} = {estrela['valor']}", f"{rei['nome']} = posto {rei['valor']}"]),
        _passo("2. Reduzir um número", "Some os dígitos até sobrar um dígito (1 a 9).",
               [f"{estrela['valor']} → {' + '.join(str(estrela['valor']))} = {sum(int(x) for x in str(estrela['valor']))}", f"{rei['valor']} → {' + '.join(str(rei['valor']))} = {sum(int(x) for x in str(rei['valor']))}"]),
        _passo(f"3. A carta de nascimento (data {d:%d/%m/%Y}" + (", exemplo" if c.demo else "") + ")", "Some o dia, o mês e o ano inteiro. Se passar de 22, reduza até caber em 22 (os arcanos vão de 0 a 21, e 22 = O Louco).",
               [f"{d.day} + {d.month} + {d.year} = {soma}"] + ([f"{soma} → {' + '.join(str(soma))} = {sum(int(x) for x in str(soma))}"] if soma > 22 else []) + [f"carta da personalidade = {cp['numero']} · {cp['nome']}"]),
        _passo("4. A carta da alma", "Reduza de novo a carta da personalidade, se ela tiver dois dígitos.",
               [f"{pers} → {' + '.join(str(pers))} = {alma}" if pers >= 10 else f"{pers} já tem um dígito", f"carta da alma = {ca['numero']} · {ca['nome']}"]),
    ]
    quiz = [_q("T3a", f"Reduza o número da carta {rei['nome']} ({rei['valor']}).", str(sum(int(x) for x in str(rei['valor']))), [str(i) for i in range(1, 10)], f"{rei['valor']} → {' + '.join(str(rei['valor']))}."),
            _q("T3b", f"Data {d:%d/%m/%Y}: dia + mês + ano dá quanto?", str(soma), [str(soma + 1), str(soma - 9), str(soma + 10)], f"{d.day} + {d.month} + {d.year} = {soma}."),
            _q("T3c", f"A carta da personalidade desta data (soma {soma}, reduzida até 22) é…", cp["nome"], [x["nome"] for x in C.CARTAS if x["naipe"] == "maiores" and x["id"] != cp["id"]][:8], f"{soma} reduzido até 22 = {pers}: {cp['nome']}.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Redução até 9 (a da numerologia pitagórica) × até 22 (a do tarô): uma carta de 1 a 9 aparece nas duas; de 10 a 22 só no tarô.",
                                                           "Carta anual: some dia + mês + o ano que você quer analisar e reduza até 22.", "Cartas de nascimento 'mestras' (11 e 22) são tratadas à parte por algumas escolas."]}


# ---------------------------------------------------------------------------------------------- T4 decanato
def T4(c):
    lon, fonte = AP.lon_sol(c.nasc)
    s = int(lon // 30)
    g = lon % 30
    dec = int(g // 10)
    menor, reg = C.DECANATOS[s * 3 + dec]
    maior = C.POR_ID[C.MAIOR_DO_SIGNO[s]]
    passos = [
        _passo(f"1. A posição do Sol ({c.d:%d/%m/%Y}" + (", exemplo" if c.demo else "") + ")", "O programa pede o Sol ao ASTRAL (a mesma conta das aulas de astrologia). A longitude é um número de 0 a 360.", [f"longitude do Sol = {lon:.3f}° (fonte: {fonte})"]),
        _passo("2. Signo e grau", "Divida por 30: o quociente é o signo (0 = Áries); o resto, o grau dentro do signo.", [f"{lon:.3f} ÷ 30 = {s} resto {g:.3f}", f"signo = {C.SIGNOS[s]};  grau = {g:.2f}°"]),
        _passo("3. O decanato (cada signo tem 3 de 10°)", "0° a 9,99° = 1º decanato; 10° a 19,99° = 2º; 20° a 29,99° = 3º.", [f"{g:.2f}° ÷ 10 = {g / 10:.2f} → parte inteira {dec} → {dec + 1}º decanato"]),
        _passo("4. As duas cartas", "O arcano maior é o do signo (Golden Dawn). A carta menor é a do decanato, na ordem dos 36 decanatos (2 a 10 de cada naipe).",
               [f"maior: {C.SIGNOS[s]} → {maior['numero']} · {maior['nome']}", f"menor: decanato nº {s * 3 + dec + 1} de 36 → {menor}  (regente {reg})"]),
    ]
    quiz = [_q("T4a", f"O Sol está a {g:.1f}° dentro do signo. Em que decanato?", f"{dec + 1}º decanato", [f"{k}º decanato" for k in (1, 2, 3) if k != dec + 1] + ["4º decanato"], f"{g:.1f} ÷ 10 = {g / 10:.2f} → {dec + 1}º."),
            _q("T4b", f"Qual o arcano maior do signo de {C.SIGNOS[s]} (Golden Dawn)?", maior["nome"], [x["nome"] for x in C.CARTAS if x["naipe"] == "maiores" and x["id"] != maior["id"]][:8], f"{C.SIGNOS[s]} → {maior['nome']}."),
            _q("T4c", f"A carta menor do {dec + 1}º decanato de {C.SIGNOS[s]} é…", menor, [C.DECANATOS[((s * 3 + dec) + k) % 36][0] for k in (1, 2, 5, 11)], f"Decanato nº {s * 3 + dec + 1}: {menor}.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Decanatos caldeus (a do programa): regentes na ordem Marte, Sol, Vênus, Mercúrio, Lua, Saturno, Júpiter.",
                                                           "Decanatos pelo signo do próprio planeta (tradição hindu/Dwadasamsa): outra divisão; não calculada.", "Sem hora de nascimento, perto da virada de signo ou de decanato o resultado pode mudar: o programa avisa."]}


# ---------------------------------------------------------------------------------------------- T5 conversões
def T5(c):
    exemplos = [("copas_05", "maiores_22", "numero"), ("copas_05", "maiores_22", "astro"), ("ouros_01", "maiores_22", "elemento"), ("m08", "decanos_36", "astro"), ("m00", "numeradas_40", "numero")]
    passos = []
    for cid, dest, met in exemplos:
        r = TB.converter(cid, dest, met)
        passos.append(_passo(f"{C.POR_ID[cid]['nome']} → baralho «{TB.TIPOS[dest]['nome']}», método {TB.METODOS[met].split(' (')[0]}", TB.METODOS[met] + ".",
                             [r["explicacao"], "resultado: " + (", ".join(C.POR_ID[i]["nome"] for i in r["resultado"]) or "sem correspondente")]))
    q1 = TB.converter("espadas_03", "maiores_22", "numero")
    q2 = TB.converter("copas_05", "maiores_22", "astro")
    n1, n2 = C.POR_ID[q1["resultado"][0]]["nome"], C.POR_ID[q2["resultado"][0]]["nome"]
    majores = [x["nome"] for x in C.CARTAS if x["naipe"] == "maiores"]
    quiz = [_q("T5a", "Pelo método Número, o 3 de Espadas corresponde a que arcano maior?", n1, [m for m in majores if m != n1][:8], q1["explicacao"]),
            _q("T5b", "Pelo método Astrologia, o 5 de Copas (1º decanato de Escorpião) corresponde a…", n2, [m for m in majores if m != n2][:8], q2["explicacao"]),
            _q("T5c", "Num baralho só de arcanos maiores (22), o que acontece com uma carta menor?", "ela é convertida por número, astrologia ou elemento", ["ela some", "ela vira O Louco", "ela continua igual"], "Os 3 métodos ligam menores a maiores; o resultado vem com a explicação.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Número: Ás=1 … Rei=14 ↔ arcano de mesmo número (15 a 21 reduzem pela soma dos dígitos).", "Astrologia (Golden Dawn): decanato → signo → arcano do signo; planetas e elementos têm seus arcanos.",
                                                           "Elemento: naipe ↔ elemento ↔ arcano (Paus XX, Copas XII, Espadas 0, Ouros XXI). As fontes discordam em detalhes: use o método que combina com a sua tradição."]}


# ---------------------------------------------------------------------------------------------- T6 tiragens e sem repor
def T6(c):
    tir = c.tirada("completo_78", 10, 5)
    k = len(tir)
    m = sum(1 for cart, _ in tir if cart["naipe"] == "maiores")
    resta = 78 - k
    cr = AC.TIRAGENS["cruz_celta"][2]
    p_maior = (22 - m) / resta
    nome_naipe = {}
    for cart, _ in tir:
        nome_naipe[cart["naipe"]] = nome_naipe.get(cart["naipe"], 0) + 1
    copas = nome_naipe.get("copas", 0)
    p_copas = (14 - copas) / resta
    passos = [
        _passo("1. Uma tiragem é um mapa de posições", "Cada posição tem um papel. Leia na ordem em que as posições foram numeradas e depois olhe o conjunto.",
               [f"Cruz Celta (Waite, 1911) tem {len(cr)} posições:"] + [f"{i + 1}. {p}" for i, p in enumerate(cr)]),
        _passo("2. 'Sem repor': o baralho encolhe", "Se você tira cartas e não as devolve, as chances das próximas mudam. É a conta hipergeométrica (sem reposição).",
               [f"cartas já tiradas: {k};  restam: 78 − {k} = {resta}", f"arcanos maiores que saíram: {m};  restam {22 - m} de 22"]),
        _passo("3. A chance da próxima carta ser um arcano maior", "Chance = maiores que restam ÷ cartas que restam.",
               [f"P(maior) = {22 - m} ÷ {resta} = {p_maior:.4f} ({p_maior:.1%})", f"antes de tirar nada era 22 ÷ 78 = {22 / 78:.4f} ({22 / 78:.1%})"]),
        _passo("4. A chance de um naipe", "O mesmo raciocínio para um naipe: 14 cartas no começo.",
               [f"copas que saíram: {copas};  restam {14 - copas}", f"P(copas) = {14 - copas} ÷ {resta} = {p_copas:.4f} ({p_copas:.1%})"]),
    ]
    quiz = [_q("T6a", f"Saíram {k} cartas, {m} delas arcanos maiores. Qual a chance da próxima ser maior?", f"{p_maior:.1%}", [f"{(22 - m) / 78:.1%}", f"{22 / resta:.1%}", f"{(m / k):.1%}"],
               f"({22 - m}) ÷ ({resta}) = {p_maior:.4f}."),
            _q("T6b", "Por que as chances mudam quando as cartas não voltam ao baralho?", "porque o baralho fica com menos cartas, e as que restam têm proporções diferentes", ["porque as cartas têm memória", "porque o embaralhador mudou", "elas não mudam"], "É só contagem: menos cartas, proporções novas."),
            _q("T6c", f"A Cruz Celta tem quantas posições?", str(len(cr)), [str(len(cr) + 1), str(len(cr) - 3), "12", "7"], "Dez posições, de 'A situação' a 'O resultado'.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Com reposição (devolver e embaralhar): cada carta tem sempre 1/78. O programa tem o botão 'Embaralhei de novo' na mesa.",
                                                           "Tiragem fechada (posições fixas, como a Cruz Celta) × aberta (você escolhe as posições): o acervo tem as duas. Há tiragens próprias por tipo de baralho (aba Conversões).",
                                                           "Ordem de leitura: numerada, por pares (claro/escuro, o jeito do doug), de fora para dentro, ou só pelo conjunto."]}


# ---------------------------------------------------------------------------------------------- T7 escolas
def T7(c):
    dif = TB.diferencas_escolas("waite", "marselha")
    dt = TB.diferencas_escolas("waite", "thoth")
    f, j = TB.converter_escola("m08", "waite", "marselha"), TB.converter_escola("m11", "waite", "marselha")
    passos = [
        _passo("1. Três escolas, três jeitos de numerar e nomear", "Waite (o do banco do programa) vem do baralho Rider-Waite-Smith (1909). Marselha é a tradição francesa. Thoth é o baralho de Crowley e Lady Frieda Harris.",
               [f"Waite → Marselha: {len(dif)} arcanos mudam de nome ou número", f"Waite → Thoth: {len(dt)} arcanos mudam de nome ou número"]),
        _passo("2. O caso clássico: Força e Justiça trocam de número", "No Waite a Força é VIII e a Justiça é XI; na Marselha a Justiça é VIII e a Força é XI (o Thoth segue a Marselha).",
               [f"Waite: {f['de']['nome']} {f['de']['numero']};  Marselha: {f['para']['nome']} {f['para']['numero']}", f"Waite: {j['de']['nome']} {j['de']['numero']};  Marselha: {j['para']['nome']} {j['para']['numero']}"]),
        _passo("3. Nomes que mudam", "No Thoth: Força = Luxúria, Justiça = Ajuste, Temperança = Arte, Julgamento = O Éon, Mundo = O Universo; Valete, Cavaleiro e Rei viram Princesa, Príncipe e Cavaleiro.", [f"{x['de']['nome']} → {x['para']['nome']} ({x['para']['numero']})" for x in dt[:8]]),
    ]
    quiz = [_q("T7a", "No Waite, que número tem A Força?", "VIII", ["XI", "XIV", "IV"], "Waite: Força VIII, Justiça XI. Marselha: o contrário."),
            _q("T7b", "Como o Thoth chama a carta que o Waite chama de A Justiça?", "Ajuste", ["Luxúria", "Arte", "O Éon"], "Thoth: Justiça = Ajuste (VIII)."),
            _q("T7c", "No Thoth, o Rei dos naipes da corte vira…", "Cavaleiro", ["Príncipe", "Princesa", "Rainha"], "Rei = Cavaleiro; Cavaleiro = Príncipe; Valete = Princesa.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Use a escola do SEU baralho ao ler: o número que está impresso na carta manda.", "Cada arcano tem também uma letra hebraica (veja a ficha da carta): Golden Dawn, não Marselha."]}


# ---------------------------------------------------------------------------------------------- T8 medir sem se enganar
def T8(c):
    n, p, a = 20, 0.5, 12
    media = n * p
    dp = math.sqrt(n * p * (1 - p))
    z = (a - media) / dp
    cauda = lambda k: sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n
    limite = next(k for k in range(n + 1) if cauda(k) <= 0.05)
    passos = [
        _passo("1. O acaso também acerta", "Em sim/não, quem chuta acerta 50%. Em 20 tentativas, o esperado só por sorte é 10 acertos, mas 9 ou 12 acontecem à toa.",
               [f"esperado = N · p = {n} · {p} = {media:g}", f"desvio-padrão = √(N·p·(1−p)) = √({n}·{p}·{1 - p}) = {dp:.3f}"]),
        _passo("2. O z: quantos desvios acima do esperado", "z = (acertos − esperado) ÷ desvio. Perto de 0 é sorte; z ≥ 1,64 já é incomum (5% ou menos).", [f"{a} acertos: z = ({a} − {media:g}) ÷ {dp:.3f} = {z:.2f}"]),
        _passo("3. O p exato (a cauda)", "A chance de acertar pelo menos 12 em 20 só por sorte é a soma das chances de 12, 13, …, 20 acertos.",
               [f"P(≥ {a}) = soma de C(20,k)/2^20, k de {a} a 20 = {cauda(a):.4f} ({cauda(a):.1%})", f"→ {cauda(a):.0%} das vezes alguém que só chuta faz {a} ou mais: NÃO prova nada"]),
        _passo("4. Quantos acertos para passar do acaso?", "Procure o menor número de acertos cuja cauda fica em 5% ou menos.", [f"P(≥ {limite - 1}) = {cauda(limite - 1):.4f}  (maior que 5%)", f"P(≥ {limite}) = {cauda(limite):.4f}  (≤ 5%) → a partir de {limite} em 20"]),
        _passo("5. Muitos testes, muitos 'achados' à toa", "Se você testa 100 ideias e aceita p ≤ 5%, espera 5 'achados' falsos só por sorte. Por isso o programa compara com o acaso, exige confirmar em dados novos e corrige pelo número de recortes olhados.",
               ["100 testes × 5% = 5 falsos esperados", "regra do programa: nenhum peso muda antes de 20 retornos e só se a diferença contra o acaso se confirmar"]),
    ]
    quiz = [_q("T8a", "Em 20 tentativas de sim/não (acaso 50%), quantos acertos se espera SÓ por sorte?", "10", ["12", "5", "15", "20"], "N · p = 20 · 0,5 = 10."),
            _q("T8b", f"12 acertos em 20: o z é…", f"{z:.2f}", [f"{z + 1:.2f}", f"{z * 2:.2f}", f"{-z:.2f}", f"{z + 2.1:.2f}"], f"({a} − 10) ÷ {dp:.3f} = {z:.2f}"),
            _q("T8c", "Quantos acertos em 20 (sim/não) passam de 5% de chance só por sorte?", f"{limite} ou mais", [f"{limite - 3} ou mais", f"{limite - 1} ou mais", f"{limite + 3} ou mais"], f"P(≥{limite}) = {cauda(limite):.3f}; P(≥{limite - 1}) = {cauda(limite - 1):.3f}.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Exato (binomial, esta aula) × aproximação normal (o z): a normal é boa com muitos testes; com poucos, o exato é mais honesto.",
                                                           "Séries separadas: sim/não, naipe, arcano e carta exata têm acasos diferentes (50%, 25%, 22/78, 1/78): nunca misture as séries.", "Confirmar em dados novos: escolher a regra num bloco e medir em outro é a única prova que vale."]}


# ---------------------------------------------------------------------------------------------- T9 técnicas de leitura
def T9(c):
    tir = c.tirada("completo_78", 3, 7)
    nomes = [f"{cart['nome']}{' (invertida)' if inv else ''}" for cart, inv in tir]
    m = sum(1 for cart, _ in tir if cart["naipe"] == "maiores")
    naipes = {}
    for cart, _ in tir:
        k = cart["naipe"]
        naipes[k] = naipes.get(k, 0) + 1
    soma = sum(cart["valor"] for cart, _ in tir)
    s = reduz22(soma)
    cs = carta_por_valor(s)
    inv = sum(1 for _, i in tir if i)
    passos = [
        _passo("A tiragem de exemplo: 3 cartas (semente 7)", "Passado, presente, futuro. Cada técnica abaixo olha a mesma tiragem de um jeito diferente.", [f"{i + 1}. {n}" for i, n in enumerate(nomes)]),
        _passo("1. Leitura por posição", "Cada carta responde a SUA posição. Leia uma de cada vez: o que a carta diz sobre o passado, o presente, o futuro.", [f"{p}: {nomes[i]}" for i, p in enumerate(["Passado", "Presente", "Futuro"])]),
        _passo("2. Leitura por conjunto (contar)", "Conte os arcanos maiores (eventos grandes, destino), os naipes (que área domina) e as invertidas (energia travada).",
               [f"arcanos maiores: {m} de 3", "naipes: " + (", ".join(f"{NAIPE_NOME[k]} {v}" for k, v in naipes.items() if k != "maiores") or "nenhum"), f"invertidas: {inv} de 3"]),
        _passo("3. Leitura por elementos", "Paus (Fogo) = ação, Copas (Água) = emoção, Espadas (Ar) = mente, Ouros (Terra) = matéria. O elemento que mais aparece é o tom da leitura.",
               [f"{n}: {C.POR_ID[tir[i][0]['id']]['elemento'] or 'arcano maior (sem elemento fixo)'}" for i, n in enumerate(nomes)]),
        _passo("4. Carta-síntese (numerologia)", "Some os números das cartas e reduza até 22: a carta resultante resume a tiragem.",
               [" + ".join(str(cart["valor"]) for cart, _ in tir) + f" = {soma}"] + ([f"{soma} → soma dos dígitos até 22 = {s}"] if soma > 22 else []) + [f"carta-síntese: {cs['numero']} · {cs['nome']}"]),
        _passo("5. Leitura por pares claro/escuro (o jeito do doug)", "Tire de duas em duas: claro = sim e sentido positivo; escuro = não e sentido equivalente à carta invertida, sem girar fisicamente. Se já estiver invertida, não inverte duas vezes. Vermelho é intensidade variável, sem equivalência fixa; carta de lado é posição física independente. Arcanos Maiores abrangem todos os aspectos da questão; Menores especificam detalhes. Compare os votos antes de concluir.", ["Na Mesa livre, marque o pulso de cada carta; no Treino, meça se o seu palpite supera o acaso."]),
    ]
    quiz = [_q("T9a", f"Nesta tiragem ({', '.join(nomes)}), quantos arcanos maiores há?", f"{m}", [str(x) for x in range(0, 4) if x != m] + ["4"], f"Contando: {m} maiores."),
            _q("T9b", f"A soma dos números das 3 cartas é {soma}. Reduzida até 22, qual a carta-síntese?", cs["nome"], [x["nome"] for x in C.CARTAS if x["naipe"] == "maiores" and x["id"] != cs["id"]][:8], f"{soma} → {s} = {cs['nome']}."),
            _q("T9c", "Na leitura por posição, cada carta responde…", "à posição em que caiu", ["só ao seu naipe", "à carta anterior", "ao signo do consulente"], "A posição dá o papel (passado, presente, futuro, obstáculo...).")]
    return {"passos": passos, "quiz": quiz, "tecnicas": ["Contar e somar (numerologia) é uma técnica OBJETIVA: dá o mesmo resultado para qualquer leitor. Interpretar o símbolo é subjetivo: anote o seu 'meu sentido'.",
                                                           "Leitura intuitiva (primeira imagem que vem), narrativa (contar uma história com as cartas) e dignidades elementais são outras escolhas; nenhuma é provada, todas são ferramentas de reflexão."]}


TECNICAS_FOCO = [
    {"id": "resp", "nome": "Respiração 4-2-6", "min": 3, "como": "Inspire contando 4, segure contando 2, solte contando 6. Três minutos só com o ar e a contagem. O programa guia as fases, devagar, sem piscar.", "quando": "antes de tirar ou de estudar."},
    {"id": "carta", "nome": "Olhar uma carta só", "min": 3, "como": "Escolha uma carta e olhe por 3 minutos. Em ordem: cores, figuras, ação, o sentimento que vem, um símbolo que chamou atenção. Escreva uma frase para cada. Só depois leia o sentido.", "quando": "para treinar a leitura da imagem."},
    {"id": "pergunta", "nome": "Pergunta clara (2 minutos)", "min": 2, "como": "Escreva a pergunta em uma frase. Diga se é sim/não ou aberta e o que você vai considerar como resposta, ANTES de tirar. Isso evita ler o que se quer ler.", "quando": "antes de selar uma leitura."},
    {"id": "pomodoro", "nome": "25 + 5 (um assunto por vez)", "min": 25, "como": "25 minutos em UMA aula ou em UM bloco de treino, sem trocar de aba, e 5 de pausa.", "quando": "para sessões longas."},
]

def T10(ctx):
    return {'passos':[
        _passo('Separar o acervo','Abra o baralho, confirme o modelo e mantenha as páginas e a transcrição fora da galeria de cartas.'),
        _passo('Identificar sem inventar','Escolha o arcano ou o nome do oráculo. Se não souber, deixe a identificação vazia e consulte o manual.'),
        _passo('Observar símbolos e fonte','Marque regiões, escreva a palavra-chave, a descrição e a identificação quando conhecida. Confira a tradição.'),
        _passo('Praticar e conferir','Escolha a tiragem, leia suas posições e registre o retorno; mantenha os dados experimentais distintos da leitura simbólica.')],
        'quiz':[
        _q('T10a','Um manual tem 115 páginas e nenhuma foto de carta. Quantas cartas com foto ele contém?','0',['22','78','115'],'Páginas são documentos, não cartas.'),
        _q('T10b','Ao não identificar uma pedra ilustrada, qual é a melhor ação?','Marcar pedra e deixar a identificação vazia',['Inventar o mineral','Excluir a carta','Marcar sempre ametista'],'A observação não implica identificação.'),
        _q('T10c','O texto OCR de uma carta tem erros. O que fazer?','Revisar o original e a fonte antes de aceitar',['Substituir todas as fontes','Selar como fato','Apagar o manual'],'OCR pode errar e deve ser revisado.')],
        'tecnicas':['Recorte sem destruir o original.','Compare símbolos e significados por tradição.','Verifique a ordem da tiragem antes de processar.']}

LICOES = [
    {"id": "T1", "titulo": "O baralho: 78 cartas, 22 maiores, 56 menores", "nivel": "começo", "fn": T1, "treinar": "baralho", "resumo": "Contas simples do baralho, os 14 de cada naipe e os elementos."},
    {"id": "T2", "titulo": "Sentido em pé, invertido e a regra do sim/não", "nivel": "começo", "fn": T2, "treinar": "sentido", "resumo": "Como cada carta fala e como o programa transforma isso em sim, não ou talvez."},
    {"id": "T3", "titulo": "Numerologia das cartas e a carta de nascimento", "nivel": "começo", "fn": T3, "treinar": "numero_carta", "resumo": "Reduzir números e achar a carta da sua data, passo a passo."},
    {"id": "T4", "titulo": "Do grau do Sol à carta (decanato)", "nivel": "meio", "fn": T4, "treinar": "decanato", "resumo": "Longitude, signo, decanato e as duas cartas que vêm da astrologia."},
    {"id": "T5", "titulo": "Converter entre baralhos (22, 56, 78)", "nivel": "meio", "fn": T5, "treinar": "conversao", "resumo": "Os três métodos de conversão com exemplos."},
    {"id": "T6", "titulo": "Tiragens e a conta do 'sem repor'", "nivel": "meio", "fn": T6, "treinar": "tiragem", "resumo": "Posições, ordem de leitura e como as chances mudam quando as cartas não voltam."},
    {"id": "T7", "titulo": "Escolas: Waite, Marselha e Thoth", "nivel": "meio", "fn": T7, "treinar": "escola", "resumo": "O que muda de nome e de número entre as escolas."},
    {"id": "T8", "titulo": "Medir sem se enganar: acaso, z e p", "nivel": "profissional", "fn": T8, "treinar": "acaso", "resumo": "Por que um acerto não prova nada e como o programa compara com o acaso."},
    {"id": "T9", "titulo": "Técnicas diferentes de leitura", "nivel": "meio", "fn": T9, "treinar": "ler_tiragem", "resumo": "Posição, conjunto, elementos, numerologia e pares claro/escuro sobre a mesma tiragem."},
    {"id":"T10","titulo":"Aprendiz: ateliê, manual e leitura simbólica","nivel":"começo","fn":T10,"treinar":"baralho","resumo":"Prática guiada de classificação, marcação, fonte e leitura."},
]
POR_ID = {l["id"]: l for l in LICOES}


def conteudo(lid, nascimento=None):
    if lid == "C1":
        return {"id": "C1", "titulo": "Concentração para ler e estudar", "nivel": "todos", "resumo": "Quatro técnicas curtas e o seu registro de antes e depois.", "foco": True, "passos": [], "quiz": [], "tecnicas": []}
    if lid not in POR_ID:
        raise ValueError("aula desconhecida: " + str(lid))
    base = {k: v for k, v in POR_ID[lid].items() if k != "fn"}
    base.update(POR_ID[lid]["fn"](Ctx(nascimento)))
    return base


# ---------------------------------------------------------------------------------------------- telas e progresso (misturado no Taro)
class AulasAPI:
    def _au(self):
        return self._ler_arq("aulas.json", {"perfis": {}})

    def _al(self, dados, pf):
        return dados["perfis"].setdefault(pf, {"passos": {}, "quiz": {}, "foco": []})

    def _nasc(self, pf):
        p = self.pessoa(pf)
        n = (p or {}).get("nascimento") or ""
        try:
            datetime.date.fromisoformat(n)
            return n
        except ValueError:
            return None

    def _grava_ok(self, pf):
        if pf == "visitante":
            return False
        self._perfil_ok(pf)
        return True

    def aula_passo(self, pf, lid, passo):
        if lid not in POR_ID:
            raise ValueError("aula desconhecida")
        if not self._grava_ok(pf):
            return {"gravado": False}
        with self.trava:
            d = self._au()
            al = self._al(d, pf)
            al["passos"][lid] = sorted(set(al["passos"].get(lid, [])) | {int(passo)})
            self._gravar_arq("aulas.json", d)
        return {"gravado": True, "feitos": al["passos"][lid]}

    def aula_quiz(self, pf, lid, respostas):
        c = conteudo(lid, self._nasc(pf))
        if len(respostas) != len(c["quiz"]):
            raise ValueError("responda todas as perguntas")
        det, certas = [], 0
        for q, r in zip(c["quiz"], respostas):
            try:
                r = int(r)
            except (TypeError, ValueError):
                raise ValueError("resposta inválida")
            ok = r == q["c"]
            certas += ok
            det.append({"ok": ok, "certa": q["ops"][q["c"]], "explicacao": q["e"]})
        out = {"acertos": certas, "total": len(c["quiz"]), "detalhe": det, "gravado": False}
        if self._grava_ok(pf):
            with self.trava:
                d = self._au()
                reg = self._al(d, pf)["quiz"].setdefault(lid, {"melhor": 0, "tentativas": 0})
                reg["tentativas"] += 1
                reg["melhor"] = max(reg["melhor"], certas)
                self._gravar_arq("aulas.json", d)
            out.update(gravado=True, melhor=reg["melhor"])
        return out

    def aula_foco(self, pf, dados):
        antes, depois = int(dados.get("antes", -1)), int(dados.get("depois", -1))
        tec = str(dados.get("tecnica", ""))
        if not (0 <= antes <= 5 and 0 <= depois <= 5) or tec not in {t["id"] for t in TECNICAS_FOCO}:
            raise ValueError("notas de 0 a 5 e técnica válida")
        if not self._grava_ok(pf):
            return {"gravado": False}
        with self.trava:
            d = self._au()
            al = self._al(d, pf)
            al["foco"].append({"quando": datetime.datetime.now().isoformat(timespec="seconds"), "tecnica": tec, "antes": antes, "depois": depois})
            al["foco"] = al["foco"][-500:]
            self._gravar_arq("aulas.json", d)
        return {"gravado": True}

    @staticmethod
    def _resumo_foco(foco):
        por = {}
        for f in foco:
            por.setdefault(f["tecnica"], []).append(f["depois"] - f["antes"])
        return [{"tecnica": t["nome"], "n": len(por.get(t["id"], [])), "media": (round(sum(por[t["id"]]) / len(por[t["id"]]), 2) if por.get(t["id"]) else None)} for t in TECNICAS_FOCO]

    def aulas_html(self, pf, lid=None):
        al = self._au()["perfis"].get(pf, {"passos": {}, "quiz": {}, "foco": []})
        nasc = self._nasc(pf)
        cx = lambda t, corpo: f'<div class="vidro painel"><h2>{ESC(t)}</h2>{corpo}</div>'
        if not lid:
            cards = ""
            for l in LICOES:
                c = conteudo(l["id"], nasc)
                n = len(c["passos"])
                qz = al["quiz"].get(l["id"])
                prog = f"passos {len(al['passos'].get(l['id'], []))}/{n}" + (f" · teste: melhor {qz['melhor']}/{len(c['quiz'])}" if qz else " · teste não feito")
                cards += (f'<div class="vidro painel"><h2>{l["id"]} · {ESC(l["titulo"])}</h2><p>{ESC(l["resumo"])}</p><p class="sub">nível: {ESC(l["nivel"])} · {ESC(prog)}</p>'
                          f'<button class="btn" data-aula="abrir" data-id="{l["id"]}">Abrir a aula</button></div>')
            cards += (f'<div class="vidro painel"><h2>C1 · Concentração para ler e estudar</h2><p>Quatro técnicas curtas e o seu registro de antes e depois.</p><p class="sub">{len(al["foco"])} registro(s)</p>'
                      f'<button class="btn" data-aula="abrir" data-id="C1">Abrir</button></div>')
            intro = cx("Aulas do Tarô: contas e técnicas passo a passo",
                       "<p>Cada aula mostra as contas com as tabelas do próprio programa, tem um teste de 3 perguntas calculado na hora, técnicas diferentes do assunto e um botão para treinar na aba <b>Exercícios</b>.</p>"
                       "<p class=\"sub\">Tarô aqui é ferramenta de reflexão e treino. As contas (baralho, numerologia, decanato, acaso) são exatas; a interpretação do símbolo é sua.</p>")
            return intro + '<div class="duas-iguais" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px">' + cards + "</div>"
        c = conteudo(lid, nasc)
        voltar = '<div class="linha"><button class="btn s" data-aula="indice">← todas as aulas</button></div>'
        if c.get("foco"):
            cards = ""
            for t in TECNICAS_FOCO:
                cards += (f'<div class="vidro painel"><h2>{ESC(t["nome"])} <span class="sub">{t["min"]} min</span></h2><p>{ESC(t["como"])}</p><p class="sub">Quando: {ESC(t["quando"])}</p>'
                          f'<div class="linha"><label>Concentração agora (0 a 5)<select id="foco-antes-{t["id"]}">{"".join(f"<option>{i}</option>" for i in range(6))}</select></label>'
                          f'<button class="btn" data-aula="foco-ini" data-tec="{t["id"]}" data-min="{t["min"]}">Começar</button></div><div id="palco-{t["id"]}"></div></div>')
            linhas = "".join(f'<tr><td>{ESC(x["tecnica"])}</td><td>{x["n"]}</td><td>{"—" if x["media"] is None else f"{x["media"]:+.2f}"}</td></tr>' for x in self._resumo_foco(al["foco"]))
            return (voltar + cx("Concentração", "<p>Escolha uma técnica, anote como estava antes, faça e anote como ficou depois. Sem promessa: o programa só guarda as suas notas e mostra a média da mudança.</p>")
                    + cards + cx("Seu registro", f'<table class="tab"><tr><th>Técnica</th><th>Registros</th><th>Mudança média</th></tr>{linhas}</table>'
                                 '<p class="sub">É a SUA nota de 0 a 5. A média não prova que a técnica causou a mudança (pode ser descanso); serve para comparar técnicas.</p>'))
        feitos = set(al["passos"].get(lid, []))
        passos = ""
        for i, s in enumerate(c["passos"]):
            conta = (f'<pre class="conta">{ESC(chr(10).join(s["conta"]))}</pre>') if s["conta"] else ""
            passos += cx(s["t"], f'<p>{ESC(s["txt"])}</p>{conta}<button class="btn s" data-aula="passo" data-id="{lid}" data-passo="{i}">{"✓ entendi" if i in feitos else "Entendi este passo"}</button>')
        tec = cx("Técnicas diferentes", "<ul>" + "".join(f"<li>{ESC(t)}</li>" for t in c["tecnicas"]) + "</ul>") if c["tecnicas"] else ""
        qs = ""
        for i, q in enumerate(c["quiz"]):
            qs += f'<p><b>{i + 1}. {ESC(q["p"])}</b></p><div class="opcoes">' + "".join(f'<label><input type="radio" name="q{i}" value="{j}"> {"ABCD"[j]}) {ESC(o)}</label>' for j, o in enumerate(q["ops"])) + "</div>"
        qz = al["quiz"].get(lid)
        quiz = cx("Teste de compreensão", f'<form data-aula="quiz" data-id="{lid}">{qs}<button class="btn">Conferir</button></form><div class="resultado-quiz"></div>'
                  + (f'<p class="sub">Melhor até agora: {qz["melhor"]}/{len(c["quiz"])} em {qz["tentativas"]} tentativa(s).</p>' if qz else ""))
        treinar = f'<div class="linha"><button class="btn" data-aula="treinar" data-tipo="{ESC(c.get("treinar", ""))}">Treinar este assunto (aba Exercícios)</button></div>' if c.get("treinar") else ""
        cab = cx(f'{c["id"]} · {c["titulo"]}', f'<p>{ESC(c["resumo"])}</p><p class="sub">nível: {ESC(c["nivel"])}' + (" · usando a data de exemplo 29/07/1993 (cadastre o nascimento do perfil para usar a sua)" if lid in ("T3", "T4") and not nasc else "") + "</p>")
        return voltar + cab + passos + tec + quiz + treinar
