# Corpus de descrições biofísico-químicas de proteínas

![Python](https://img.shields.io/badge/python-3.14.8-blue)
![Dados](https://img.shields.io/badge/dados-UniProt%20Swiss--Prot-orange)
![Licença dos dados](https://img.shields.io/badge/licen%C3%A7a%20dos%20dados-CC%20BY%204.0-green)

Corpus de textos do **UniProt (Swiss-Prot)** que descrevem como a atividade ou a estabilidade de proteínas depende do **pH** e da **temperatura**. Cada descrição é guardada exatamente como aparece na fonte, junto com a proteína, a sequência, as evidências e a posição de onde foi retirada. Isso torna cada linha rastreável até o registro original.

O corpus foi pensado para estudos futuros de processamento de linguagem natural. Na primeira etapa, o trabalho foi coletar, organizar, conferir e descrever os dados. Na segunda, 100 descrições de temperatura receberam anotações sobre o tipo de informação que apresentam, documentadas em [`anotacao_temperatura/README.md`](anotacao_temperatura/README.md). Na terceira, um classificador por regras explícitas passou a sugerir essas categorias e foi comparado com as anotações, como descrito em [`classificacao_temperatura/README.md`](classificacao_temperatura/README.md). Na quarta, a versão final desse classificador é avaliada em 100 descrições novas, que não participaram da construção das regras, em [`avaliacao_temperatura/README.md`](avaliacao_temperatura/README.md). Não há treinamento de modelos nem previsão de propriedades.

| Proteína | Organismo | Categoria | Texto original |
| --- | --- | --- | --- |
| A0A023I7E1 | *Rhizomucor miehei* | `ph_dependence` | Optimum pH is 5.5. |
| A0A023I7E1 | *Rhizomucor miehei* | `temperature_dependence` | Optimum temperature is 50 degrees Celsius. |

<sub>Trecho real, reduzido a 4 das 11 colunas. As duas linhas são duas descrições da mesma proteína.</sub>

---

## Início rápido

```bash
pip install requests matplotlib
cd codigo
python coletar.py        # pergunta "Descrições:": responda um número (ex.: 100) ou max
python organiza_json.py  # cria cópias legíveis em originais_formatados/
python converter.py      # gera as versões em CSV
python verificar.py      # confere o corpus com os arquivos originais
python resumo.py         # gera o resumo e os gráficos
python sortear.py        # pergunta a entrega: amostra ou corpus
python versoes.py        # grava em temp.txt as versões do UniProt, do Python e das bibliotecas
```

Os scripts podem ser rodados de dentro de `codigo/` ou da raiz do projeto, com `python codigo/coletar.py`. Em qualquer caso, os dados ficam na raiz, ao lado de `codigo/`.

- **Um número** baixa só as páginas necessárias e grava `resultados_json/corpus_amostra.jsonl` com essa quantidade de descrições.
- **`max`** percorre todas as páginas da consulta.

Nos dois casos, `resultados_json/corpus.jsonl` guarda todas as descrições extraídas das páginas baixadas até o momento. Depois do `max`, são todas as descrições da consulta.

As páginas já baixadas ficam em `originais/` e são reaproveitadas. Se a conexão cair, basta rodar de novo para continuar de onde parou. As páginas chegam numa linha só, então rode o `organiza_json.py` de novo depois de cada coleta para gerar as cópias legíveis das páginas novas.

Os scripts da etapa 2 rodam da mesma forma:

```bash
cd codigo
python sortear_temperatura.py   # sorteio das 100 descrições de temperatura (já executado; não refaz se a amostra existir)
python verificar_anotacao.py    # confere a tabela de anotações
python resumo_anotacao.py       # gera o resumo das anotações
```

Os da etapa 3:

```bash
cd codigo
python gerar_referencia.py      # reúne as categorias humanas por descrição
python classificar.py           # aplica as regras e grava as sugestões
python comparar.py              # compara as sugestões com a referência e gera o resumo
```

E os da etapa 4, rodados da raiz do projeto:

```bash
python codigo/agrupar.py              # agrupa as descrições de temperatura (grupos_corpus.csv)
python codigo/sortear_avaliacao.py    # sorteia as 100 descrições de avaliação (já executado; não refaz)
python codigo/restaurar_amostra.py    # regrava a amostra a partir do corpus, conferindo o sorteio
python codigo/sortear_revisao.py      # sorteia as 30 descrições da segunda anotação (já executado; não refaz)
python codigo/verificar_avaliacao.py  # confere a anotação inicial
```

## Como funciona

```mermaid
flowchart LR
    A[(API do UniProt)] -->|coletar.py| B["originais/<br/>respostas JSON da API"]
    B -->|organiza_json.py| G["originais_formatados/<br/>cópias legíveis"]
    B -->|coletar.py| C["resultados_json/<br/>corpus, amostra e ocorrências"]
    C -->|converter.py| D["resultados_csv/<br/>mesmos dados em CSV"]
    C -->|verificar.py| E["resultados_txt/<br/>verificacao.txt"]
    C -->|resumo.py| F["resumo.txt, resumo.csv<br/>e graficos.png"]
    C -->|sortear.py| H["resultados_csv/<br/>conferencia.csv"]
    C -->|sortear_temperatura.py| I["anotacao_temperatura/<br/>amostra e anotações de temperatura"]
    I -->|classificar.py| J["classificacao_temperatura/<br/>regras, sugestões e comparação"]
    C -->|agrupar.py| K["avaliacao_temperatura/<br/>grupos, amostra nova e anotações"]
    J -->|versão 2 das regras| K
```

1. O `coletar.py` consulta a API do UniProt, página por página, e salva cada resposta em `originais/` exatamente como chegou.
2. O `organiza_json.py` grava em `originais_formatados/` uma cópia de cada arquivo, com quebras de linha e recuo e com `_formatado` no nome (`originais/pagina_0001.json` gera `originais_formatados/pagina_0001_formatado.json`), para que possa ser lida e conferida. Os arquivos de `originais/` não são alterados, e o script confere que o conteúdo da cópia é idêntico ao recebido da API.
3. A partir dos arquivos originais, o `coletar.py` extrai os textos dos campos **pH Dependence** e **Temperature Dependence**. **Cada elemento textual vira uma linha.** Uma proteína com uma descrição de pH e uma de temperatura gera duas linhas. Um texto com várias frases continua sendo uma linha só.
4. Casos com problema, como registros sem identificador, sem sequência ou com texto inválido, não são descartados em silêncio: vão para `ocorrencias.jsonl`, com o motivo e a decisão tomada.
5. O `converter.py` gera as versões em CSV e relê cada arquivo para confirmar que o conteúdo é idêntico ao JSONL.
6. O `verificar.py` confere cada linha com o registro original: identificador único, campos preenchidos, texto, sequência, organismo, evidências e categoria iguais à fonte. Também confirma que extrair de novo as páginas salvas reproduz o corpus.
7. O `resumo.py` conta registros, descrições, proteínas e organismos, calcula o comprimento mediano dos textos, lista os textos mais repetidos e desenha os gráficos.
8. O `sortear.py` sorteia as descrições da conferência manual, 10 de pH e 10 de temperatura, com **semente 42**. Respondendo `amostra`, o sorteio é feito em `corpus_amostra.jsonl`; respondendo `corpus`, em `corpus.jsonl`. As descrições vão para `resultados_csv/conferencia.csv`, que registra a semente e o arquivo sorteado e traz as colunas `resultado`, `problemas` e `correcao` para preencher à mão. A conferência do corpus é acrescentada ao mesmo arquivo, sem apagar a da amostra.
9. Na etapa 2, o `sortear_temperatura.py` sorteia 100 descrições de temperatura do corpus completo, com **semente 42**, e as grava em `anotacao_temperatura/amostra_temperatura.csv`. As anotações são feitas à mão em `anotacoes_temperatura.csv`; o `verificar_anotacao.py` confere a tabela e o `resumo_anotacao.py` gera as contagens. Os detalhes estão em [`anotacao_temperatura/README.md`](anotacao_temperatura/README.md).
10. Na etapa 3, o `gerar_referencia.py` reúne as categorias humanas de cada descrição, o `classificar.py` aplica as regras descritas em `classificacao_temperatura/regras.md` e o `comparar.py` compara as sugestões com a referência. Na versão 2 das regras, as 97 descrições comparáveis do desenvolvimento coincidiram com a referência. Os detalhes estão em [`classificacao_temperatura/README.md`](classificacao_temperatura/README.md).
11. Na etapa 4, o `agrupar.py` reúne descrições iguais ou muito parecidas e exclui os grupos que tocam as 100 descrições da etapa 2. O `sortear_avaliacao.py` sorteia 100 descrições novas, com **semente 1042**, e o `sortear_revisao.py` separa 30 delas para uma segunda anotação, com **semente 1043**. A anotação inicial é conferida pelo `verificar_avaliacao.py`. As regras do classificador não mudam nesta etapa. Os detalhes estão em [`avaliacao_temperatura/README.md`](avaliacao_temperatura/README.md).

## Estrutura do projeto

O repositório reúne o código e os dados da coleta. As pastas de dados são criadas ao rodar os scripts.

```
prot-extractor/
├── .gitignore
├── README.md
├── relatorio.md                             relatório da etapa 1
├── anotacao_temperatura/                    etapa 2: anotação de descrições de temperatura
│   ├── README.md                            documentação da etapa 2
│   ├── guia_anotacao_temperatura_etapa2.md  guia usado na anotação (versão 1.1)
│   ├── amostra_temperatura.csv              100 descrições de temperatura sorteadas
│   ├── anotacoes_temperatura.csv            uma linha por afirmação anotada
│   └── resumo_anotacao.csv                  contagens das categorias e dos status
├── classificacao_temperatura/               etapa 3: classificação automática de descrições de temperatura
│   ├── README.md                            documentação da etapa 3
│   ├── guia_etapa3_classificacao_automatica_temperatura.md
│   ├── referencia_descricoes.csv            categorias humanas por descrição
│   ├── regras.md                            catálogo das regras do classificador (versão 2)
│   ├── predicoes_temperatura.csv            sugestões do classificador
│   ├── comparacao_descricoes.csv            acertos, indevidas e omitidas por descrição
│   └── resumo_classificacao.csv             cobertura, coincidência, precisão e revocação
├── avaliacao_temperatura/                   etapa 4: avaliação do classificador em descrições novas
│   ├── README.md                            documentação da etapa 4
│   ├── guia_etapa4_avaliacao_independente_temperatura.md
│   ├── grupos_corpus.csv                    agrupamento das descrições de temperatura e seleção
│   ├── amostra_avaliacao.csv                100 descrições novas sorteadas
│   ├── anotacoes_iniciais.csv               primeira anotação, preservada
│   ├── anotacoes_temperatura.csv            anotações consolidadas
│   └── revisao/
│       ├── amostra_revisao.csv              30 descrições da segunda anotação
│       └── anotacoes_revisor.csv            tabela da segunda anotação
├── codigo/
│   ├── coletar.py                           coleta e extração
│   ├── organiza_json.py                     cópias formatadas dos arquivos de originais/
│   ├── converter.py                         conversão para CSV
│   ├── verificar.py                         verificações gerais
│   ├── resumo.py                            resumo e gráficos
│   ├── sortear.py                           sorteio da conferência manual (etapa 1)
│   ├── versoes.py                           versões do UniProt, do Python e das bibliotecas
│   ├── sortear_temperatura.py               sorteio das 100 descrições de temperatura (etapa 2)
│   ├── verificar_anotacao.py                verificações das anotações (etapa 2)
│   ├── resumo_anotacao.py                   resumo das anotações (etapa 2)
│   ├── gerar_referencia.py                  referência por descrição (etapa 3)
│   ├── classificar.py                       classificador por regras (etapa 3)
│   ├── comparar.py                          comparação e resumo dos resultados (etapa 3)
│   ├── agrupar.py                           agrupamento das descrições de temperatura (etapa 4)
│   ├── sortear_avaliacao.py                 sorteio das 100 descrições de avaliação (etapa 4)
│   ├── restaurar_amostra.py                 regravação da amostra de avaliação a partir do corpus (etapa 4)
│   ├── sortear_revisao.py                   sorteio das 30 descrições da segunda anotação (etapa 4)
│   └── verificar_avaliacao.py               verificações da anotação inicial (etapa 4)
├── originais/                               respostas do UniProt, com o conteúdo sem edição
│   ├── coleta.json                          consulta, datas, versão do UniProt e páginas baixadas
│   └── pagina_0001.json …                   253 páginas, como chegaram da API
├── originais_formatados/                    cópias legíveis, criadas pelo organiza_json.py
│   └── pagina_0001_formatado.json …         uma cópia para cada página
├── resultados_json/
│   ├── corpus_amostra.jsonl                 amostra (primeira entrega)
│   ├── corpus.jsonl                         todas as descrições da coleta
│   ├── ocorrencias.jsonl                    casos separados para conferência
│   └── extracao.json                        contagens da última execução
├── resultados_csv/
│   ├── corpus_amostra.csv                   amostra em CSV
│   ├── corpus.csv                           corpus em CSV
│   ├── ocorrencias.csv                      ocorrências em CSV
│   ├── resumo.csv                           resumo do corpus
│   └── conferencia.csv                      conferência manual das descrições sorteadas (etapa 1)
├── resultados_txt/
│   ├── verificacao.txt                      resultado das verificações gerais
│   └── resumo.txt                           resumo do corpus em texto
└── resultados_graficos/
    └── graficos.png                         descrições por categoria e comprimento dos textos do corpus
```

## Critérios de inclusão

- **Consulta:** `reviewed:true AND cc_bpcp:*`, ou seja, registros revisados do Swiss-Prot com alguma anotação de propriedade biofísico-química.
- **Recorte:** entram apenas os textos dos campos `phDependence` e `temperatureDependence`. Parâmetros cinéticos e outras propriedades ficam de fora.
- **Sem filtro biológico:** não há restrição de espécie, família de proteínas ou tipo de enzima. Entram descrições de atividade, estabilidade ou qualquer outra observação presente nesses dois campos.
- **Exclusões:** registros sem texto em nenhum dos dois campos são deixados de fora e contados em `extracao.json`.
- **Ocorrências:** descrições sem identificador, sem sequência ou com conteúdo que não é texto são separadas em `ocorrencias.jsonl`.
- **Repetições:** textos iguais em proteínas diferentes permanecem no corpus.
- **Evidências:** as evidências da fonte são preservadas. Um registro revisado não significa que todas as afirmações foram demonstradas experimentalmente, por isso o corpus não é tratado como "dados experimentais".

## Colunas

| Coluna | Conteúdo |
| --- | --- |
| `description_id` | Identificador único nesta coleta: `accession` + `:` + `source_path` |
| `accession` | Identificador principal do UniProt (ex.: `A0A023I7E1`) |
| `organism` | Nome científico do organismo, quando disponível |
| `sequence` | Sequência de aminoácidos do registro, sem alterações |
| `entry_version` | Versão individual do registro (diferente da versão do banco) |
| `property_type` | `ph_dependence` ou `temperature_dependence` |
| `text_original` | Texto exatamente como aparece na fonte |
| `text_normalized` | Mesmo texto, só com espaços e quebras de linha padronizados |
| `evidences` | Evidências ligadas àquela descrição (lista vazia se não houver) |
| `source_file` | Arquivo de origem em `originais/` |
| `source_path` | Posição do texto no registro (ex.: `comments[3].phDependence.texts[0]`) |

No CSV, a lista de evidências aparece como texto JSON dentro da célula.

## Dados da coleta

| | |
| --- | --- |
| Consulta | `reviewed:true AND cc_bpcp:*` |
| Fonte | `https://rest.uniprot.org/uniprotkb/search` |
| Versão do UniProt | 2026_03 |
| Data da versão | 02-September-2026 |
| Início da coleta | 2026-10-28 10:04 (UTC) |

## Ambiente

Versões registradas em 2026-10-28 com o `versoes.py`.

| | |
| --- | --- |
| Python | 3.14.8 |
| requests | 2.33.1 |
| urllib3 | 2.8.0 |
| matplotlib | 3.11.2 |

## Reprodutibilidade

Com a coleta completa, rodar `coletar.py` (respondendo `max`), `converter.py`, `verificar.py` e `resumo.py` de novo refaz toda a organização a partir de `originais/`, sem acessar a internet. O `verificar.py` confirma que a reextração reproduz o corpus e registra o resultado em `resultados_txt/verificacao.txt`. As contagens do resumo devem permanecer iguais.

As cópias em `originais_formatados/`, criadas pelo `organiza_json.py`, não entram nesse processo: a extração lê apenas os arquivos originais, listados em `originais/coleta.json`.

Uma nova consulta ao site pode trazer registros atualizados. Por isso, a referência da coleta são sempre os arquivos salvos em `originais/`.

## Limitações

- **Não é uma tabela de medidas.** Os textos não foram convertidos em valores numéricos padronizados, e o corpus ainda não está dividido em treino e teste.
- **A amostra da primeira entrega não é aleatória.** Ela segue a ordem dos identificadores e não representa a distribuição das proteínas no UniProt.
- **A sequência é a do registro.** O texto pode se referir a uma variante, um domínio ou outra forma da proteína.
- **Ausência de anotação não é ausência da propriedade.** Uma proteína sem descrição de pH pode simplesmente não ter sido estudada nesse aspecto.
- **Contagens diferentes.** O número de registros retornado pela busca não é o número de descrições do corpus.

## Estado do trabalho

**Etapa 1: coleta e organização**

- [x] Coleta e extração automatizadas
- [x] Amostra de 100 descrições (59 de pH e 41 de temperatura, de 63 proteínas), sem ocorrências
- [x] Verificações gerais, resumo e gráficos automatizados
- [x] Conferência manual de 20 descrições da amostra
- [x] Corpus completo (8987 descrições, 6249 proteínas), sem ocorrências
- [x] Conferência manual de 20 descrições do corpus completo
- [x] Relatório (`relatorio.md`)

**Etapa 2: anotação de descrições de temperatura**

- [x] Sorteio de 100 descrições de temperatura do corpus completo (semente 42)
- [x] Anotação das 100 descrições (158 anotações)
- [x] Verificações e resumo das anotações
- [x] Decisão das 4 pendências com o orientador

**Etapa 3: classificação automática de descrições de temperatura**

- [x] Revisão das anotações e guia de anotação 1.1
- [x] Referência por descrição (`referencia_descricoes.csv`)
- [x] Regras e primeira versão do classificador (entrega intermediária)
- [x] Comparação, resumo e análise de erros (entrega final)

**Etapa 4: avaliação do classificador em descrições novas**

- [x] Agrupamento do corpus e sorteio de 100 descrições novas (semente 1042)
- [x] Material da segunda anotação, 30 descrições (semente 1043)
- [x] Anotação inicial das 100 descrições (200 anotações)
- [ ] Concordância com a segunda anotação e referência consolidada
- [ ] Execução da versão 2 do classificador, comparação e análise de erros

## Fonte e licença dos dados

Os dados vêm do [UniProt](https://www.uniprot.org), distribuído sob a licença [Creative Commons Attribution 4.0 (CC BY 4.0)](https://www.uniprot.org/help/license). Ao reutilizar este corpus, dê crédito ao UniProt e informe a versão usada, registrada em `originais/coleta.json`.