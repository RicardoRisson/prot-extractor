# Guia de trabalho: classificação automática de descrições de temperatura

**Etapa 3 — versão 1.0, de 14/11/2026**

## O que vamos construir

Vamos usar as 100 descrições já anotadas para desenvolver um primeiro método que identifique automaticamente os tipos de informação presentes nos textos. O método será baseado em regras de leitura: ele procurará expressões e seu contexto para sugerir categorias.

Uma descrição pode apresentar, ao mesmo tempo, uma temperatura ótima e um resultado de estabilidade. O programa deverá permitir essas duas classificações e mostrar quais trechos motivaram cada sugestão.

O produto desta etapa será um **classificador simples, acompanhado das regras utilizadas, das previsões e de uma comparação com as anotações humanas**. Essa comparação ajudará a identificar o que o método já consegue fazer e onde ainda erra.

Trabalharemos com duas entregas:

- **Entrega intermediária:** revisão das anotações e primeira versão funcional do método, com as sugestões para as 100 descrições.
- **Entrega final:** método ajustado, comparação com as anotações, resumo dos resultados e relato dos principais erros.

A coleta completa já foi entregue. Agora faremos ajustes localizados na anotação e trabalharemos com a mesma amostra. A ampliação para outros textos e a avaliação em um conjunto independente serão organizadas depois.

## 1. Incorpore a revisão das anotações

Use os arquivos de `anotacao_temperatura/`. Preserve a seleção de `amostra_temperatura.csv`, os textos originais e as seis colunas de `anotacoes_temperatura.csv`.

Antes de alterar a tabela, mantenha a versão entregue identificada no histórico do repositório. A tag `etapa2-entrega` continuará sendo a referência daquela entrega.

Na tabela abaixo, o identificador foi abreviado para **proteína / número da anotação**. Nos arquivos, mantenha o `annotation_id` completo. Leia a descrição inteira antes de aplicar cada orientação.

| Caso | O que fazer |
| --- | --- |
| **Q9WYH1 / a02** | Manter `outra_informacao`. A afirmação trata apenas de **pH (potencial hidrogeniônico)**, embora esteja no campo de temperatura. |
| **Q8U4G1 / a02** | Manter `atividade_em_temperatura`, como informação qualitativa. Neste contexto, “highly thermophilic” se refere à atividade em temperaturas altas; não demonstra, por si só, estabilidade térmica. Preserve o contexto que sustenta essa interpretação. |
| **A0A261GRE4 / a02** e **A1A3T0 / a02** | Manter `atividade_em_temperatura` e registrar que a dúvida foi esclarecida pelos artigos originais [1, 2]. Os resultados se referem à atividade medida nas temperaturas indicadas. |
| **B3A0L4 / a02** | Aplicar o mesmo cuidado dos dois casos anteriores. O artigo sustenta `atividade_em_temperatura` [3], mas a expressão “retains activity”, isoladamente, não esclarece o procedimento. Registrar o apoio externo. |
| **C0HK20 / a03** e **C0HK21 / a03** | Alterar para `estabilidade_termica`. A queda de atividade continua o contexto de incubação da frase anterior. Ampliar o trecho para incluir essa frase. |
| **A0A482D308 / a02** | Recuperar a indicação de clivagem de **DNA (ácido desoxirribonucleico)** de dupla fita. O trecho da primeira entrega preservava esse contexto. |
| **O25613 / a02** | Incluir a frase anterior, porque “above this value” depende do valor de aproximadamente 35 °C. |
| **O27276 / a02** | Ampliar o trecho para identificar que o intervalo se refere à atividade de DNA polimerase. |
| **Q97ZZ8 / a02 e a05** | Incluir o contexto que identifica a atividade de girase reversa, em a02, e a resolução de junções de Holliday, em a05. |
| **C0QRQ2 / a03** | Conferir a interpretação junto à frase anterior, que descreve a variação da atividade com a temperatura. Manter `atividade_em_temperatura` e ampliar o trecho para preservar esse contexto. Se ainda houver dúvida, registrá-la. |

Os trechos ampliados devem continuar sendo cópias literais e contínuas do texto original. Duas anotações podem compartilhar texto quando isso for necessário para preservar o contexto.

Acrescente estes esclarecimentos ao guia de anotação, identificando a nova versão como **1.1**, com a data da atualização:

- Uma afirmação independente somente sobre pH recebe `outra_informacao`, mesmo dentro de uma descrição que também trata de temperatura. Um valor de pH que acompanha um resultado térmico permanece no trecho desse resultado.
- “Thermophilic” precisa ser interpretado no contexto. Quando qualifica apenas o organismo de origem, não deve ser transferido automaticamente à proteína.
- A frase anterior pode informar a atividade, a temperatura ou a incubação a que uma afirmação se refere.
- Uma decisão esclarecida por artigo deve ter esse apoio registrado, sem acrescentar ao trecho informações ausentes do UniProt.
- `condicao_experimental` continua reservada a afirmações próprias sobre procedimentos. Condições que acompanham um resultado permanecem junto dele.

Registre no README da anotação as mudanças, as justificativas e os responsáveis. O status `revisado` mantém o significado do guia anterior: exige uma conferência por outra pessoa ou uma decisão confirmada comigo. Sua própria releitura não equivale a essa revisão.

Procure casos semelhantes aos corrigidos, atualize o resumo e repita as verificações existentes. Dúvidas que persistirem podem permanecer como `pendente`; continue o restante do trabalho.

**Ao concluir este passo:** a amostra será a mesma, com anotações atualizadas, regras consistentes e decisões registradas.

## 2. Prepare a referência por descrição

As anotações humanas têm uma linha por afirmação. Nesta etapa, a comparação automática será feita **por descrição completa**, considerando todas as categorias presentes nela.

Crie `referencia_descricoes.csv`, com uma linha para cada uma das 100 descrições. O formato **CSV (Comma-Separated Values, valores separados por vírgulas)** é o mesmo utilizado nas etapas anteriores.

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador da descrição, sem alterações. |
| `categorias_referencia` | Categorias das anotações com status `anotado` ou `revisado`, sem repetir a mesma categoria. |
| `uso_na_comparacao` | `incluir`, `pendente` ou `fonte_externa`, conforme as regras abaixo. |
| `observacao` | Motivo de exclusão da comparação principal ou esclarecimento necessário. |

Quando houver várias categorias na mesma célula, separe-as por ponto e vírgula, em ordem alfabética. Uma descrição com duas afirmações de estabilidade terá `estabilidade_termica` apenas uma vez nessa lista.

Defina `uso_na_comparacao` assim:

- **`incluir`:** todas as afirmações relevantes têm classificação definida com base na descrição.
- **`pendente`:** existe alguma dúvida que ainda possa alterar as categorias presentes.
- **`fonte_externa`:** a classificação foi esclarecida, mas alguma decisão dependeu de informação que só aparece no artigo original.

As descrições de **A0A261GRE4, A1A3T0 e B3A0L4** devem receber `fonte_externa` após a confirmação das decisões do passo 1. Enquanto uma decisão estiver pendente, use `pendente`. Se os dois motivos ocorrerem na mesma descrição, use `pendente` e explique ambos na observação.

Apenas ter consultado um artigo não obriga a usar `fonte_externa`: esse marcador se aplica quando a informação externa foi necessária para resolver o sentido. Registre o motivo para que outra pessoa consiga conferir a decisão.

Para simplificar esta primeira comparação, **uma única afirmação pendente ou dependente de fonte externa deixa a descrição inteira fora dos cálculos principais**. Ela continua nos arquivos e recebe sugestões do método normalmente. Assim, uma referência incompleta não será tratada como se todas as categorias já fossem conhecidas.

A tabela é uma referência de desenvolvimento. A presença de `anotado` não significa que houve revisão humana independente de todas as linhas.

**Ao concluir este passo:** as categorias humanas estarão reunidas por descrição, e estará claro quais textos podem entrar na comparação principal.

## 3. Defina o que o método poderá sugerir

O classificador receberá o `text_original` completo e poderá sugerir:

- `temperatura_otima`
- `atividade_em_temperatura`
- `estabilidade_termica`
- `condicao_experimental`
- `outra_informacao`

Uma descrição pode receber mais de uma categoria. Isso é chamado de **classificação multirrótulo**.

A categoria humana `indefinida` continuará na tabela de anotações quando necessária. No programa, a falta de uma decisão será registrada como uma situação do método, explicada no passo 5. Um texto pode ser claro para uma pessoa e ainda não ser reconhecido pelas regras; por isso, “o programa não decidiu” não significa automaticamente “o texto é indefinido”.

O identificador servirá para ligar a saída à descrição. As decisões automáticas devem depender do texto, sem consultar as categorias humanas, as observações de revisão, a sequência da proteína ou os artigos citados. Você poderá consultar as anotações para desenvolver e avaliar as regras, mas o classificador deve executar sozinho sobre o texto de entrada.

**Ao concluir este passo:** o programa terá uma entrada e uma tarefa definidas, com possibilidade de sugerir várias categorias e registrar incerteza.

## 4. Escreva um primeiro conjunto de regras

Antes de implementar, crie `regras.md` com um catálogo curto das regras. Dê um identificador a cada uma, como `R01` e `R02`, e registre:

- A categoria sugerida.
- O padrão ou a relação entre expressões que será procurada.
- O contexto necessário.
- As situações em que a regra não deve ser aplicada.
- Um exemplo.

Comece pelos casos claros das 100 descrições. Expressões regulares podem ajudar: são padrões de busca capazes de reconhecer variações de escrita. A implementação pode usar Python e suas ferramentas básicas, sem treinamento de um modelo de aprendizado de máquina nesta etapa.

Estas são orientações para construir as regras, não uma lista pronta de palavras-chave:

| Tipo de informação | O que a regra precisa reconhecer |
| --- | --- |
| Temperatura ótima | A temperatura ou faixa é apresentada como ótimo ou máximo de atividade da proteína. Uma frase dizendo que o ótimo não foi determinado não informa um resultado de ótimo. |
| Atividade em temperatura | A afirmação descreve atividade, ausência de atividade ou variação da atividade em determinadas temperaturas. |
| Estabilidade térmica | Há uma afirmação de estabilidade, termolabilidade, desnaturação ou manutenção/perda de função após exposição térmica. Observações qualitativas também contam. |
| Condição experimental | Há uma afirmação independente sobre o procedimento, sem um resultado de propriedade naquela afirmação. |
| Outra informação | Há conteúdo compreensível fora das categorias anteriores, como uma afirmação somente sobre pH ou sobre crescimento do organismo. |

### Cuidados para não criar classificações indevidas

Uma afirmação de atividade ótima normalmente contém a palavra “activity”. Isso não exige uma segunda categoria de atividade. Da mesma forma, uma afirmação de estabilidade pode conter atividade residual, tempo e temperatura de incubação sem gerar três categorias diferentes.

Aplique essa distinção **à afirmação**, não à descrição inteira. Um resultado de estabilidade em uma frase não impede que outra frase da mesma descrição apresente atividade em temperatura.

Considere também:

- “Incubation” pode descrever tanto uma reação durante o ensaio quanto uma exposição anterior. A palavra sozinha não determina estabilidade.
- “Retains activity” sem contexto suficiente deve gerar uma sinalização de dúvida, não uma classificação forçada.
- “Not thermostable” ainda é uma afirmação sobre estabilidade, com resultado negativo.
- “Optimum temperature was not determined” deve receber `outra_informacao`, conforme o guia de anotação.
- A temperatura ótima de crescimento do organismo não é a temperatura ótima de atividade da proteína.
- Uma regra não deve reconhecer um caso apenas pelo identificador da proteína, por uma frase inteira memorizada ou por um valor numérico específico daquele exemplo.

Por exemplo, esta descrição **fictícia** contém duas categorias:

> Optimum temperature is 50 degrees Celsius. Retains 80% activity after incubation for 30 minutes at 60 degrees Celsius.

A primeira afirmação sustenta `temperatura_otima`; a segunda sustenta `estabilidade_termica`. As condições da segunda frase permanecem associadas ao resultado.

**Ao concluir este passo:** o catálogo explicará as decisões que o programa tentará reproduzir e as situações em que deverá ter cautela.

## 5. Implemente e registre as sugestões

Organize o processamento nesta sequência:

1. Ler as 100 descrições da amostra.
2. Examinar as afirmações de cada descrição, mantendo acesso às frases vizinhas.
3. Aplicar as regras e reunir as categorias sugeridas.
4. Copiar os trechos que motivaram as sugestões.
5. Registrar dúvidas reconhecidas pelo método.
6. Gravar os resultados em um arquivo separado das anotações humanas.

Pode começar com regras simples e melhorar aos poucos. Se separar frases, confira as divisões: um ponto em um número decimal, como 61.5, não encerra uma frase. O contexto da descrição completa deve continuar disponível.

Você pode desconsiderar diferenças entre maiúsculas e minúsculas durante a busca. Entretanto, o trecho gravado na saída deve ser uma cópia literal e contínua do `text_original`. Quando necessário, inclua a frase anterior ou a descrição inteira. Nesta etapa, não será exigido que o programa reproduza exatamente os limites dos trechos selecionados à mão.

Salve `predicoes_temperatura.csv` com estas colunas:

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador da descrição. |
| `tipo_informacao` | Categoria sugerida; vazia quando não houver sugestão. |
| `trecho_evidencia` | Trecho original que motivou a sugestão. |
| `regra_id` | Regra responsável, conforme o catálogo. |
| `situacao_metodo` | `com_sugestoes`, `parcial` ou `sem_decisao`. |
| `observacao` | Explicação de uma dúvida ou da ausência de sugestão. |

Use uma linha por sugestão, identificada por descrição, categoria, regra e trecho. Remova apenas repetições idênticas dessa combinação. Regras diferentes podem sustentar a mesma categoria; na comparação, ela será contada uma única vez por descrição.

Defina a situação considerando a descrição inteira:

- **`com_sugestoes`:** houve pelo menos uma categoria sugerida, sem uma dúvida sinalizada pelo método. Isso não garante que todas as informações foram reconhecidas.
- **`parcial`:** houve alguma sugestão, mas o método também identificou uma passagem que não conseguiu classificar.
- **`sem_decisao`:** não houve categoria sugerida.

Repita a mesma situação em todas as linhas de uma descrição. Quando não houver sugestão, grave uma linha com categoria, trecho e regra vazios, explicando o motivo. Assim, nenhuma das 100 descrições desaparece.

Se houver erro de execução, corrija-o antes de entregar os resultados. Uma falha do programa não deve ser apresentada como uma decisão científica de abstenção.

Preserve a primeira versão funcional das regras e das saídas no histórico. **Esta é a entrega intermediária.** Envie também a referência por descrição e as anotações atualizadas. Pode continuar a comparação enquanto discutimos os casos que precisarem de orientação.

**Ao concluir este passo:** as 100 descrições terão uma saída rastreável, inclusive quando o programa não conseguir decidir.

## 6. Compare as categorias por descrição

Crie `comparacao_descricoes.csv`, com uma linha para cada descrição. Reúna as categorias previstas sem repetir a mesma categoria, mesmo que várias regras a tenham sugerido.

Use estas colunas:

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador da descrição. |
| `categorias_referencia` | Lista da referência humana. |
| `categorias_previstas` | Lista das categorias sugeridas pelo método. |
| `categorias_corretas` | Categorias presentes nas duas listas. |
| `categorias_indevidas` | Categorias sugeridas que não estão na referência. |
| `categorias_omitidas` | Categorias da referência que o método não sugeriu. |
| `situacao_metodo` | Situação registrada nas previsões. |
| `uso_na_comparacao` | Situação registrada na referência. |
| `resultado` | `coincide`, `diverge` ou `fora_da_comparacao`. |

Mantenha as listas em ordem alfabética e separadas por ponto e vírgula. Use uma célula vazia quando uma lista não tiver elementos.

Exemplo **fictício**:

- Referência: `estabilidade_termica;temperatura_otima`.
- Previsão: `atividade_em_temperatura;temperatura_otima`.
- Correta: `temperatura_otima`.
- Indevida: `atividade_em_temperatura`.
- Omitida: `estabilidade_termica`.
- Resultado: `diverge`.

Nas descrições com `uso_na_comparacao = incluir`, marque `coincide` somente quando as duas listas forem exatamente iguais. Nos demais casos comparáveis, marque `diverge`.

Nas descrições pendentes ou dependentes de fonte externa, use `fora_da_comparacao`. Preserve referência e previsões, mas deixe corretas, indevidas e omitidas vazias: essas três listas não serão calculadas nessas linhas.

Uma descrição comparável com `sem_decisao` continua na avaliação. Sua previsão é vazia e as categorias de referência são omitidas. Em uma saída `parcial`, compare normalmente as categorias que foram sugeridas. Não retire os casos difíceis dos cálculos para melhorar o resultado.

**Ao concluir este passo:** será possível localizar cada acerto, sugestão indevida e omissão, sem confundir uma referência incompleta com um erro do método.

## 7. Faça um resumo dos resultados

Prepare `resumo_classificacao.csv`, com as colunas `medida`, `categoria_ou_grupo` e `valor`. Use `total` na segunda coluna para medidas gerais.

Apresente:

1. Número total de descrições e número de textos normalizados distintos.
2. Quantidade incluída na comparação e quantidades separadas por pendência ou fonte externa.
3. Quantidade de descrições comparáveis em cada situação do método.
4. Quantidade e proporção de descrições comparáveis com categorias exatamente iguais às da referência.
5. Quantidade e proporção de descrições comparáveis que receberam pelo menos uma categoria, incluindo as saídas parciais.
6. Para cada uma das cinco categorias: número de descrições na referência, número de previsões, corretas, indevidas e omitidas.

O item 5 informa a **cobertura das sugestões**: em quantos textos o programa conseguiu propor alguma categoria. Cobertura não significa acerto nem reconhecimento de todas as afirmações.

Calcule também, por categoria:

- **Precisão:** sugestões corretas divididas pelo total de sugestões daquela categoria. Responde: “Das vezes em que o programa propôs essa categoria, quantas estavam corretas?”
- **Revocação:** sugestões corretas divididas pelo total de descrições comparáveis que tinham aquela categoria na referência. Responde: “Dos casos que deveria reconhecer, quantos encontrou?”

Conte cada par descrição–categoria apenas uma vez. Uma categoria sugerida por três regras na mesma descrição continua sendo uma previsão.

Use proporções de 0 a 1 no arquivo e indique essa convenção no README. Se o denominador for zero, registre `nao_calculavel`, sem substituir por zero ou por um resultado perfeito. Quando uma categoria não aparecer na referência, ainda é possível contar sugestões indevidas, mas não estimar sua revocação.

Todos esses cálculos, exceto os totais iniciais e as exclusões, usarão somente as descrições com `uso_na_comparacao = incluir`. As saídas `sem_decisao` permanecem nesse denominador. Se nenhuma descrição for comparável, registre isso e não calcule proporções.

**Ao concluir este passo:** o resumo mostrará tanto a qualidade das sugestões quanto o que o método deixou de reconhecer.

## 8. Examine os erros e faça uma rodada de ajustes

Leia as descrições em que houve divergência e confira as regras responsáveis. Comece pelos erros que se repetem, porque uma mesma correção pode resolver vários casos.

Alguns motivos possíveis são:

- Uma expressão foi interpretada sem o contexto da frase anterior.
- Uma negação ou uma afirmação de ausência de resultado foi ignorada.
- A mesma afirmação gerou categorias que deveriam ser alternativas.
- Uma forma diferente de escrever a informação não foi reconhecida.
- Uma regra aplicada à descrição inteira misturou afirmações distintas.
- O texto permaneceu ambíguo ou a própria anotação precisava de revisão.

Esses são exemplos para organizar a análise. Registre os problemas que realmente aparecerem, sem procurar um caso para preencher cada tipo.

Faça uma rodada de ajustes no catálogo e no código e repita a execução. Preserve os resultados anteriores para mostrar o que mudou. Uma regra nova deve expressar um critério aplicável a textos semelhantes, sem memorizar a resposta de uma proteína específica.

Se suspeitar de erro na anotação humana, registre o caso antes de alterá-la. Confirme a interpretação pelo protocolo e, quando necessário, comigo. Se a referência mudar, compare as versões do método usando a mesma referência atualizada.

No README, escreva um relato curto contendo:

- Principais tipos de erro encontrados.
- Exemplos com identificador, texto e motivo da divergência.
- Regras alteradas e efeito observado.
- Dificuldades que permaneceram.

Esses resultados são uma **avaliação durante o desenvolvimento**: as mesmas 100 descrições orientaram os ajustes. Eles não medem o desempenho em textos novos. As repetições da amostra também devem ser informadas.

**Ao concluir este passo:** teremos uma versão melhor documentada do método e uma lista de dificuldades que orientará os próximos experimentos.

## 9. Confira a entrega e registre como repeti-la

Antes de enviar, confira:

- As previsões e a comparação representam exatamente os 100 identificadores da amostra.
- A referência e a comparação têm uma única linha por descrição.
- As categorias e situações usam apenas os nomes definidos neste guia.
- Cada sugestão tem uma regra identificada e um trecho encontrado literalmente no texto original.
- As descrições sem sugestão estão presentes e têm o motivo registrado.
- A situação do método é consistente entre as linhas de uma mesma descrição.
- As listas da comparação correspondem às previsões e à referência utilizada.
- Os totais e as métricas correspondem à versão final dos arquivos.
- Uma nova execução sobre os mesmos arquivos, com as mesmas regras, reproduz os resultados.

As verificações estruturais podem ser automatizadas. A análise dos erros continua necessária para avaliar se as regras interpretam os textos como pretendido.

No README, registre os arquivos de entrada, a versão das anotações, a versão das regras, o ambiente necessário e os comandos para executar a classificação, a comparação e o resumo. O código pode continuar na pasta `codigo/` do repositório.

A entrada deste trabalho permanece limitada às 100 descrições. A aplicação ao restante do corpus será feita depois de organizarmos a separação entre desenvolvimento e avaliação, considerando proteínas e textos repetidos ou muito semelhantes.

**Ao concluir este passo:** outra pessoa conseguirá repetir a execução e entender de onde vieram os resultados.

## 10. Como deve ficar a entrega final

Mantenha os arquivos novos em uma pasta própria, por exemplo `classificacao_temperatura/`.

| Material | Conteúdo esperado |
| --- | --- |
| `referencia_descricoes.csv` | As 100 descrições com suas categorias humanas e indicação de uso na comparação. |
| `regras.md` | Catálogo das regras, seus identificadores, critérios, exceções e exemplos. |
| `predicoes_temperatura.csv` | Sugestões automáticas, trechos, regras aplicadas e situações do método. |
| `comparacao_descricoes.csv` | Uma linha por descrição, com acertos, sugestões indevidas, omissões ou indicação de que está fora da comparação. |
| `resumo_classificacao.csv` | Contagens, cobertura, coincidência completa, precisão e revocação. |
| `README.md` | Procedimento, versões, comandos, decisões, análise dos erros e limitações. |
| `guia_etapa3_classificacao_automatica_temperatura.md` | Este guia, com a versão utilizada. |

As anotações revisadas e o guia de anotação atualizado permanecem em `anotacao_temperatura/`, com referência clara no README da etapa 3. Preserve no histórico a primeira versão funcional e a versão final do método.

### Quando esta etapa estará concluída?

- A revisão das anotações foi incorporada e as dúvidas restantes estão identificadas.
- O programa executa sobre as 100 descrições e registra todas as saídas.
- As regras e os trechos permitem entender as sugestões.
- A comparação trata corretamente pendências, apoio externo e ausência de decisão.
- O resumo e a análise dos erros correspondem aos arquivos entregues.
- A execução pode ser repetida com as instruções do README.

Não há uma porcentagem mínima de acerto exigida para concluir esta etapa. Um resultado baixo, quando corretamente medido e explicado, também ajuda a decidir como o método deve evoluir.

Depois desta entrega, organizaremos a ampliação da anotação, a revisão independente e a avaliação em textos que não tenham sido usados para ajustar as regras.

## Dúvidas e ferramentas de apoio

Você pode usar **IA (inteligência artificial)** para estudar conceitos, discutir formas de implementar as regras, revisar código e conferir cálculos. Procure entender e verificar as sugestões antes de incorporá-las.

O classificador desta etapa deve executar regras explícitas e reproduzíveis. Uma resposta de IA não deve substituir a saída do programa nem ser usada para preencher automaticamente a referência humana.

Registre no README como essas ferramentas ajudaram no trabalho. Se influenciarem alguma decisão de anotação, identifique os casos. A revisão das categorias continua seguindo os critérios do guia anterior.

Pode me enviar dúvidas por e-mail, incluindo o identificador, o texto e a decisão que precisa de orientação. Marcaremos reuniões conforme a necessidade. Enquanto uma dúvida estiver pendente, siga com as partes que já estiverem claras.

## Fontes para conferir os casos do passo 1

Estas referências permitem localizar os experimentos que esclarecem os casos indicados. Não é necessário ler todos os artigos integralmente para executar a etapa.

1. **A0A261GRE4:** *Characterization of two bacterial tyrosinases from the halophilic bacterium Hahella sp. CCB MM4 relevant for phenolic compounds oxidation in wetlands* (2024). Ver o perfil de atividade da Figura 6 e os experimentos de estabilidade apresentados separadamente. [Artigo](https://doi.org/10.1002/2211-5463.13906).
2. **A1A3T0:** Mulualem e colaboradores (2021). *Metagenomic identification, purification and characterisation of the Bifidobacterium adolescentis BgaC β-galactosidase*. Ver a Figura 3b e a distinção, nos métodos, entre atividade e pré-incubação para avaliar estabilidade. [Artigo](https://doi.org/10.1007/s00253-020-11084-y).
3. **B3A0L4:** Zou e colaboradores (2012). *Purification and characterization of a novel laccase from the edible mushroom Hericium coralloides*. Ver o ensaio de atividade em diferentes temperaturas na Figura 4. [Artigo](https://doi.org/10.1007/s12275-012-1372-6).

