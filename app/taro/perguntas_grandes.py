# -*- coding: utf-8 -*-
"""TARÔ · acervo GRANDE de perguntas de treino (item 14 da lista de domingo; Claude, 01/12/2026).

O desenho V2 falava em 1.264 perguntas. As 54 escritas à mão em acervo.py continuam como estão; aqui entram mais de mil perguntas de sim ou não, todas com
resposta que dá para CONFERIR numa data (para o treino medir acerto contra o acaso de 50%). Elas saem de frases curtas escritas à mão (cláusulas) combinadas
com um prazo que faça sentido para o assunto: «A resposta do e-mail vai chegar» + «até sexta» = «A resposta do e-mail vai chegar até sexta?».
Nada é sorteado na hora: a lista é sempre a mesma, com ids fixos (tema_g001, tema_g002…), para o histórico do doug nunca perder o vínculo."""

PRAZOS_CURTOS = [("hoje", "hoje"), ("amanhã", "amanha"), ("até sexta", "semana"), ("nesta semana", "semana")]
PRAZOS_LONGOS = [("amanhã", "amanha"), ("até sexta", "semana"), ("nesta semana", "semana"), ("neste mês", "mes"), ("até o fim do mês", "mes")]

CLAUSULAS = {
    "cotidiano": (PRAZOS_CURTOS, [
        "O ônibus vai chegar no horário", "A encomenda vai chegar", "Vai chover aqui", "Vai fazer calor aqui", "Vai fazer frio aqui", "O trânsito vai estar livre no meu caminho",
        "Vai ter fila no mercado", "O telefone vai tocar na hora do almoço", "Alguém vai bater na porta de casa", "O time para o qual eu torço vai ganhar",
        "A internet vai funcionar sem queda", "Vou encontrar um conhecido na rua", "Vou receber uma ligação de um número desconhecido", "A primeira notícia que eu ler vai ser boa",
        "Vou achar a vaga de estacionamento perto do lugar", "Vou chegar ao compromisso sem atraso", "O elevador vai estar funcionando", "O mercado vai ter o produto que procuro",
        "Vou esquecer alguma coisa ao sair de casa", "Vai faltar luz na minha rua", "Vai faltar água na minha casa", "O carro vai pegar de primeira",
        "Vou receber um elogio inesperado", "Vou ganhar um brinde ou desconto", "Vou ver um arco-íris", "Vou ouvir a minha música favorita sem procurar",
        "O jantar vai ficar como eu planejei", "Vou conseguir resolver o que precisa de burocracia", "O ônibus vai estar lotado", "Vou perder alguma coisa de valor pequeno",
        "Vai chegar uma correspondência importante", "O pedido de comida vai chegar no prazo", "Vou cruzar com um gato ou cachorro simpático", "Vou me atrasar para algum compromisso",
        "Vou receber uma boa notícia por mensagem", "A fila do banco vai ser curta"]),
    "bem_estar": (PRAZOS_CURTOS, [
        "Vou dormir bem", "Vou acordar com disposição", "A dor de cabeça vai passar", "Vou fazer exercício", "Vou me sentir mais calmo depois de respirar fundo",
        "Vou comer de forma equilibrada", "Vou beber a quantidade de água que planejei", "Vou conseguir meditar", "Vou caminhar pelo menos meia hora", "Vou me sentir cansado à tarde",
        "Vou conseguir acordar cedo", "Vou ficar de bom humor", "Vou ter vontade de comer doce", "O resfriado vai melhorar", "A coluna vai doer",
        "Vou conseguir relaxar à noite", "Vou ter energia para terminar o dia", "Vou me alongar", "Vou usar o celular menos do que ontem", "Vou ficar ansioso com alguma coisa",
        "Vou rir de verdade com alguém", "Vou tomar sol", "Vou ter uma boa conversa que me deixe leve", "Vou cumprir a rotina de sono que combinei comigo",
        "Vou conseguir ficar sem refrigerante", "Vou me sentir confiante numa situação que me preocupa", "Vou ter um momento só para mim", "Vou me sentir motivado a começar o que adiei",
        "A consulta marcada vai acontecer no horário", "O resultado do exame vai ser tranquilo", "Vou conseguir descansar no fim de semana", "Vou me lembrar de tomar o remédio no horário"]),
    "amor": (PRAZOS_LONGOS, [
        "Esta pessoa vai me procurar", "A conversa sobre nós dois vai terminar bem", "Ele ou ela vai responder a minha mensagem", "Vou receber uma mensagem carinhosa",
        "O encontro marcado vai acontecer", "A relação vai ficar mais leve", "Vamos fazer as pazes", "Vou conhecer alguém novo", "Vamos conversar com sinceridade sobre o que incomoda",
        "Vou receber um convite para sair", "Vamos passar um tempo juntos sem discussão", "Ele ou ela vai dizer o que sente", "Vou conseguir dizer o que preciso sem brigar",
        "Vou me sentir mais seguro na relação", "Um ex vai entrar em contato", "Vou ter um encontro agradável", "Vamos combinar um programa a dois",
        "Vou receber um elogio de quem me interessa", "A distância entre nós vai diminuir", "Vamos resolver o mal-entendido de ontem", "Vou ouvir um 'eu te amo' sincero",
        "Vou me sentir mais leve sobre um amor passado", "Vamos definir o que somos", "Vou ver essa pessoa pessoalmente", "O ciúme vai pesar menos",
        "Vamos rir juntos de alguma coisa", "Vou ganhar um gesto de carinho", "Vou conseguir esperar sem ansiedade a resposta de quem gosto", "A pessoa de quem eu gosto vai responder rápido",
        "Vou ficar em paz com a minha situação amorosa", "Vamos fazer um plano para o próximo mês", "Vou receber uma ligação de quem eu gosto"]),
    "trabalho": (PRAZOS_LONGOS, [
        "A reunião vai ser boa para mim", "A resposta do e-mail vai chegar", "O projeto vai ser aprovado", "O cliente vai fechar o negócio", "Vou terminar a tarefa no prazo",
        "Vai surgir uma oportunidade nova", "O chefe vai elogiar o meu trabalho", "A entrega vai sair sem problema", "Vou receber uma proposta de trabalho", "A reunião vai ser adiada",
        "Vou conseguir resolver o problema do cliente", "O colega vai cumprir o que combinou", "Vou ser reconhecido por um bom resultado", "Vai haver mudança na equipe",
        "O orçamento vai ser aprovado", "Vou conseguir negociar o prazo", "Vou receber uma resposta sobre a vaga que me interessa", "A entrevista vai correr bem",
        "O sistema vai funcionar sem travar", "Vou conseguir organizar a minha agenda", "O contrato vai ser assinado", "Vou receber feedback positivo",
        "Vou ter um dia produtivo", "A apresentação vai ser bem recebida", "Vou conseguir falar com a pessoa que preciso", "O pagamento do serviço vai ser confirmado",
        "O fornecedor vai entregar no prazo", "Vou ser chamado para uma conversa importante", "Vou conseguir fechar o que está pendente", "A ideia que eu propus vai ser aceita",
        "O trabalho em equipe vai fluir", "Vou receber uma tarefa nova interessante", "Vou conseguir dizer não ao que não é prioridade", "O projeto vai passar para a próxima fase",
        "A empresa vai anunciar uma novidade", "Vou ter tempo livre para estudar"]),
    "dinheiro": (PRAZOS_LONGOS, [
        "Vai entrar um dinheiro extra", "O pagamento vai cair no dia certo", "Vou conseguir economizar", "Esta compra vai valer a pena", "O valor que me devem vai voltar",
        "A conta de luz vai vir mais baixa", "Vou vender o item que anunciei", "Vou receber o reembolso que espero", "Vou conseguir pagar a conta atrasada", "O preço do que quero vai baixar",
        "Vou receber uma proposta de renda extra", "A parcela vai caber no meu orçamento", "Vou encontrar um desconto no que preciso comprar", "O imposto vai ser menor do que eu imaginava",
        "Vou controlar os gastos sem sofrer", "O cliente vai pagar em dia", "Vou conseguir negociar uma dívida", "Vou receber uma devolução de dinheiro",
        "O salário vai entrar sem atraso", "Vou gastar menos do que planejei", "A venda que combinei vai se concretizar", "Vou conseguir guardar a quantia que defini",
        "O conserto vai custar menos do que o orçamento", "Vou ganhar algo de presente", "O banco vai aprovar o que pedi", "O investimento que estudo vai ter bom resultado",
        "Vou fazer uma compra por impulso", "A despesa inesperada vai ser pequena", "O dinheiro emprestado vai ser devolvido", "Vou conseguir quitar uma parcela",
        "O preço do combustível vai subir", "Vou receber um aumento ou um bônus"]),
    "estudos": (PRAZOS_LONGOS, [
        "Vou conseguir estudar o que planejei", "A prova vai ser mais fácil do que eu temo", "A nota vai sair", "Vou entender o assunto que está difícil", "O professor vai responder a minha dúvida",
        "Vou terminar o trabalho da faculdade", "Vou conseguir me concentrar por uma hora seguida", "O resultado da seleção vai sair", "Vou ser aprovado no que estou prestando", "Vou concluir o curso que comecei",
        "Vou conseguir organizar o material de estudo", "Vou aprender uma coisa nova que me anime", "O grupo de estudo vai se reunir", "A matrícula vai ser confirmada",
        "Vou me sentir mais confiante com a matéria", "Vou terminar a leitura do livro", "A aula vai ser interessante", "Vou entregar o trabalho dentro do prazo",
        "Vou conseguir tirar a dúvida que me trava", "A bolsa ou o desconto vai ser aprovado", "Vou acertar mais questões do que no último simulado", "Vou manter a rotina de estudo",
        "O certificado vai chegar", "Vou conseguir praticar o idioma que estudo"]),
    "familia": (PRAZOS_LONGOS, [
        "A família vai se reunir", "Vou receber a visita de um parente", "A conversa em família vai ser tranquila", "Vou ter notícias de um parente distante", "O almoço de família vai ser agradável",
        "Vou resolver a questão pendente com um parente", "Um parente vai me pedir ajuda", "Vou conseguir ajudar alguém da família", "As crianças vão se comportar bem",
        "Vou receber uma boa notícia da família", "Vamos combinar o próximo encontro", "O assunto delicado vai ser resolvido com calma", "Vou ligar para alguém da família e ser bem recebido",
        "A casa vai ficar em paz nos próximos dias", "Vou ganhar um gesto de carinho de alguém da família", "Vamos decidir juntos o que estava em aberto",
        "Vou me sentir compreendido em casa", "Alguém da família vai dar boas notícias de saúde", "Vamos conseguir viajar juntos", "Vou participar de uma data comemorativa em família"]),
    "viagem": (PRAZOS_LONGOS, [
        "A viagem planejada vai acontecer", "O voo vai sair no horário", "Vou encontrar uma hospedagem boa e barata", "O tempo vai ajudar no passeio", "Vou conseguir fechar o roteiro",
        "A reserva vai ser confirmada", "Vou fazer um passeio que me deixe feliz", "O documento de que preciso vai ficar pronto", "O trajeto vai ser tranquilo",
        "Vou conhecer um lugar novo", "A mala vai chegar junto comigo", "Vou receber uma dica de viagem que valha a pena", "O carro vai aguentar a estrada",
        "Vou ver alguém querido numa viagem", "O pacote que pesquisei vai baixar de preço", "Vou chegar ao destino sem atraso"]),
    "casa": (PRAZOS_LONGOS, [
        "O conserto vai ser feito", "O prestador vai aparecer no dia combinado", "Vou conseguir arrumar a casa como planejei", "A mudança vai se resolver", "O vizinho vai resolver o problema do barulho",
        "A obra vai terminar no prazo", "Vou encontrar o que perdi em casa", "O eletrodoméstico vai funcionar até a assistência chegar", "Vou resolver o problema da conta de condomínio",
        "A entrega do móvel vai acontecer", "Vou terminar a faxina que adiei", "O aluguel ou o financiamento vai ser aprovado", "A plantinha nova vai pegar",
        "Vou conseguir um bom preço no material", "O orçamento da reforma vai caber no que tenho", "Vou me sentir bem no meu espaço"]),
    "espiritual": (PRAZOS_LONGOS, [
        "Vou ter um sonho marcante", "Vou sentir um sinal claro", "A meditação vai ser profunda", "Vou me sentir em paz depois da oração ou da prática", "Vou receber uma intuição útil",
        "Vou ter uma sincronicidade que me chame atenção", "Vou conseguir manter a prática que comecei", "Vou ter clareza sobre uma decisão", "Uma lembrança importante vai voltar",
        "Vou me sentir grato por alguma coisa inesperada", "Vou ter um momento de silêncio de verdade", "Vou sentir que uma fase está fechando", "Vou ler algo que me toque",
        "Vou perceber um padrão que não via", "Vou conseguir perdoar uma coisa pequena", "Vou me sentir acompanhado num momento difícil"]),
}


def gerar():
    """lista fixa de perguntas sim/não conferíveis: [{id, tema, pergunta, formato, acaso, conferivel, prazo, dica}]"""
    out = []
    for tema, (prazos, frases) in CLAUSULAS.items():
        n = 0
        for frase in frases:
            for texto, chave in prazos:
                n += 1
                out.append({"id": f"{tema}_g{n:03d}", "tema": tema, "pergunta": f"{frase} {texto}?", "formato": "sim_nao", "acaso": 0.5, "conferivel": True, "prazo": chave,
                            "dica": "Sele na Mesa livre com a data em que dá para saber a resposta."})
    return out
