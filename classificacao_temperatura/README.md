# Etapa 3: classificação automática de descrições de temperatura

Primeiro método baseado em regras para identificar automaticamente os tipos de informação presentes nas 100 descrições de temperatura anotadas na etapa 2. O classificador lê somente o texto de cada descrição, sugere uma ou mais categorias (classificação multirrótulo) e mostra o trecho e a regra que motivaram cada sugestão. As sugestões são comparadas com as anotações humanas, reunidas por descrição.

## Entradas e versões

| | |
| --- | --- |
| Amostra | `anotacao_temperatura/amostra_temperatura.csv` (100 descrições de temperatura, sorteadas na etapa 2) |
| Anotações humanas | `anotacao_temperatura/anotacoes_temperatura.csv`, com a revisão do passo 1 incorporada (158 anotações, 13 revisadas pelo orientador) |
| Guia de anotação | `anotacao_temperatura/guia_anotacao_temperatura_etapa2.md`, versão 1.1, de 29/11/2026 |
| Guia desta etapa | `guia_etapa3_classificacao_automatica_temperatura.md`, versão 1.0, de 14/11/2026 |
| Regras | `regras.md`, versão 2. A versão 1 está na tag `etapa3-intermediaria` |
| Branch | `etapa3` |

## Ambiente

Python 3.14.8. Os scripts desta etapa usam só a biblioteca padrão do Python (`csv`, `re`, `pathlib`, `collections`), sem pacotes externos.

## Como reproduzir

```bash
cd codigo
python gerar_referencia.py   # gera referencia_descricoes.csv a partir das anotações
python classificar.py        # aplica as regras e gera predicoes_temperatura.csv
python comparar.py           # gera comparacao_descricoes.csv e resumo_classificacao.csv
```

O `classificar.py` lê só o `text_original` da amostra. Ele não consulta as anotações, a referência, a sequência nem os artigos. O `comparar.py` confere a estrutura dos arquivos antes de calcular (identificadores, uma linha por descrição, nomes válidos, trechos literais e situação coerente) e encerra com erro se algo estiver errado. Uma nova execução sobre os mesmos arquivos reproduz os mesmos resultados.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `referencia_descricoes.csv` | As 100 descrições com as categorias humanas e a indicação de uso na comparação |
| `regras.md` | Catálogo das regras (R01 a R11), com critérios, exceções, exemplos e as mudanças da versão 2 |
| `predicoes_temperatura.csv` | Sugestões do classificador, com trecho, regra e situação do método; dúvidas aparecem como linhas sem categoria |
| `comparacao_descricoes.csv` | Uma linha por descrição, com categorias corretas, indevidas e omitidas |
| `resumo_classificacao.csv` | Contagens, cobertura, coincidência completa, precisão e revocação |

## Referência por descrição

As categorias humanas foram reunidas por descrição, contando só as anotações `anotado` e `revisado`. Das 100 descrições, 97 entram na comparação (`incluir`) e 3 ficam fora como `fonte_externa`: A0A261GRE4, A1A3T0 e B3A0L4. Nessas três, a frase com "retains" ou "maintains activity" não diz se houve exposição prévia ao calor, e a classificação só foi resolvida pelos artigos originais, por decisão do orientador. Como o classificador lê apenas o texto, elas não entram nos cálculos principais, mas continuam nos arquivos e recebem sugestões normalmente. Nenhuma descrição ficou como `pendente`.

## Método

O texto é dividido em frases, e as regras são aplicadas a cada afirmação, numa ordem fixa: outra informação (R02), temperatura ótima (R01), estabilidade (R04, R05, R06 e R09), atividade (R03, ou a dúvida R08), "thermophilic" (R10) e condição experimental (R07). Uma frase que nenhuma regra classifica vira dúvida (R11). Os detalhes de cada regra estão em `regras.md`.

A situação de cada descrição é `com_sugestoes` (pelo menos uma categoria, sem dúvida), `parcial` (categorias e também alguma dúvida) ou `sem_decisao` (nenhuma categoria). Na versão final, 97 descrições ficaram `com_sugestoes` e 3 `parcial`. As três parciais são justamente as de fonte externa: o método sinalizou o "retains/maintains activity" sem contexto como dúvida (R08), em vez de forçar uma categoria.

## Resultados

Proporções de 0 a 1. Quando o denominador é zero, o resumo registra `nao_calculavel`. Os cálculos usam só as 97 descrições comparáveis. Precisão e revocação contam cada par descrição–categoria uma vez, mesmo quando várias regras sugerem a mesma categoria.

| Medida | Versão 1 | Versão 2 |
| --- | --- | --- |
| Coincidência completa (categorias iguais às da referência) | 96 de 97 (0.9897) | 97 de 97 (1.0) |
| Cobertura (descrições com pelo menos uma sugestão) | 97 de 97 (1.0) | 97 de 97 (1.0) |
| `temperatura_otima` (77 na referência): precisão / revocação | 1.0 / 1.0 | 1.0 / 1.0 |
| `atividade_em_temperatura` (21): precisão / revocação | 1.0 / 0.9524 | 1.0 / 1.0 |
| `estabilidade_termica` (30): precisão / revocação | 1.0 / 1.0 | 1.0 / 1.0 |
| `outra_informacao` (1): precisão / revocação | 1.0 / 1.0 | 1.0 / 1.0 |
| `condicao_experimental` (0): precisão / revocação | nao_calculavel | nao_calculavel |

A cobertura indica em quantas descrições o programa sugeriu alguma categoria. Ela não significa acerto nem reconhecimento de todas as afirmações.

## Análise dos erros

**Divergência da versão 1.** O único erro foi em O25613: "Optimum temperature is about 35 degrees Celsius. Activity strongly decreases above this value." O método reconheceu o ótimo, mas omitiu `atividade_em_temperatura`. A segunda frase não tem temperatura escrita, só "this value", e a R03 exigia uma temperatura na própria frase. O tipo de erro é uma expressão interpretada sem o contexto da frase anterior. Além disso, a frase não foi sinalizada como dúvida, porque a R11 só sinalizava frases que mencionassem temperatura, e assim ela desapareceu da saída sem aviso.

**Regras alteradas na versão 2 e efeito.**

- **R03:** quando a frase retoma um valor anterior ("this value", "these temperatures"), a temperatura da frase anterior passa a contar, e o trecho inclui as duas frases. O critério segue o esclarecimento 3 do guia de anotação 1.1. Efeito: O25613 passou a coincidir com a referência, a coincidência completa foi de 96 para 97 e a revocação de atividade, de 0.9524 para 1.0.
- **R11:** passou a sinalizar qualquer frase não classificada, e não só as que mencionam temperatura. Efeito: nenhum na amostra, porque na versão 2 não sobrou frase sem classificação. A mudança foi testada com exemplos fictícios ("Requires calcium for activity." vira dúvida). Ela funciona como uma rede de segurança para textos novos.

**Cuidados incorporados já na versão 1.** Durante a construção das regras, dois padrões precisaram de restrição para não gerar classificações indevidas. "Maximal activity" dentro de uma frase de estabilidade ("Retains 70% of its maximal activity after heating 1 hour at 90 degrees Celsius", P09961) não pode ser lido como temperatura ótima. E "incubation" sozinha não indica estabilidade: a R05 exige um resultado na mesma frase, para não confundir a incubação de um ensaio com uma exposição prévia ao calor.

**Dificuldades que permaneceram.**

- A unidade de análise é a frase. Uma frase sem ótimo que misture estabilidade e atividade recebe só estabilidade. Isso não ocorre na amostra, mas pode ocorrer em textos novos.
- A R08 depende de contexto: "retains activity" sem exposição prévia vira dúvida, exceto quando a frase anterior já descreve um perfil de atividade. Os três casos que só se resolveram pelos artigos mostram que, nesse padrão, o texto sozinho muitas vezes não basta.
- Algumas regras têm pouco ou nenhum apoio na amostra: a R07 (condição experimental) não tem nenhum caso real, e a R02 e a R10 têm um caso cada. Elas foram testadas só com exemplos fictícios ou com esse único caso.

## Limitações

- **Avaliação de desenvolvimento.** As regras foram escritas a partir dessas mesmas 100 descrições, e o ajuste da versão 2 também. Os resultados mostram que as regras reproduzem as decisões desta amostra. Eles não medem o desempenho em textos novos, que será avaliado em um conjunto independente nas próximas etapas.
- **Textos repetidos.** A amostra tem 77 textos normalizados distintos, e 34 descrições repetem o texto de outra (por exemplo, "Optimum temperature is 50 degrees Celsius." aparece 6 vezes). Acertar um texto repetido conta várias vezes nos resultados.
- **Categorias pouco representadas.** `condicao_experimental` não aparece na referência, então sua precisão e sua revocação não podem ser estimadas. `outra_informacao` tem um único caso.
- **Referência de uma pessoa.** As categorias de referência vêm da anotação de uma pessoa. Só 13 anotações foram revisadas pelo orientador, e ainda não houve revisão independente.
- **Trechos.** Os trechos do método são frases inteiras e não reproduzem exatamente os limites dos trechos escolhidos à mão. O guia não exige isso nesta etapa.

## Uso de IA

Um assistente de IA (Claude Opus 5.5 Extra) foi usado como apoio nesta etapa:

- para rascunhar o catálogo `regras.md` a partir dos padrões das anotações da etapa 2, o catálogo foi revisado e aprovado pelo anotador;
- para auxiliar o desenvolvimento dos códigos de `gerar_referencia.py`, `classificar.py` e `comparar.py`, conferido com os arquivos da amostra;
- para localizar os trechos ampliados pedidos pelo orientador no passo 1 e corrigir erros de digitação na tabela de anotações.

A IA não foi usada para preencher a referência humana, e as sugestões do classificador vêm só das regras do programa.