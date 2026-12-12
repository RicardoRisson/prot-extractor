# Guia de trabalho: avaliação do classificador em novas descrições de temperatura

**Etapa 4 — versão 1.0, de 02/12/2026**

## O que vamos fazer

Vamos avaliar a versão 2 do classificador em **100 descrições que não participaram da construção das regras**. A pergunta é: o método consegue identificar os tipos de informação quando encontra textos novos?

O produto desta etapa será uma nova amostra anotada, acompanhada das previsões, dos resultados da comparação e de uma análise dos erros. Parte da amostra também será anotada por uma segunda pessoa, para verificarmos a consistência das decisões humanas.

As 100 descrições anteriores continuam sendo o conjunto de **desenvolvimento**. As novas formarão um conjunto de **avaliação**. Durante esta etapa, as regras do classificador permanecerão iguais às da versão 2. Primeiro vamos medir o comportamento dessa versão; as melhorias ficarão para uma etapa posterior.

Teremos duas entregas:

- **Intermediária:** seleção registrada, 100 descrições anotadas e material preparado para a segunda anotação.
- **Final:** referência consolidada, avaliação do classificador e análise dos resultados.

## 1. Preserve a versão que será avaliada

Feche a etapa 3 com a tag `etapa3-entrega`, mantendo os arquivos finais da versão 2. Registre no README o commit, isto é, o identificador da versão do código que será utilizada. A versão revisada ao final da etapa 3 corresponde ao commit iniciado por `44f467f`.

Organize o trabalho novo na branch `etapa4`, em uma pasta chamada `avaliacao_temperatura/`. Preserve os arquivos das etapas anteriores.

Use como entradas:

| Material | Para que será usado |
| --- | --- |
| `resultados_json/corpus.jsonl`, da etapa 1 | Selecionar novas descrições do corpus já coletado, na versão 2026_03 do UniProt. |
| `anotacao_temperatura/amostra_temperatura.csv` | Identificar as 100 descrições usadas no desenvolvimento. |
| Guia de anotação da etapa 2, versão 1.1 | Anotar os textos novos com os mesmos critérios. |
| Classificador e catálogo de regras da etapa 3, versão 2 | Produzir as previsões que serão avaliadas. |

Você pode adaptar a leitura dos arquivos e o local das saídas para trabalhar com a amostra nova. Mantenha intactos os padrões, a ordem das regras, a divisão em frases e os critérios de classificação. Confira essa adaptação nas 100 descrições antigas: ela deve produzir as mesmas categorias, situações e trechos da versão 2.

Não é necessário fazer outra coleta do UniProt nesta etapa.

## 2. Separe textos repetidos ou muito semelhantes

Antes do sorteio, vamos organizar as **3.284 descrições de temperatura** em grupos. Isso evita avaliar o método com cópias de textos usados para escrever as regras. Uma proteína diferente pode ter exatamente a mesma descrição de outra.

### Prepare uma versão do texto apenas para o agrupamento

Crie um campo auxiliar chamado `texto_agrupamento`, partindo do `text_original`:

1. Remova apenas citações entre parênteses iniciadas por `PubMed:`, `By similarity` ou `Ref.`. Preserve outros conteúdos entre parênteses, como substratos e condições.
2. Converta as letras para minúsculas.
3. Substitua números inteiros e decimais isolados pela palavra `num`. Faça isso também com temperaturas, porcentagens e tempos. Números dentro de nomes, como `Hsp70`, permanecem no nome.
4. Trate pontuação e símbolos como separadores. Preserve as palavras e os números que fizerem parte de nomes, mantenha sua ordem e reduza espaços repetidos a um espaço.

Não remova palavras como `not`, `after` ou `before`. Elas podem mudar o sentido da afirmação. Não altere `text_original` nem `text_normalized`; esse campo auxiliar serve somente para o agrupamento.

Exemplo:

| Texto original | Texto para agrupamento |
| --- | --- |
| Optimum temperature is 40 degrees Celsius. | optimum temperature is num degrees celsius |
| Optimum temperature is 60 degrees Celsius. | optimum temperature is num degrees celsius |

Os valores são diferentes, mas a forma de escrever a informação é a mesma. Por isso, os dois textos ficarão juntos.

### Forme os grupos

Ligue duas descrições quando ocorrer pelo menos uma destas situações:

- Pertencem à mesma proteína, identificada por `accession`.
- Têm o mesmo `texto_agrupamento`.
- São muito semelhantes pelo critério abaixo.

Para a terceira situação, use conjuntos de sequências de **três palavras consecutivas**, chamados trigramas de palavras. Por exemplo, `optimum temperature is num` produz `optimum temperature is` e `temperature is num`.

A similaridade de Jaccard é o número de trigramas diferentes compartilhados pelos dois textos dividido pelo número de trigramas diferentes presentes em pelo menos um deles. Agrupe quando essa proporção for **maior ou igual a 0,85**. Trigramas repetidos dentro do mesmo texto contam uma vez. Quando algum texto tiver menos de três palavras, use apenas as duas primeiras situações de ligação.

Reúna também as ligações indiretas: se A está ligado a B, e B a C, os três pertencem ao mesmo grupo. Não use a categoria anotada ou a previsão do classificador para formar os grupos.

Esse é um critério prático de separação textual. Ele não demonstra que as proteínas tenham a mesma função nem identifica todas as paráfrases. Não o modifique depois de conhecer os resultados da avaliação.

Ordene os grupos pelo menor `description_id` de cada um e atribua identificadores estáveis, como `G0001`, `G0002` e assim por diante.

### Separe os grupos disponíveis para o sorteio

Se um grupo contiver qualquer uma das 100 descrições do desenvolvimento, **todo o grupo fica fora do sorteio**. Isso também vale para os três casos que dependeram de artigos: eles foram vistos durante o desenvolvimento.

Salve `grupos_corpus.csv`, com uma linha para cada descrição de temperatura:

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador original. |
| `accession` | Identificador da proteína. |
| `grupo_id` | Grupo formado pelas ligações acima. |
| `texto_agrupamento` | Texto auxiliar usado na comparação. |
| `situacao_grupo` | `excluido_por_desenvolvimento` ou `elegivel`. |
| `selecionado` | `sim` ou `nao`, preenchido depois do sorteio. |

Registre no README quantos grupos e quantas descrições ficaram disponíveis e quantos foram excluídos. Explique o procedimento de normalização com precisão suficiente para outra pessoa repeti-lo.

## 3. Sorteie e preserve a amostra nova

Sorteie **100 grupos elegíveis**, sem reposição, usando a **semente 1042**. Depois, escolha uma descrição de cada grupo sorteado.

Para permitir a repetição do sorteio:

1. Ordene a lista de grupos elegíveis por `grupo_id` antes de sortear.
2. Use um gerador aleatório dedicado, iniciado com a semente 1042, para sortear os 100 grupos com a mesma chance para cada grupo.
3. Percorra os grupos sorteados em ordem de `grupo_id`. Em cada um, ordene os membros por `description_id` e escolha um deles com o mesmo gerador, sem reiniciá-lo.
4. Ordene as 100 descrições escolhidas por `description_id` para salvar a amostra. Registre a versão do Python e as operações usadas no sorteio.

Salve `amostra_avaliacao.csv` com **as mesmas 11 colunas da amostra anterior**:

`description_id`, `accession`, `organism`, `sequence`, `entry_version`, `property_type`, `text_original`, `text_normalized`, `evidences`, `source_file` e `source_path`.

Copie os registros do corpus sem reescrever os textos. Confira que há 100 identificadores, 100 grupos e 100 proteínas diferentes, sem grupo compartilhado com o desenvolvimento.

Preserve essa seleção no histórico antes de começar a anotação. Não troque uma descrição porque ela é difícil, ambígua ou não contém a categoria que esperávamos. Se houver menos de 100 grupos elegíveis, registre o número disponível e me avise antes de mudar o critério.

**A população avaliada será a de grupos textuais que não participaram do desenvolvimento.** Como sorteamos grupos e usamos um representante de cada um, essa amostra não estima diretamente o desempenho sobre todas as linhas do corpus original.

## 4. Anote sem consultar as previsões

Leia as 100 descrições com o guia de anotação 1.1. Nesta primeira leitura, use somente o texto do UniProt. Ainda não execute o classificador nesses registros, não consulte artigos para resolver ambiguidades e não peça a uma ferramenta de inteligência artificial que classifique os exemplos.

Mantenha as categorias existentes:

| Categoria | O que identificar |
| --- | --- |
| `temperatura_otima` | Um ótimo ou máximo de atividade apresentado para uma temperatura ou faixa. |
| `atividade_em_temperatura` | Atividade, ausência de atividade ou sua variação em determinadas temperaturas. |
| `estabilidade_termica` | Estabilidade, instabilidade, mudança estrutural ou manutenção/perda de função associada à exposição térmica. |
| `condicao_experimental` | Uma afirmação própria sobre o procedimento, sem resultado de propriedade nessa afirmação. |
| `outra_informacao` | Informação compreensível fora das categorias anteriores. |
| `indefinida` | Afirmação que ainda não permite uma decisão; deve ficar `pendente`. |

Uma descrição pode receber várias anotações. A unidade continua sendo a **afirmação**, não obrigatoriamente a frase inteira. Duas afirmações na mesma frase podem ter categorias diferentes.

Salve a primeira versão em `anotacoes_iniciais.csv`, com as seis colunas já utilizadas:

`annotation_id`, `description_id`, `tipo_informacao`, `trecho_evidencia`, `status` e `observacao`.

Use `anotado` nos casos definidos e `pendente` nas dúvidas. Se houver uma categoria provisória, registre por que ela ainda precisa ser confirmada. Sua própria releitura não transforma uma anotação em `revisado`.

Preserve trechos literais e contínuos, incluindo contexto quando necessário. Ao concluir, confira identificadores, categorias, cobertura das 100 descrições e correspondência dos trechos com os originais.

Alguns cuidados continuam importantes:

- Incubar uma reação e medir substrato convertido não é o mesmo que medir a atividade que resta após exposição ao calor.
- A palavra “activity” dentro de um resultado de ótimo ou estabilidade não exige outra anotação da mesma afirmação.
- “Thermophilic” pode qualificar o organismo de origem; isso não basta para atribuir uma propriedade à proteína.
- Condições que acompanham um resultado permanecem com ele. Uma afirmação independente somente sobre pH (potencial hidrogeniônico) recebe `outra_informacao`.

Depois dessa primeira anotação, preserve o arquivo. As decisões posteriores serão registradas em uma cópia chamada `anotacoes_temperatura.csv`.

## 5. Prepare a segunda anotação

Das 100 descrições novas, sorteie **30**, sem reposição, usando a **semente 1043**, com a lista previamente ordenada por `description_id`. Essa seleção não deve depender das categorias ou das dúvidas encontradas.

Salve `revisao/amostra_revisao.csv`, com as 11 colunas da amostra. Prepare também uma tabela vazia com as seis colunas de anotação. A segunda pessoa receberá esses arquivos e o guia 1.1, **sem suas anotações, suas observações ou previsões do programa**.

Eu organizarei essa segunda anotação, pessoalmente ou com outra pessoa. Não é necessário que você procure um revisor. A primeira leitura do revisor também será baseada apenas no texto, com dúvidas marcadas como pendentes.

Quando terminar as 100 anotações iniciais, envie o link da entrega intermediária com a amostra, o registro do sorteio e o material para revisão. Informe separadamente quais dúvidas precisam de orientação. Se uma dúvida estiver entre as 30 descrições da segunda anotação, vamos discuti-la depois da leitura independente do revisor.

Enquanto aguarda, você pode preparar a geração da referência, os cálculos e as verificações usando os dados antigos da etapa 3. A execução nas descrições novas ficará para depois do fechamento da referência.

### Compare as duas leituras antes de discutir divergências

Guarde a resposta original em `revisao/anotacoes_revisor.csv`. Não substitua essa tabela pela versão de consenso.

Reúna as categorias por descrição de cada anotador e crie `revisao/concordancia.csv`, com as colunas:

`description_id`, `categorias_aluno`, `categorias_revisor`, `resultado` e `observacao`.

Use listas sem repetições, em ordem alfabética e separadas por ponto e vírgula. Os limites dos trechos podem ser diferentes; aqui vamos comparar as categorias presentes na descrição.

- `coincide`: os conjuntos de categorias são iguais e nenhuma das duas leituras tem pendências.
- `diverge`: os conjuntos são diferentes e nenhuma das duas leituras tem pendências.
- `pendente`: pelo menos uma das leituras contém uma dúvida que possa alterar as categorias.

Mantenha as 30 descrições nessa tabela. No README, apresente os três totais e a proporção de coincidência entre as descrições sem pendência. Se nenhuma puder ser comparada, registre `nao_calculavel`.

Essa comparação descreve a concordância inicial nesse subconjunto. Ela não mede o desempenho do classificador nem valida automaticamente as outras 70 descrições.

## 6. Consolide a referência antes da execução

Vamos discutir as divergências e as dúvidas usando o guia e o texto completo. Se for necessário consultar um artigo, registre o que ele esclareceu. A resposta do classificador não participa dessa decisão.

Incorpore as decisões em `anotacoes_temperatura.csv`, preservando as versões iniciais. Use `revisado` nas anotações efetivamente conferidas por outra pessoa ou decididas comigo. As demais continuam `anotado`, e dúvidas não resolvidas continuam `pendente`.

Crie `decisoes_descricoes.csv`, com uma linha para cada uma das 100 descrições:

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador original. |
| `uso_na_comparacao` | `incluir`, `pendente` ou `fonte_externa`. |
| `motivo` | Justificativa de pendência, uso de artigo ou decisão que precise ser registrada. |
| `fonte` | Endereço do artigo quando a informação externa foi necessária; vazio nos demais casos. |
| `responsavel` | Nome de quem estabeleceu a decisão; se foi conjunta, registre os nomes. |

Use os mesmos critérios da etapa 3:

- **`incluir`:** todas as afirmações relevantes foram classificadas com base no texto.
- **`pendente`:** ainda há uma dúvida capaz de alterar as categorias da descrição.
- **`fonte_externa`:** a classificação foi esclarecida, mas alguma decisão exigiu informação ausente da descrição.

Se houver pendência e fonte externa, use `pendente` e registre ambos os motivos. Uma única afirmação nessas condições deixa a descrição inteira fora dos cálculos principais. Ela permanece nos arquivos e receberá previsões. Não sorteie substitutas para completar 100 casos comparáveis.

O registro de fontes externas deve vir dessa tabela. **Não reutilize a lista fixa dos três acessos da etapa 3 como critério para os textos novos.** Ter apenas consultado um artigo não obriga a excluir a descrição; a exclusão ocorre quando a informação externa foi necessária para decidir.

Gere `referencia_descricoes.csv` com as mesmas quatro colunas anteriores: `description_id`, `categorias_referencia`, `uso_na_comparacao` e `observacao`. As categorias serão a união das anotações `anotado` ou `revisado`, sem repetições, em ordem alfabética e separadas por ponto e vírgula. A situação e sua explicação virão da tabela de decisões.

Confira que toda anotação pendente implica uma descrição pendente. Preserve a referência e as anotações em um commit identificado como **referência anterior à execução do classificador**. Dúvidas não resolvidas podem permanecer registradas; não precisamos forçar decisões para iniciar os cálculos.

## 7. Execute a versão preservada do classificador

Agora aplique a versão 2 da etapa 3 às 100 descrições de `amostra_avaliacao.csv`. A decisão automática continua dependendo somente do `text_original`.

Salve `predicoes_temperatura.csv` na pasta nova, com as mesmas colunas:

`description_id`, `tipo_informacao`, `trecho_evidencia`, `regra_id`, `situacao_metodo` e `observacao`.

Mantenha as situações:

- `com_sugestoes`: pelo menos uma categoria, sem dúvida sinalizada pelo método.
- `parcial`: alguma categoria e também uma dúvida sinalizada.
- `sem_decisao`: nenhuma categoria sugerida.

Todas as 100 descrições devem aparecer, inclusive as que ficaram fora da comparação humana. Nas linhas sem categoria, registre o motivo; a regra e o trecho podem identificar a passagem que gerou a dúvida. Repita a mesma situação em todas as linhas da descrição.

Preserve a saída original. Não acrescente sugestões manualmente nem altere regras para corrigir um erro observado nesta amostra.

Se houver uma falha de leitura ou gravação, corrija essa parte e registre a alteração. Uma falha de execução não é `sem_decisao`. Se a correção exigir mudar o funcionamento das regras, me envie o caso antes de tratar o resultado como uma avaliação da mesma versão.

## 8. Compare e resuma os resultados

Reaproveite o procedimento da etapa 3, agora com os arquivos da avaliação. A comparação continua sendo **por descrição completa**, usando conjuntos de categorias.

Mantenha as nove colunas de `comparacao_descricoes.csv`:

`description_id`, `categorias_referencia`, `categorias_previstas`, `categorias_corretas`, `categorias_indevidas`, `categorias_omitidas`, `situacao_metodo`, `uso_na_comparacao` e `resultado`.

Uma descrição comparável recebe `coincide` apenas quando os conjuntos são exatamente iguais. Nos demais casos, recebe `diverge`. As situações `pendente` e `fonte_externa` recebem `fora_da_comparacao`, com corretas, indevidas e omitidas vazias.

**Uma saída automática `parcial` ou `sem_decisao` não retira uma descrição comparável da avaliação.** Na ausência de sugestões, as categorias humanas serão omissões.

Em `resumo_classificacao.csv`, mantenha `medida`, `categoria_ou_grupo` e `valor`. Apresente:

1. Total de descrições e textos normalizados distintos.
2. Quantidades incluídas e excluídas, separando pendência e fonte externa.
3. Quantidade de descrições comparáveis em cada situação do método.
4. Quantidade e proporção com coincidência completa.
5. Quantidade e proporção que receberam ao menos uma categoria, incluindo saídas parciais. Essa é a cobertura das sugestões, não a proporção de acertos.
6. Para cada uma das cinco categorias: presença na referência, previsões, corretas, indevidas, omitidas, precisão e revocação.

**Precisão** é o número de sugestões corretas dividido pelo total de sugestões daquela categoria. **Revocação** é o número de sugestões corretas dividido pelo total de descrições comparáveis que têm aquela categoria na referência.

Conte cada par descrição–categoria uma vez, mesmo quando várias regras sustentam a mesma categoria. Use proporções de 0 a 1. Quando o denominador for zero, registre `nao_calculavel`. Categorias ausentes continuam no resumo, inclusive para mostrar eventuais sugestões indevidas.

Os cálculos de desempenho usam somente as descrições `incluir`, com as exclusões sempre visíveis. Se nenhuma for comparável, registre esse resultado e mantenha as métricas como não calculáveis.

Apresente os resultados novos separadamente dos 97/97 da etapa 3. Não some as amostras para produzir uma única taxa de acerto. Também não compare as porcentagens como se os dois conjuntos tivessem a mesma composição.

## 9. Examine os erros sem ajustar as regras

Leia todas as descrições divergentes e todas as saídas `parcial` ou `sem_decisao`. Examine também os casos fora da comparação para entender a origem da ambiguidade, sem contá-los como erros formais do método.

Crie `analise_erros.csv`, com:

`description_id`, `problema`, `trecho_relevante`, `explicacao` e `melhoria_sugerida`.

Use uma linha por problema; uma descrição pode ter mais de um. Exemplos de problemas são falta de contexto, negação, expressão não reconhecida, mistura de afirmações, confusão entre atividade e estabilidade ou dúvida na referência humana. Registre somente o que realmente encontrar.

Se um caso excluído aparecer nessa tabela, identifique-o na explicação como **fora dos cálculos principais**. Se não houver problemas observados, mantenha o cabeçalho e explique isso no README.

Se encontrar um possível erro humano depois de ver a previsão, registre-o e me envie o texto. Preserve a referência anterior. Uma correção deve seguir o guia e ter justificativa própria, sem adotar a saída do programa como prova. Caso seja confirmada, mantenha os resultados com a referência original e com a corrigida, identificando a diferença.

Nesta etapa, as melhorias sugeridas ficarão registradas, sem serem implementadas nas regras. Quando usarmos esses exemplos para ajustar uma versão futura, eles passarão a fazer parte do desenvolvimento dessa versão. Será necessário outro conjunto preservado para avaliá-la.

## 10. Organize a entrega final

Mantenha os arquivos em `avaliacao_temperatura/`, no formato **CSV (Comma-Separated Values, valores separados por vírgulas)** já utilizado no projeto.

| Material | Conteúdo |
| --- | --- |
| `grupos_corpus.csv` | Agrupamento das descrições de temperatura, exclusões e seleção. |
| `amostra_avaliacao.csv` | As 100 descrições novas, nas 11 colunas originais. |
| `anotacoes_iniciais.csv` | Sua primeira anotação, preservada antes da revisão e das previsões. |
| `anotacoes_temperatura.csv` | Anotações consolidadas para a comparação. |
| `decisoes_descricoes.csv` | Uso de cada descrição, justificativas, fontes e responsáveis. |
| `referencia_descricoes.csv` | Categorias humanas reunidas por descrição. |
| `revisao/amostra_revisao.csv` | As 30 descrições destinadas à segunda anotação. |
| `revisao/anotacoes_revisor.csv` | Segunda anotação original, sem substituir pela versão de consenso. |
| `revisao/concordancia.csv` | Comparação das duas leituras antes da discussão. |
| `predicoes_temperatura.csv` | Saídas da versão preservada do classificador. |
| `comparacao_descricoes.csv` | Comparação entre previsões e referência. |
| `resumo_classificacao.csv` | Contagens e métricas. |
| `analise_erros.csv` | Problemas encontrados e melhorias propostas. |
| `README.md` | Entradas, versões, seleção, revisão, comandos, resultados e limitações. |
| `guia_etapa4_avaliacao_independente_temperatura.md` | Este guia. |

No README, registre os comandos para repetir o trabalho e os commits da amostra, da referência anterior às previsões e do classificador. Identifique o anotador, o revisor e quais descrições tiveram segunda anotação. Um registro de versões no Git é suficiente para esta etapa; não é necessário acrescentar um sistema de controle de arquivos.

Antes de entregar, confira:

- A amostra tem os 100 registros preservados do corpus, sem sobreposição de grupos ou proteínas com o desenvolvimento.
- As previsões, a referência e a comparação contêm exatamente esses identificadores.
- A referência e a comparação têm uma linha por descrição.
- Trechos, categorias, situações e identificadores são válidos; cada sugestão tem uma regra existente.
- Pendências e fontes externas foram tratadas antes dos cálculos; ausência de previsão não causou exclusão.
- As métricas correspondem às tabelas e podem ser reproduzidas.
- As anotações iniciais e a segunda leitura foram preservadas.
- As regras continuam sendo as da versão avaliada.

**Não há uma porcentagem mínima de acerto para concluir a etapa.** A entrega estará completa quando a seleção for rastreável, a referência estiver organizada, os resultados puderem ser reproduzidos e os erros estiverem explicados. Se alguma categoria aparecer pouco ou não aparecer, registre isso. Não acrescente exemplos escolhidos depois dos resultados para completar categorias nessa mesma amostra.

## Dúvidas e ferramentas de apoio

Você pode usar **IA (inteligência artificial)** para estudar conceitos, organizar o trabalho, desenvolver código de seleção e cálculo ou revisar a documentação. Verifique as sugestões e registre no README como essas ferramentas ajudaram.

Para preservar a avaliação, faça a classificação humana dos textos novos sem pedir rótulos, trechos anotados ou decisões sobre os casos a uma ferramenta de IA. Ela também não substitui a segunda pessoa na revisão. Os artigos podem ser usados na fase de resolução das dúvidas, com o apoio externo registrado.

Pode me escrever com dúvidas, incluindo o identificador, o texto e o ponto que precisa de orientação. Enquanto um caso estiver pendente, continue os demais. Marcaremos reuniões conforme a necessidade.
