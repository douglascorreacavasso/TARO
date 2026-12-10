"""Vocabulário editorial de observação simbólica. Não é identificação visual nem oráculo factual."""
import unicodedata

def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFD',str(s).casefold()) if unicodedata.category(c)!='Mn').strip()

# Cada grupo oferece questões de leitura, e não significados universais.
GRUPOS = {
 'pedra': ('material; estabilidade; resistência; transformação', 'Quartzo, Ametista, Citrino, Quartzo rosa, Quartzo fumê, Quartzo transparente, Obsidiana, Ônix, Ágata, Jaspe, Jade, Turmalina, Hematita, Pirita, Malaquita, Azurita, Lápis-lazúli, Sodalita, Labradorita, Pedra da lua, Granada, Rubi, Safira, Esmeralda, Diamante, Opala, Topázio, Turquesa, Cornalina, Aventurina, Fluorita, Calcita, Selenita, Amazonita, Água-marinha, Âmbar, Pérola, Coral, Basalto, Granito, Mármore'),
 'planta': ('crescimento; ciclo; ambiente; cuidado', 'Rosa, Lírio, Lótus, Girassol, Violeta, Jasmim, Lavanda, Alecrim, Arruda, Sálvia, Manjericão, Hortelã, Louro, Hera, Samambaia, Oliveira, Carvalho, Pinheiro, Cipreste, Salgueiro, Bétula, Palmeira, Figueira, Macieira, Videira, Trigo, Milho, Romã, Cogumelo, Musgo, Espinho, Folha, Raiz, Semente, Fruto, Flor, Galho, Árvore'),
 'animal': ('comportamento; movimento; relação com o ambiente', 'Leão, Tigre, Lobo, Raposa, Cachorro, Gato, Cavalo, Touro, Vaca, Carneiro, Cabra, Cervo, Urso, Coelho, Lebre, Elefante, Macaco, Serpente, Lagarto, Crocodilo, Tartaruga, Sapo, Peixe, Golfinho, Baleia, Águia, Coruja, Corvo, Pomba, Cisne, Pavão, Falcão, Galo, Borboleta, Abelha, Libélula, Aranha, Escorpião, Besouro, Formiga, Morcego, Dragão, Fênix, Unicórnio'),
 'objeto': ('função; uso; relações entre figuras', 'Chave, Espada, Adaga, Escudo, Cetro, Bastão, Cálice, Taça, Moeda, Livro, Pergaminho, Pena, Tinta, Balança, Coroa, Trono, Espelho, Relógio, Ampulheta, Lanterna, Vela, Tocha, Sino, Corrente, Corda, Âncora, Roda, Máscara, Véu, Anel, Colar, Bracelete, Bolsa, Caixa, Baú, Porta, Janela, Ponte, Escada, Torre, Templo, Altar, Mesa, Cadeira, Barco, Carro, Arco, Flecha, Martelo, Foice, Instrumento musical, Harpa, Tambor, Flauta, Leque, Agulha, Tesoura, Pincel'),
 'geometria': ('forma; repetição; simetria; limites', 'Círculo, Esfera, Triângulo, Quadrado, Retângulo, Losango, Pentágono, Hexágono, Octógono, Cubo, Pirâmide, Espiral, Labirinto, Mandala, Estrela de cinco pontas, Estrela de seis pontas, Cruz, Linha, Ponto, Onda, Arco, Anel, Elipse, Vesica piscis, Flor da vida, Mosaico, Grade'),
 'ceu': ('luz; ciclos; distância; observação', 'Sol, Lua, Lua crescente, Lua cheia, Lua minguante, Lua nova, Eclipse, Estrela, Constelação, Cometa, Meteoro, Nebulosa, Galáxia, Nuvem, Raio, Arco-íris, Aurora, Amanhecer, Anoitecer'),
 'astrologia': ('correspondência dependente da escola astrológica', 'Áries, Touro, Gêmeos, Câncer, Leão, Virgem, Libra, Escorpião, Sagitário, Capricórnio, Aquário, Peixes, Sol, Lua, Mercúrio, Vênus, Marte, Júpiter, Saturno, Urano, Netuno, Plutão, Nodo Norte, Nodo Sul, Ascendente, Meio do Céu'),
 'sefira': ('posição e função na Árvore da Vida conforme tradição indicada', 'Keter, Chokhmah, Binah, Chesed, Gevurah, Tiferet, Netzach, Hod, Yesod, Malkuth, Da’at (posição especial, não uma das dez sefirot tradicionais)'),
 'caminho_sefirotico': ('ligação entre posições; numeração e atribuição variam conforme o sistema', ', '.join('Caminho '+str(i) for i in range(11,33))),
 'letra_hebraica': ('letra; nome; correspondência conforme escola', 'Alef, Bet, Gimel, Dalet, He, Vav, Zayin, Chet, Tet, Yod, Kaf, Lamed, Mem, Nun, Samekh, Ayin, Pe, Tsadi, Qof, Resh, Shin, Tav'),
 'elemento': ('materialidade; mudança; contraste', 'Fogo, Água, Ar, Terra, Éter, Gelo, Vapor, Fumaça, Cinza, Poeira, Metal, Madeira, Luz, Sombra'),
 'paisagem': ('contexto; percurso; fronteira', 'Montanha, Vale, Deserto, Floresta, Jardim, Campo, Mar, Rio, Lago, Fonte, Cachoeira, Ilha, Praia, Caverna, Penhasco, Estrada, Encruzilhada, Cidade, Ruína, Horizonte'),
 'cor': ('contraste; destaque; composição visual; associação cultural', 'Vermelho, Laranja, Amarelo, Verde, Azul, Índigo, Violeta, Roxo, Rosa, Branco, Preto, Cinza, Dourado, Prateado, Marrom, Bege, Turquesa'),
 'figura': ('papel; postura; relação entre personagens', 'Pessoa, Criança, Ancião, Rei, Rainha, Guerreiro, Sacerdote, Sacerdotisa, Mago, Viajante, Mensageiro, Anjo, Esqueleto, Casal, Grupo, Gigante, Sombra, Animal humanoide'),
 'gesto': ('direção; ação; intenção interpretativa', 'Olhar à esquerda, Olhar à direita, Olhar para cima, Olhar para baixo, Mãos abertas, Mãos unidas, Mão erguida, Sentado, Em pé, Ajoelhado, Caminhando, Correndo, Dançando, Abraçando, Segurando, Apontando'),
 'numero': ('quantidade; repetição; ordem', ', '.join(str(i) for i in range(0,33))),
 'vestuario': ('identidade visual; função; contexto cultural', 'Manto, Túnica, Armadura, Chapéu, Capuz, Sapato, Luva, Cinto, Vestido, Saia, Calça, Camisa, Uniforme, Sandália, Diadema, Véu'),
 'simbolo': ('forma; contexto; fonte; convenção', 'Árvore da vida, Yin-yang, Ouroboros, Caduceu, Ankh, Pentáculo, Triskle, Nó, Selo, Sigilo, Runa, Olho, Asa, Halo, Infinito, Mão, Coração, Caveira, Chama, Gota, Espinho, Flor, Letra, Número'),
 'desconhecido': ('elemento ainda não identificado; investigar sem presumir significado', ''),
}
ESPECIFICOS = {
 ('pedra','ametista'):'cor violeta; contemplação e sobriedade como associações simbólicas possíveis, não propriedades comprovadas',
 ('pedra','quartzo rosa'):'tom rosado; afeto e cuidado como associações simbólicas possíveis',
 ('objeto','chave'):'acesso; abertura; segredo; possibilidade de passagem',
 ('objeto','balanca'):'equilíbrio; comparação; julgamento',
 ('planta','rosa'):'beleza; afeto; contraste entre flor e espinho',
 ('animal','serpente'):'renovação; cautela; movimento; ambivalência',
 ('geometria','circulo'):'continuidade; ciclo; delimitação',
 ('ceu','lua'):'ciclo; mudança de iluminação; fases; ambiguidade',
}
# Leituras editoriais sugeridas por aspecto visual, uso ou motivo narrativo.
# Não são propriedades terapêuticas ou correspondências universais.
for categoria, linhas in {
 'pedra': 'Quartzo|clareza; estrutura cristalina; atenção ao detalhe\nCitrino|tons amarelos; luminosidade; energia como metáfora\nQuartzo fumê|sombra; transparência parcial; transição\nQuartzo transparente|transparência; foco; refração\nObsidiana|superfície escura; reflexão; limites\nÔnix|contraste; camadas; contenção\nÁgata|faixas; diversidade; continuidade\nJaspe|variação de cor; materialidade; firmeza\nJade|ornamento; valor; refinamento\nTurmalina|variação de cor; contraste; estrutura\nHematita|brilho metálico; peso; ancoragem como metáfora\nPirita|brilho metálico dourado; aparência e valor\nMalaquita|bandas verdes; camadas; renovação como metáfora\nAzurita|azul intenso; profundidade visual\nLápis-lazúli|azul profundo; ornamentação; distinção\nSodalita|azul e veios; contraste; composição\nLabradorita|reflexos variáveis; mudança de perspectiva\nPedra da lua|reflexos luminosos; associação nominal à Lua e seus ciclos\nGranada|tons intensos; vitalidade como metáfora\nRubi|vermelho; raridade; destaque\nSafira|valor; brilho; contemplar a cor observada\nEsmeralda|verde; valor; crescimento como metáfora\nDiamante|brilho; lapidação; valor; resistência\nOpala|jogo de cores; diversidade; mudança de ângulo\nTopázio|lapidação; luz; contraste de cor\nTurquesa|azul esverdeado; ornamentação; passagem\nCornalina|tons quentes; movimento; iniciativa como metáfora\nAventurina|reflexos; descoberta; variação\nFluorita|variação cromática; formas geométricas\nCalcita|formas cristalinas; transformação; camadas\nSelenita|claridade; translucidez; brilho suave\nAmazonita|azul esverdeado; equilíbrio visual\nÁgua-marinha|tons aquáticos; transparência; fluidez como metáfora\nÂmbar|resina fossilizada; preservação; tempo\nPérola|camadas; brilho; formação gradual\nCoral|estrutura ramificada; origem marinha; rede\nBasalto|origem vulcânica; solidificação; densidade\nGranito|grãos; construção; duração\nMármore|veios; escultura; transformação por trabalho',
 'planta': 'Lótus|emergência da água; abertura; crescimento\nGirassol|orientação solar; luz; direção\nLírio|floração; forma; delicadeza\nLavanda|cor violeta; aroma como referência sensorial\nAlecrim|folhas aromáticas; memória como associação cultural\nOliveira|longevidade; cultivo; ramo como símbolo de paz em certos contextos\nCarvalho|porte; raízes; resistência\nSalgueiro|ramos flexíveis; adaptação; proximidade da água\nVideira|ramificação; fruto; colheita\nTrigo|semente; alimento; colheita\nRomã|múltiplas sementes; abundância; interior oculto\nEspinho|proteção; obstáculo; limite\nRaiz|origem; sustentação; conexão subterrânea\nSemente|potencial; início; tempo\nFlor|abertura; ciclo; efemeridade',
 'objeto': 'Espada|corte; decisão; defesa; conflito\nEscudo|proteção; limite; defesa\nCálice|recipiente; receber; oferecer\nMoeda|troca; valor; recurso\nLivro|registro; conhecimento; narrativa\nCoroa|autoridade; papel; reconhecimento\nTrono|posição; poder; responsabilidade\nEspelho|reflexo; perspectiva; auto-observação\nAmpulheta|passagem do tempo; duração; limite\nVela|luz; consumo; passagem do tempo\nCorrente|vínculo; restrição; continuidade\nÂncora|fixação; estabilidade; ligação\nRoda|ciclo; movimento; mudança de posição\nMáscara|papel; ocultação; apresentação\nPorta|acesso; transição; limite\nPonte|conexão; travessia; passagem\nEscada|etapas; deslocamento; direção\nTorre|altura; estrutura; isolamento\nFoice|corte; colheita; encerramento\nAnel|círculo; vínculo; compromisso',
 'animal': 'Leão|força; presença; domínio em contexto narrativo\nCoruja|visão noturna; silêncio; observação\nCorvo|contraste escuro; presença; deslocamento\nPomba|voo; encontro; paz em certas convenções\nBorboleta|metamorfose; transformação; etapas\nTartaruga|carapaça; proteção; ritmo\nCavalo|deslocamento; vínculo com cavaleiro; impulso\nPeixe|ambiente aquático; fluidez; cardume\nAranha|teia; conexão; construção\nAbelha|polinização; trabalho coletivo; colmeia',
}.items():
    for linha in linhas.splitlines():
        nome, leitura = linha.split('|',1)
        ESPECIFICOS.setdefault((categoria,normal(nome)),leitura)

def catalogo():
    return [{'id':k,'nome':k.replace('_',' ').capitalize(),'associacoes':v[0],'itens':[{'nome':n.strip(),'associacoes':ESPECIFICOS.get((k,normal(n)),v[0])} for n in v[1].split(',') if n.strip()]} for k,v in GRUPOS.items()]

def associar(chave, identidade=''):
    aliases={'cristal':'pedra','mineral':'pedra','flor':'planta','vegetal':'planta','sephira':'sefira','sephirah':'sefira','sefirot':'sefira','caminho':'caminho_sefirotico','caminho da sefira':'caminho_sefirotico','arvore da vida':'simbolo'}
    k=normal(chave).replace(' ','_'); k=aliases.get(normal(chave),k)
    if k not in GRUPOS:
        for cat,(_,itens) in GRUPOS.items():
            if normal(chave) in [normal(n) for n in itens.split(',') if n.strip()]:
                k=cat; identidade=identidade or chave;break
    base=GRUPOS.get(k,('',''))[0]
    texto=ESPECIFICOS.get((k,normal(identidade)),base)
    return {'categoria':k if k in GRUPOS else 'livre','associacoes':texto,'origem':'Vocabulário editorial do TARÔ; hipótese interpretativa, conferir com manual e tradição.'}
