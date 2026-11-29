# Catálogo de regras do classificador

**Versão 2, de 29/11/2026.** A versão 1, escrita a partir dos padrões das 100 descrições anotadas na etapa 2, está preservada na tag `etapa3-intermediaria`. As mudanças da versão 2 estão no fim do catálogo.

O classificador lê somente o `text_original` de cada descrição. Ele não consulta as anotações humanas, a referência, a sequência nem os artigos citados.

## Como as regras são aplicadas

1. **Frases.** O texto é dividido em frases depois de um ponto seguido de espaço e de letra maiúscula ou número. Pontos de números decimais (por exemplo, "61.5"), pontos dentro de parênteses e pontos de abreviações ("sp.", "e.g.", "et al.", "approx.") não encerram frases. Citações como "(PubMed:12345)" e "(By similarity)" são ignoradas na busca, mas continuam no texto.
2. **Ordem dentro de cada frase.**
   1. R02 (outra informação). Se ela se aplicar à frase inteira, a frase não passa pelas demais regras.
   2. R01 (temperatura ótima). A parte da frase que descreve o ótimo fica reservada a ela.
   3. Regras de estabilidade: R05, R06, R04 e R09.
   4. Regras de atividade, só na parte da frase que não é o ótimo e só se nenhuma regra de estabilidade se aplicou a essa parte: R08 (dúvida) ou R03.
   5. R10 (termofílica), R07 (condição experimental) e, por fim, R11 (frase não reconhecida).
3. **Uma categoria por afirmação.** As regras são aplicadas a cada afirmação, não à descrição inteira: um resultado de estabilidade numa frase não impede que outra frase da mesma descrição receba atividade em temperatura. "Activity" dentro da frase de um ótimo não gera `atividade_em_temperatura`. Atividade residual, tempo e temperatura dentro de uma frase de estabilidade não geram atividade nem condição experimental. Uma frase pode ter duas categorias quando traz duas afirmações, por exemplo um ótimo seguido de uma faixa de atividade.
4. **Trecho.** O trecho é a frase inteira, sem a citação do fim. Ele inclui a frase anterior quando a frase começa retomando algo dito antes ("At higher temperatures", "At lower temperatures") ou quando cita um valor anterior ("this value", "these temperatures"). Na R10, o trecho é a descrição inteira.
5. **Situação do método.**
   - `com_sugestoes`: houve pelo menos uma categoria e nenhuma dúvida.
   - `parcial`: houve pelo menos uma categoria e também uma dúvida (R08 ou R11).
   - `sem_decisao`: nenhuma categoria.

Nenhuma regra usa o identificador da proteína, uma frase memorizada ou um valor numérico específico.

---

## R01: temperatura ótima

- **Categoria:** `temperatura_otima`
- **Padrão:** "optimum" ou "optimal" junto de "temperature(s)", com um valor ou uma faixa em graus; ou "is optimal … at" seguido de um valor; ou "highest", "maximal" ou "maximum activity at" seguido de um valor. Aceita qualificadores ("about", "approximately", "around", "above", "or higher") e complementos ("for dsDNA cleavage", "with … as substrate").
- **Contexto:** a mesma frase.
- **Não aplicar quando:** o ótimo "was not determined" ou "could not be determined" (vai para R02); o ótimo é de crescimento do organismo ("optimum growth temperature", que vai para R02); "optimal" qualifica estabilidade ("optimal thermostability", que vai para R04).
- **Exemplos:** "Optimum temperature is 60 degrees Celsius with oxaloacetate as substrate."; "Highest activity at 45 degrees Celsius."; "Holliday junction resolution is optimal in vitro at 55 degrees Celsius".

## R02: outra informação

- **Categoria:** `outra_informacao`
- **Padrão:** (a) ótimo não determinado ("optimum temperature … not determined"); (b) temperatura de crescimento do organismo ("growth temperature", "optimum growth"); (c) frase que fala de pH ("pH") e não menciona temperatura ("degrees Celsius", "temperature", "heat", "therm…").
- **Contexto:** a mesma frase.
- **Não aplicar quando:** o pH acompanha um resultado térmico na mesma frase (por exemplo, uma meia-vida a 45 °C entre pH 5 e 8). Nesse caso, o pH fica no trecho do resultado térmico.
- **Exemplo:** "Shows >70% of its maximal activity in the pH range of 5-9."

## R03: atividade em temperatura

- **Categoria:** `atividade_em_temperatura`
- **Padrão:** na parte da frase que não é o ótimo, com uma temperatura:
  - presença ou ausência de atividade: "active" ou "inactive" com "at", "from", "up to", "above", "below" ou "between"; "highly active"; "no activity"; "no … at" ou "no … occurs" (por exemplo, "no cleavage at"); "low activity at"; "functional between"; "occurs between";
  - variação: "activity" com "increases", "decreases", "declines" ou "drops"; "loses (most of its) activity at"; "at lower temperatures" ou "at higher temperatures" sem contexto de exposição;
  - percentual numa temperatura: "X% of activity at", "X% activity is still observable at";
  - comparação: "higher" ou "lower … activity at X than (at) Y", "X-fold higher".
- **Contexto:** a mesma frase. Quando a frase retoma um valor dito antes ("this value", "these temperatures"), a temperatura da frase anterior também conta, e o trecho inclui as duas frases. O trecho começa no início da frase quando a atividade vem depois de um ótimo, para mostrar a que atividade se refere.
- **Não aplicar quando:** a mesma parte da frase tem exposição prévia (R05) ou uma medida de estabilidade (R06); a frase continua uma incubação da frase anterior (R09); é "retains" ou "maintains activity" sem contexto (R08).
- **Exemplos:** "Active from 30 to 65 degrees Celsius."; "No activity is detected above 60 degrees Celsius"; "Exonuclease activity is higher at 70 than 50 degrees Celsius".

## R04: estabilidade qualitativa ou com limite

- **Categoria:** `estabilidade_termica`
- **Padrão:** "thermostable", "thermostability", "thermolabile", "heat-labile", "heat-stable", "temperature-sensitive", "thermal stability", "thermally stable", "stable" e "unstable", com ou sem valor ("stable at", "stable below", "stable up to").
- **Contexto:** a mesma frase. Negações continuam na categoria: "not thermostable" e "not thermally stable" são resultados negativos de estabilidade.
- **Não aplicar quando:** "stable" se refere só a pH, sem temperatura (vai para R02); "thermophilic" (vai para R10).
- **Exemplos:** "Thermostable up to 70 degrees Celsius"; "Is not thermally stable at temperatures higher than 60 degrees Celsius".

## R05: atividade depois de exposição ao calor

- **Categoria:** `estabilidade_termica`
- **Padrão:** "after", "upon" ou "following" com "incubation", "heating", "exposure" ou "treatment"; "preincubation"; "when heated"; "heating at X for T"; "incubation at … decreases" ou "… inactivates". Exige, na mesma frase, um resultado sobre a atividade ou a estabilidade ("retains", "remains", "lost", "inactivation", "unaffected", "decreases", "residual", uma porcentagem). A palavra "incubation" sozinha não basta.
- **Contexto:** a mesma frase.
- **Não aplicar quando:** "incubation" descreve a própria reação do ensaio, sem resultado de atividade residual (vai para R07); "heating" aparece sem exposição ("decreases with further heating", que é um perfil de atividade e vai para R03).
- **Exemplo:** "Retains >95% of its activity after incubation at 60 degrees Celsius for 30 minutes".

## R06: medidas de estabilidade e de estrutura

- **Categoria:** `estabilidade_termica`
- **Padrão:** "half-life", "Tm", "melting temperature", "denaturation", "aggregate" ou "aggregation", "renatured" ou "renaturated", "unfolding", com uma temperatura ou com "heat-" na frase.
- **Contexto:** a mesma frase.
- **Não aplicar quando:** a medida não tem relação com temperatura na frase.
- **Exemplos:** "Has a half-life of 15 minutes at 30 degrees Celsius"; "The half-denaturation temperature (Tm) is about 74 degrees Celsius".

## R07: condição experimental

- **Categoria:** `condicao_experimental`
- **Padrão:** "measured", "assayed", "determined", "performed", "carried out", "stored" ou "kept" com "at X degrees Celsius", sem nenhum resultado na frase (ótimo, atividade, estabilidade, percentual, meia-vida).
- **Contexto:** a mesma frase.
- **Não aplicar quando:** há um resultado na mesma frase (a condição fica com o resultado); "growth" (vai para R02); armazenamento com resultado de estabilidade ("stable during storage", que vai para R04).
- **Exemplo (fictício, do guia de anotação):** "Activity was measured at 25 degrees Celsius." Nenhuma descrição da amostra tem esse caso.

## R08: dúvida em "retains" ou "maintains activity"

- **Categoria:** nenhuma. Sinaliza dúvida.
- **Padrão:** "retains", "retained", "maintains" ou "keeps" com "activity" e uma temperatura ou faixa, sem exposição prévia (R05) na frase nem na anterior.
- **Contexto:** a frase e a anterior. Se a frase anterior já descreve variação da atividade com a temperatura (R03), a descrição monta um perfil de atividade, e a frase vai para R03.
- **Saída:** situação `parcial` (ou `sem_decisao`, se nada mais for sugerido), com a observação "retains/maintains activity sem indicação de exposição prévia ao calor".
- **Exemplo:** "Retains 60% of its activity between 20 and 45 degrees Celsius".

## R09: continuação de uma exposição

- **Categoria:** `estabilidade_termica`
- **Padrão:** a frase começa retomando a anterior ("At higher temperatures", "At lower temperatures", "Above this temperature"), e a frase anterior foi classificada pela R05.
- **Contexto:** a frase anterior e a atual. O trecho inclui as duas.
- **Não aplicar quando:** a frase anterior não é de exposição (aí a frase vai para R03).
- **Exemplo:** "Retains hemagglutinating activity after incubation at 50 degrees Celsius for 1 hour. At higher temperatures activity drops drastically and is lost at 80 degrees Celsius".

## R10: "thermophilic" dito da proteína

- **Categoria:** `atividade_em_temperatura`
- **Padrão:** "thermophilic" qualificando a proteína ("The enzyme is highly thermophilic"), numa descrição em que outra frase traz atividade ou ótimo em temperatura (R01 ou R03).
- **Contexto:** a descrição inteira, que é também o trecho.
- **Não aplicar quando:** "thermophilic" qualifica o organismo ("from the thermophilic bacterium …"). Se a descrição não tiver outra informação de atividade, a frase vai para R11.
- **Exemplo:** "Optimum temperature is 90 degrees Celsius. The enzyme is highly thermophilic. 50% activity is still observable at 103 degrees Celsius."

## R11: frase não reconhecida

- **Categoria:** nenhuma. Sinaliza dúvida.
- **Padrão:** qualquer frase que nenhuma regra anterior classificou, mencione ou não uma temperatura. Frases formadas só por citações são ignoradas.
- **Contexto:** a mesma frase.
- **Saída:** situação `parcial` (ou `sem_decisao`), com a observação "frase não reconhecida pelas regras". O trecho é a própria frase, para revisão manual.

---

## Mudanças da versão 2

Feitas na rodada de ajustes (passo 8 do guia da etapa 3), a partir das divergências da versão 1.

| Regra | Mudança | Motivo |
| --- | --- | --- |
| R03 | Quando a frase retoma um valor anterior ("this value", "these temperatures"), a temperatura da frase anterior passa a contar como contexto. | Na versão 1, "Activity strongly decreases above this value." (O25613) não tinha temperatura escrita e não era reconhecida. O critério segue o esclarecimento 3 do guia de anotação 1.1: a frase anterior pode informar a temperatura a que uma afirmação se refere. |
| R11 | Passa a sinalizar qualquer frase não classificada, e não só as que mencionam temperatura. | Na versão 1, a mesma frase do O25613 não recebeu categoria e também não foi sinalizada como dúvida: ela desapareceu da saída sem aviso. |