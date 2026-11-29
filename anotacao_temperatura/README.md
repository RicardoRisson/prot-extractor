# Etapa 2: anotação de descrições de temperatura

## Fonte

| | |
| --- | --- |
| Arquivo de origem | `resultados_json/corpus.jsonl` |
| Versão do corpus usada | tag `etapa1`, na branch `corpus` (commit `9e2ac44`) |
| Branch desta etapa | `etapa2` |
| Versão entregue | tag `etapa2-entrega` |
| Versão do UniProt | 2026_03 |
| Descrições no corpus | 8987 (3284 de temperatura) |
| Anotador | Ricardo Risson Machado |
| Guia | `guia_anotacao_temperatura_etapa2.md`, versão 1.1, de 29/11/2026 (a versão 1.0, de 29/10/2026, foi usada na entrega da etapa 2) |

O `corpus.jsonl` não foi alterado nesta etapa: o arquivo na branch `etapa2` é idêntico ao da tag `etapa1`.

## Sorteio

As descrições com `property_type` igual a `temperature_dependence` foram ordenadas por `description_id`, e 100 foram sorteadas sem reposição com semente 42, pelo `codigo/sortear_temperatura.py` (Python 3.14.8). A lista sorteada, reordenada por `description_id`, está em `amostra_temperatura.csv` e é a referência definitiva da seleção.

## Como reproduzir

```bash
cd codigo
python sortear_temperatura.py   # não refaz o sorteio se a amostra existir
python verificar_anotacao.py    # verificações do passo 8 do guia
python resumo_anotacao.py       # gera resumo_anotacao.csv
```

## Resultados

As 100 descrições sorteadas vêm de 100 proteínas diferentes e têm 77 textos diferentes: 34 descrições repetem o texto de outra. Elas geraram 158 anotações, sendo 145 `anotado` e 13 `revisado`, sem pendências.

Entre as anotações, 82 são de `temperatura_otima` (em 80 descrições), 44 de `estabilidade_termica` (em 30), 31 de `atividade_em_temperatura` (em 24) e 1 de `outra_informacao`. As categorias `condicao_experimental` e `indefinida` não apareceram. 33 descrições têm mais de uma categoria. As contagens completas estão em `resumo_anotacao.csv`.

## Principais decisões

- Cada frase com uma afirmação diferente virou uma anotação, mesmo quando a categoria se repete. Intervalos e comparações dentro da mesma afirmação ficaram numa anotação só.
- Condições que fazem parte de um resultado (tempo, substrato, pH, "in vitro", complexo isolado) ficaram dentro do trecho, sem anotação própria de `condicao_experimental`.
- Atividade medida numa temperatura ou faixa foi anotada como `atividade_em_temperatura`. Atividade depois de incubação, aquecimento ou pré-incubação, meia-vida, Tm, agregação e termos como "thermostable" e "heat-labile" foram anotados como `estabilidade_termica`.
- Frases com "retains" ou "maintains activity" sem indicação de exposição prévia ao calor ficaram pendentes na entrega da etapa 2. Depois, o orientador decidiu, com base nos artigos originais, que elas se referem à atividade medida nessas temperaturas.
- Quando uma frase traz um ótimo e uma faixa de atividade, as duas informações ficam em anotações separadas. O trecho da atividade inclui o começo da frase quando ele é necessário para saber a que atividade se refere.
- Citações (PubMed) ficaram fora dos trechos quando estavam nas pontas.
- Uma frase somente sobre pH, dentro de uma descrição de temperatura (Q9WYH1), foi anotada como `outra_informacao`.

## Limitações

- As contagens descrevem só esta amostra de 100 descrições, não representam a distribuição das propriedades no UniProt nem na natureza.
- Só 13 anotações têm status `revisado`. As demais não passaram por revisão de outra pessoa.
- 34 descrições repetem o texto de outra (por exemplo, "Optimum temperature is 50 degrees Celsius." aparece 6 vezes). Isso precisa ser considerado numa futura divisão entre treino e teste.

## Verificações

Resultado do `verificar_anotacao.py` na versão atual, depois da revisão:

- amostra igual ao sorteio refeito com semente 42: ok
- colunas da tabela de anotações: ok
- `annotation_id` únicos: ok
- `description_id` existente na amostra: ok
- `annotation_id` igual ao `description_id` seguido de `:aNN`: ok
- numeração em sequência e na ordem do texto: ok
- toda descrição da amostra com pelo menos uma anotação: ok
- categoria válida: ok
- status válido: ok
- trecho encontrado literalmente no `text_original`: ok
- sem linhas repetidas por engano: ok
- `pendente` e `outra_informacao` com observação: ok
- `indefinida` sempre como `pendente`: ok
- `revisado` registrado no README: ok

Além disso, as 100 descrições foram relidas, comparando cada texto com todas as suas anotações.

## Decisões de revisão

Decisões tomadas pelo orientador (Éderson) no guia da etapa 3, versão 1.0, de 14/11/2026:

| Anotação | Decisão |
| --- | --- |
| Q9WYH1 a02 | Mantida como `outra_informacao`: a afirmação trata somente de pH. |
| Q8U4G1 a02 | Mantida como `atividade_em_temperatura`: "highly thermophilic" se refere à atividade em temperaturas altas. Trecho ampliado para preservar o contexto. |
| A0A261GRE4 a02 | Mantida como `atividade_em_temperatura`. A dúvida foi esclarecida pelo artigo original (doi 10.1002/2211-5463.13906, Figura 6). |
| A1A3T0 a02 | Mantida como `atividade_em_temperatura`. A dúvida foi esclarecida pelo artigo original (doi 10.1007/s00253-020-11084-y, Figura 3b). |
| B3A0L4 a02 | Mantida como `atividade_em_temperatura`, com apoio do artigo original (doi 10.1007/s12275-012-1372-6, Figura 4). |
| C0HK20 a03 e C0HK21 a03 | Alteradas para `estabilidade_termica`: a queda de atividade continua o contexto de incubação da frase anterior. Trechos ampliados para incluir essa frase. |
| A0A482D308 a02 | Trecho ampliado para recuperar a indicação de clivagem de DNA de dupla fita. |
| O25613 a02 | Trecho ampliado para incluir o valor de cerca de 35 °C, ao qual "above this value" se refere. |
| O27276 a02 | Trecho ampliado para identificar que o intervalo se refere à DNA polimerase. |
| Q97ZZ8 a02 e a05 | Trechos ampliados para identificar a girase reversa (a02) e a resolução de junções de Holliday (a05). |
| C0QRQ2 a03 | Mantida como `atividade_em_temperatura`. Trecho ampliado para incluir a frase anterior, que descreve a variação da atividade com a temperatura. |

## Esclarecimentos da versão 1.1

- Uma afirmação independente somente sobre pH recebe `outra_informacao`, mesmo dentro de uma descrição que também trata de temperatura. Um valor de pH que acompanha um resultado térmico permanece no trecho desse resultado.
- "Thermophilic" precisa ser interpretado no contexto, quando qualifica apenas o organismo de origem, não deve ser transferido automaticamente à proteína.
- A frase anterior pode informar a atividade, a temperatura ou a incubação a que uma afirmação se refere.
- Uma decisão esclarecida por artigo deve ter esse apoio registrado, sem acrescentar ao trecho informações ausentes do UniProt.
- `condicao_experimental` continua reservada a afirmações próprias sobre procedimentos. Condições que acompanham um resultado permanecem junto dele.

## Pendências

Nenhuma no momento.