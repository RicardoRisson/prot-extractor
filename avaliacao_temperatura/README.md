# Etapa 4: avaliação do classificador em novas descrições de temperatura

Avaliação da versão 2 do classificador da etapa 3 em 100 descrições de temperatura que não participaram da construção das regras. As 100 descrições da etapa 2 continuam sendo o conjunto de **desenvolvimento**; as novas formam o conjunto de **avaliação**. Durante esta etapa, as regras do classificador não mudam.

O procedimento segue o `guia_etapa4_avaliacao_independente_temperatura.md` (versão 1.0, de 02/12/2026).

## Entradas e versões

| | |
| --- | --- |
| Corpus | `resultados_json/corpus.jsonl`, da etapa 1 (UniProt 2026_03; 8987 descrições, 3284 de temperatura) |
| Desenvolvimento | `anotacao_temperatura/amostra_temperatura.csv` (100 descrições da etapa 2) |
| Guia de anotação | `anotacao_temperatura/guia_anotacao_temperatura_etapa2.md`, versão 1.1 |
| Classificador avaliado | versão 2 da etapa 3: tag `etapa3-entrega`, commit `44f467f` (`codigo/classificar.py` e `classificacao_temperatura/regras.md`) |
| Branch desta etapa | `etapa4` |
| Anotador | Ricardo Risson Machado |
| Revisor | a definir pelo orientador |
| Ambiente | Python 3.14.8, só com a biblioteca padrão |

## Adaptação do classificador

O guia permite adaptar a leitura dos arquivos e o local das saídas, sem mudar as regras. As alterações foram:

- `codigo/classificar.py` e `codigo/comparar.py` passaram a aceitar `--amostra` e `--pasta`, para ler a amostra nova e gravar em `avaliacao_temperatura/`. Sem argumentos, os dois continuam usando os arquivos da etapa 3.
- `codigo/comparar.py` passou a ler arquivos com BOM (o caractere que o Excel coloca no início) e a avisar quando falta uma coluna.

Os padrões, a ordem das regras, a divisão em frases e os critérios de classificação e de comparação não mudaram. Conferência: rodando a versão adaptada nas 100 descrições do desenvolvimento, as previsões, a comparação e o resumo saíram idênticos aos da versão 2 (161 linhas de previsão, 97 de 97 descrições coincidentes), sem nenhuma alteração nos arquivos de `classificacao_temperatura/`.

## Como reproduzir

Da raiz do projeto:

```bash
python codigo/agrupar.py              # agrupa as descrições de temperatura e grava grupos_corpus.csv
python codigo/sortear_avaliacao.py    # sorteia os 100 grupos e grava amostra_avaliacao.csv
python codigo/restaurar_amostra.py    # regrava amostra_avaliacao.csv a partir do corpus, conferindo o sorteio
python codigo/sortear_revisao.py      # sorteia as 30 descrições da segunda anotação e grava revisao/
python codigo/verificar_avaliacao.py  # confere o formato da anotação inicial
```

O `agrupar.py` não sobrescreve um `grupos_corpus.csv` existente. Se o arquivo já existir, ele refaz o agrupamento e confere: se o resultado for idêntico, avisa e não altera nada; se for diferente, para com erro. Os dois scripts de sorteio também não refazem um sorteio já gravado: se os arquivos de saída existirem, param sem alterar nada. O `restaurar_amostra.py` só regrava a amostra quando o sorteio refeito coincide com a coluna `selecionado` do `grupos_corpus.csv`.

Os comandos de classificação e comparação serão acrescentados aqui.

## Agrupamento

### Para que serve

Antes do sorteio, as 3284 descrições de temperatura foram organizadas em grupos, para que a avaliação não use cópias ou quase cópias de textos do desenvolvimento. Uma proteína diferente pode ter exatamente a mesma descrição de outra.

O agrupamento usa um campo auxiliar, `texto_agrupamento`, que serve somente para formar os grupos. Ele não altera o `text_original`, o `text_normalized`, a anotação nem o classificador.

### Normalização do texto

A regra foi definida em 11/12/2026, antes do sorteio, e não deve ser alterada depois de conhecidos os resultados da avaliação. Os passos são aplicados ao `text_original`, nesta ordem:

1. **Citações.** Trechos entre parênteses que começam com `PubMed:`, `By similarity` ou `Ref.` são substituídos por um espaço. Outros conteúdos entre parênteses, como substratos e condições, são mantidos.
2. **Minúsculas.** Todas as letras são convertidas para minúsculas.
3. **Números.** Um número inteiro ou decimal com ponto (como 40 ou 61.5) é trocado pela palavra `num` quando não está colado a uma letra ou a um algarismo. Hífen, porcentagem, grau e as demais pontuações contam como separação. Um número colado a letras faz parte de um nome e é mantido (`hsp70`).
4. **Separadores.** Todo caractere que não é letra nem algarismo, inclusive o sublinhado, vira espaço. Espaços repetidos viram um só, e os espaços do início e do fim são retirados. As palavras ficam na ordem original.

Palavras como `not`, `after` e `before` não são removidas.

**Conferência das citações.** Nas 3284 descrições de temperatura, os conteúdos entre parênteses foram listados pela primeira palavra. Foram removidas 399 citações `PubMed:` e 15 `Ref.`; `By similarity` não aparece no texto de nenhuma descrição. Os demais parênteses trazem conteúdo da afirmação (substratos, íons como `(2+)`, condições como `at pH 7.5`, abreviações como `Tm` e faixas de temperatura) e foram mantidos. A única citação de outro formato é `(DOI=10.1016/j.enzmictec.2008.01.009)`, que aparece duas vezes na descrição de Q9S2A5. Ela foi mantida, porque o guia manda remover apenas os três formatos acima; sem ela, essa descrição continuaria no mesmo grupo (G1172, elegível), então o agrupamento não muda.

Exemplos, gerados pelo próprio `agrupar.py`:

| Texto original | `texto_agrupamento` |
| --- | --- |
| Optimum temperature is 40 degrees Celsius. | optimum temperature is num degrees celsius |
| Optimum temperature is 60 degrees Celsius. | optimum temperature is num degrees celsius |
| Has a melting temperature of 61.5 degrees Celsius. | has a melting temperature of num degrees celsius |
| Optimum temperature is 40-45 degrees Celsius. | optimum temperature is num num degrees celsius |
| Retains >95% of its activity after incubation at 60 degrees Celsius for 30 minutes. | retains num of its activity after incubation at num degrees celsius for num minutes |
| Shows a 3-fold higher specific activity at 37 degrees Celsius than at 25 degrees Celsius. | shows a num fold higher specific activity at num degrees celsius than at num degrees celsius |
| Optimum temperature is 65 degrees Celsius with 4-nitrophenyl phosphate as substrate. | optimum temperature is num degrees celsius with num nitrophenyl phosphate as substrate |
| Optimum temperature is 95 degrees Celsius (with Gly-pNA as substrate). | optimum temperature is num degrees celsius with gly pna as substrate |
| Hsp70 is stable at 37 degrees Celsius. | hsp70 is stable at num degrees celsius |
| Thermostable (PubMed:17401542, PubMed:9325430). | thermostable |

Os dois primeiros textos têm valores diferentes, mas são escritos da mesma forma. Por isso, ficam juntos.

Expressões regulares usadas (Python 3, módulo `re`):

```
Citações:     \((?:PubMed:|By similarity|Ref\.)[^)]*\)
Números:      (?<![^\W_])(?<!\d\.)\d+(?:\.\d+)?(?![^\W_])(?!\.\d)
Separadores:  [\W_]+
```

### Decisão sobre números ligados por hífen

O guia manda substituir os números isolados e manter os números que fazem parte de nomes, e dá como exemplo `Hsp70`, em que o número está colado às letras. Ele não trata o caso do número ligado a uma palavra por hífen, como "3-fold" ou "4-nitrophenyl".

**Decisão:** o hífen conta como separação, e esses números também viram `num`. Assim, "3-fold" vira `num fold`, "4-nitrophenyl" vira `num nitrophenyl` e "40-45" vira `num num`.

Motivos:

- O agrupamento serve para evitar que a avaliação use cópias de textos do desenvolvimento. Duas frases que diferem só nesse número, como "2-nitrophenyl" e "4-nitrophenyl", são escritas da mesma forma, e o classificador as trata igual. Juntá-las no mesmo grupo é o lado seguro: no máximo, alguns grupos a mais ficam fora do sorteio.
- É uma regra única, simples de descrever e de repetir.
- O efeito é pequeno. Na amostra de desenvolvimento, só 2 das 100 descrições têm esse padrão (P94526, "4-nitrophenyl", e Q3L8N0, "3-fold"). Para que um grupo mude, é preciso existir outro texto igual que difira apenas nesse número.

Consequência aceita: em nomes químicos, o número de posição se perde, e "2-nitrophenyl" e "4-nitrophenyl" ficam iguais no `texto_agrupamento`.

Alternativa considerada e não adotada: manter os números ligados por hífen a uma palavra. Ela preservaria os nomes químicos, mas trataria quantidades como "2-fold" e "3-fold" como nomes e poderia deixar frases quase iguais em grupos diferentes, uma no desenvolvimento e outra na avaliação.

### Formação dos grupos

Duas descrições de temperatura ficam ligadas quando:

- pertencem à mesma proteína (mesmo `accession`);
- têm o mesmo `texto_agrupamento`; ou
- têm similaridade de Jaccard maior ou igual a 0,85 entre os conjuntos de trigramas de palavras (três palavras consecutivas). Trigramas repetidos num texto contam uma vez. A comparação é feita com números inteiros (100 × compartilhados ≥ 85 × união), para evitar erro de arredondamento. Textos com menos de três palavras só se ligam pelos dois primeiros critérios.

As ligações indiretas também contam: se A se liga a B, e B a C, os três ficam no mesmo grupo. A categoria anotada e a previsão do classificador não são usadas.

Os grupos são ordenados pelo menor `description_id` de cada um e recebem os identificadores `G0001`, `G0002` e assim por diante. Todo grupo que contém alguma das 100 descrições do desenvolvimento fica como `excluido_por_desenvolvimento`, inclusive os três casos que dependeram de artigos na etapa 3. Os demais ficam como `elegivel`.

### Resultado

| | |
| --- | --- |
| Descrições de temperatura | 3284 (3281 proteínas) |
| Textos de agrupamento distintos | 1252 |
| Pares de textos distintos ligados por Jaccard ≥ 0,85 | 9 |
| Grupos | 1243 |
| Grupos excluídos por desenvolvimento | 59 (1718 descrições) |
| Grupos elegíveis | 1184 (1566 descrições) |
| Maior grupo | 1334 descrições |

O maior grupo foi excluído por conter descrições do desenvolvimento. Como ele reúne a forma de redação mais comum ("Optimum temperature is X degrees Celsius."), essa forma fica praticamente ausente da amostra de avaliação. A população avaliada é a de grupos textuais que não participaram do desenvolvimento, e não a de todas as descrições do corpus.

O resultado está em `grupos_corpus.csv`, com uma linha por descrição de temperatura e as colunas `description_id`, `accession`, `grupo_id`, `texto_agrupamento`, `situacao_grupo` e `selecionado`. A coluna `selecionado` é preenchida no sorteio.

Esse é um critério prático de separação textual. Ele não demonstra que as proteínas tenham a mesma função nem identifica todas as paráfrases.

**Conferência.** O agrupamento foi refeito por uma implementação independente, sem as expressões regulares do `agrupar.py` e comparando todos os pares de textos com frações exatas. O `texto_agrupamento` e os 1243 grupos, com a mesma numeração, saíram idênticos. Os 9 pares ligados por Jaccard são variações mínimas do mesmo texto (uma palavra a mais ou repetida), e o grupo de 1334 descrições reúne apenas o texto "optimum temperature is num degrees celsius", sem ligações indiretas. O critério não reconhece paráfrases: algumas redações próximas às do desenvolvimento continuam elegíveis, como "Optimum temperature is about X degrees Celsius." (17 descrições) e "Optimum temperature is X to Y degrees Celsius." (17).

## Sorteio

Os 1184 grupos elegíveis foram ordenados por `grupo_id`, e 100 foram sorteados sem reposição com `random.Random(1042).sample`. Os grupos sorteados foram percorridos em ordem de `grupo_id`; em cada um, os membros foram ordenados por `description_id` e um foi escolhido com `choice`, no mesmo gerador, sem reiniciá-lo (inclusive nos grupos de um só membro). As 100 descrições foram ordenadas por `description_id` e copiadas do corpus, sem alteração, para `amostra_avaliacao.csv`, com as 11 colunas da amostra da etapa 2. Programa: `codigo/sortear_avaliacao.py`, Python 3.14.8.

A amostra tem 100 identificadores, 100 grupos e 100 proteínas diferentes, sem grupo ou proteína em comum com o desenvolvimento. Dos grupos sorteados, 90 têm uma única descrição. A seleção foi preservada no commit `bac4b69` (tag `etapa4-amostra`), antes do início da anotação, e não será alterada.

**Correção do arquivo da amostra.** O `amostra_avaliacao.csv` guardado no commit `bac4b69` tinha espaços antes do cabeçalho, o que impedia a leitura da coluna `description_id`. O arquivo foi regravado por `codigo/restaurar_amostra.py`, que refaz o sorteio com a semente 1042, confere que as 100 descrições são as marcadas como `sim` na coluna `selecionado` do `grupos_corpus.csv` e copia de novo os registros do corpus, sem alterar os textos. A correção foi feita depois da anotação inicial e não mudou nenhuma descrição da amostra.

## Segunda anotação

Antes da anotação, as 100 descrições da amostra foram ordenadas por `description_id`, e 30 foram sorteadas sem reposição com `random.Random(1043).sample` (`codigo/sortear_revisao.py`, Python 3.14.8). Como o sorteio foi feito antes da anotação, ele não depende das categorias nem das dúvidas encontradas. As 30 descrições estão em `revisao/amostra_revisao.csv`, e `revisao/anotacoes_revisor.csv` é a tabela vazia em que o revisor registra sua leitura. O revisor recebe só esses dois arquivos e o guia de anotação 1.1, sem as anotações do aluno, suas observações ou as previsões do programa.

## Anotação inicial

As 100 descrições foram anotadas por Ricardo Risson Machado com o guia de anotação 1.1, usando apenas o `text_original`, sem executar o classificador nessas descrições e sem consultar artigos. Citações no fim de uma afirmação ficaram fora do trecho, como na etapa 2. A primeira versão está em `anotacoes_iniciais.csv`, preservada no commit da tag `etapa4-intermediaria`; as decisões posteriores vão para a cópia `anotacoes_temperatura.csv`.

| | |
| --- | --- |
| Anotações | 200 |
| `temperatura_otima` | 76 |
| `atividade_em_temperatura` | 21 |
| `estabilidade_termica` | 103 |
| `condicao_experimental` | 0 |
| `outra_informacao` | 0 |
| `indefinida` | 0 |
| Status | 200 `anotado`, 0 `pendente` |
| Descrições com pendência | 0 |

A tabela foi conferida com `codigo/verificar_avaliacao.py`: identificadores únicos e em sequência na ordem do texto, as 100 descrições cobertas, categorias e status válidos, trechos encontrados literalmente no `text_original` e observação nas linhas `pendente` e `outra_informacao`.

## Estado do trabalho

**Entrega intermediária**

- [x] Versão avaliada preservada (tag `etapa3-entrega`) e branch `etapa4`
- [x] Classificador e comparação adaptados, com conferência nas 100 descrições do desenvolvimento
- [x] Agrupamento do corpus (`grupos_corpus.csv`)
- [x] Sorteio de 100 grupos elegíveis, semente 1042 (`amostra_avaliacao.csv`)
- [x] Material da segunda anotação, 30 descrições com semente 1043 (`revisao/`)
- [x] Anotação das 100 descrições (`anotacoes_iniciais.csv`)

**Entrega final**

- [ ] Concordância entre as duas anotações (`revisao/concordancia.csv`)
- [ ] Decisões e referência consolidadas (`decisoes_descricoes.csv` e `referencia_descricoes.csv`)
- [ ] Execução da versão 2 do classificador (`predicoes_temperatura.csv`)
- [ ] Comparação e resumo (`comparacao_descricoes.csv` e `resumo_classificacao.csv`)
- [ ] Análise dos erros (`analise_erros.csv`)

## Uso de IA

Um assistente de IA (Claude) foi usado como apoio no código de agrupamento e de sorteio (`agrupar.py`, `sortear_avaliacao.py` e `sortear_revisao.py`), na adaptação de `classificar.py` e `comparar.py`. A anotação das descrições novas é feita sem consultar IA, o classificador ou os artigos, como pede o guia.