# Ateliê simbólico — revisão incremental

- Catálogo: `app/taro/simbolos.py`, 19 categorias, 467 termos e 92 associações específicas. Sugestões editoriais (não bibliografia verificada); outras entradas herdam eixos da categoria.
- `biblioteca.json`: mantém os registros anteriores e acrescenta identidade, descrição, tradição, etiquetas, categoria e associações por região. `padroes_visuais` é uma preferência por perfil. Campos legados continuam aceitos. Fotos e manuais não são alterados.
- API: `bib_simbolos_catalogo`, `bib_simbolos_buscar`, `bib_padrao`, `bib_padrao_salvar`, `bib_oraculo_consultar`, extensão de `bib_regioes_salvar`.
- Integração: mesa física, tiragens virtuais, busca por símbolo. Snapshot das anotações e manual para novas tiragens; arquivos de imagem continuam referenciados por caminho. Oráculos sem equivalência clássica são consultados separadamente.
- Grafo: observações do dono são episódios individuais carta–região, preservando fonte e evitando clique completo entre todas as regiões. Não modifica o cérebro Nerael.
- Validação: teste novo de API e persistência, consulta de oráculo independente em diretório temporário, 9 suítes anteriores concluídas nesta rodada (incluindo 57 testes das cinco suítes tradicionais). Sintaxe JS e Python verificada. Nenhuma validação visual física, do runtime Pyodide ou do instalador Windows realizada nesta rodada.
