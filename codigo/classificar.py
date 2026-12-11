"""Classificador por regras das descrições de temperatura (etapa 3).

Implementa o catálogo classificacao_temperatura/regras.md, versão 2.
Lê somente o text_original da amostra; não consulta anotações nem referência.

Etapa 4: a amostra e a pasta de saída podem ser escolhidas na linha de comando
(--amostra e --pasta). Sem argumentos, usa os arquivos da etapa 3. As regras,
os padrões e a divisão em frases não mudaram.
"""
import argparse
import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AMOSTRA = RAIZ / "anotacao_temperatura" / "amostra_temperatura.csv"
PASTA = RAIZ / "classificacao_temperatura"
SAIDA = PASTA / "predicoes_temperatura.csv"
COLUNAS = ["description_id", "tipo_informacao", "trecho_evidencia", "regra_id", "situacao_metodo", "observacao"]
I = re.IGNORECASE

# ---------- padrões gerais ----------
TEMP = r"\d+(?:\.\d+)?\s*(?:degrees?|°C)"
CITACAO = re.compile(r"\s*\((?:PubMed|By similarity|Ref\.)[^)]*\)", I)
MENCIONA_TEMPERATURA = re.compile(TEMP + r"|\btemperatures?\b|\bheat|\btherm|\bcold\b", I)
RETOMA_ANTERIOR = re.compile(r"^\s*(?:at\s+(?:higher|lower)\s+temperatures|above\s+this\s+temperature|at\s+these\s+temperatures)"
                             r"|\bthis\s+value\b|\bthese\s+temperatures\b", I)

# ---------- R01: temperatura ótima ----------
R01 = [re.compile(r"\boptim(?:um|al)\s+temperatures?\b|\btemperature\s+optimum\b", I),
       re.compile(r"\bis\s+optimal\b(?![^.;]*\bthermo)[^.;]*?\bat\s+" + TEMP, I),
       re.compile(r"(?<!% of its )(?<!% of the )(?<!% of )\b(?:highest|maximal|maximum)\s+activity\s+"
                  r"(?:is\s+|was\s+)?(?:observed\s+|found\s+|obtained\s+)?at\s+" + TEMP, I)]
OTIMO_EXCLUSAO = re.compile(r"optimal\s+(?:thermo)?stabilit", I)

# ---------- R02: outra informação ----------
R02_NAO_DETERMINADO = re.compile(r"\boptim\w*\b[^.;]*\bnot\s+(?:be(?:en)?\s+)?determined|\bundetermined\b", I)
R02_CRESCIMENTO = re.compile(r"\bgrowth\b[^.;]*\btemperature|\btemperature\b[^.;]*\bgrowth\b|\boptim\w*\s+growth\b", I)
R02_PH = re.compile(r"\bpH\b")

# ---------- R03: atividade em temperatura ----------
R03 = [re.compile(p, I) for p in [
    r"\b(?:highly\s+)?(?:in)?active\b[^.;]*?\b(?:at|from|up\s+to|above|below|between)\b",
    r"\bno\s+(?:detectable\s+)?activity\b",
    r"\bno\s+\w+\s+(?:at\b|occurs?\b|is\s+(?:seen|observed|detected)\b)",
    r"\blow(?:er)?\s+activity\b",
    r"\bfunctional\s+(?:between|at|from|up\s+to)\b",
    r"\boccurs?\s+between\b",
    r"\bactivity\b[^.;]*?\b(?:increase|decrease|decline|drop)s?\b",
    r"\bloses?\s+(?:most\s+of\s+)?(?:its\s+)?activity\b",
    r"\bat\s+(?:lower|higher)\s+temperatures\b",
    r"\d+(?:\.\d+)?\s*%\s*(?:of\s+)?(?:its\s+|the\s+)?(?:total\s+|maximal\s+|maximum\s+|original\s+)?activity\b",
    r"\bactivity\s+is\s+still\s+observable\b",
    r"\b(?:higher|lower|greater)\b[^.;]*?\bactivity\b[^.;]*?\bthan\b",
    r"\bactivity\b[^.;]*?\b(?:higher|lower)\b[^.;]*?\bthan\b",
    r"\b\d+-fold\s+(?:higher|lower)\b",
]]

# ---------- R04: estabilidade qualitativa ou com limite ----------
R04 = re.compile(r"\bthermo-?stab\w*|\bthermo-?labil\w*|\bheat-?(?:labile|stable|sensitive)\b|\btemperature-sensitive\b"
                 r"|\bthermal(?:ly)?\s+stab\w*|\b(?:un)?stable\b|\binstability\b", I)

# ---------- R05: atividade depois de exposição ----------
R05_RESULTADO = re.compile(r"\bretain|\bremain|\bkeep|\blos[est]\b|\bloses\b|inactivat|unaffected|\bdecreas|\breduc"
                           r"|\bresidual\b|%|\bstable\b|\bno\s+(?:loss|decrease)", I)
R05 = [re.compile(p, I) for p in [
    r"\b(?:after|upon|following)\s+(?:\w+\s+){0,2}?(?:incubation|heating|exposure|treatment|heat)\b",
    r"\bpre-?incubat\w*",
    r"\bwhen\s+heated\b",
    r"\bheat(?:ing|ed)\s+(?:at|to|up\s+to)\b[^.;]*?\bfor\s+\d",
    r"\bincubation\s+at\b[^.;]*?\b(?:decrease|inactivat|reduc|loss|lose)",
]]

# ---------- R06: medidas de estabilidade e estrutura ----------
R06 = [re.compile(r"\bhalf-?\s?life\b|\bmelting\s+temperature\b|\bdenatur\w*|\baggregat\w*|\brenatur\w*|\bunfold\w*", I),
       re.compile(r"\bTm\b")]

# ---------- R07: condição experimental ----------
R07 = re.compile(r"\b(?:measured|assayed|determined|performed|carried\s+out|conducted|stored|kept)\b[^.;]*?\bat\s+" + TEMP, I)
RESULTADO = re.compile(r"optim|\bactive\b|\binactive\b|activity\s+\w*\s*(?:increase|decrease|decline|drop)|stab|retain"
                       r"|maintain|%|half-?life|inactivat|\blos[st]\b|\bloses\b", I)

# ---------- R08: dúvida em retains/maintains ----------
R08 = re.compile(r"\b(?:retains?|retained|maintains?|keeps?)\b[^.;]*?\bactivity\b", I)

# ---------- R10: thermophilic ----------
R10 = re.compile(r"\bthermophil\w*", I)
R10_ORGANISMO = re.compile(r"\bthermophil\w*\s+(?:\w+\s+)?(?:bacteri|archae|organism|microorganism|fung|strain|host|species)", I)


def frases(texto):
    """Divide o texto em frases, devolvendo (início, fim) de cada uma no texto original."""
    limites, profundidade, inicio = [], 0, 0
    for i, c in enumerate(texto):
        profundidade += (c == "(") - (c == ")")
        if c == "." and profundidade == 0 and re.match(r"\s+[A-Z0-9]", texto[i + 1:i + 3]) \
                and not re.search(r"\b(?:sp|spp|e\.g|i\.e|approx|ca|al|Fig|cf|var|subsp|str)$", texto[inicio:i]):
            limites.append((inicio, i + 1))
            inicio = i + 1
    limites.append((inicio, len(texto)))
    saida = []
    for ini, fim in limites:
        while ini < fim and texto[ini].isspace():
            ini += 1
        if ini < fim:
            saida.append((ini, fim))
    return saida


def fim_sem_citacao(texto, ini, fim):
    """Posição de fim do trecho: a frase sem a citação final e sem espaços."""
    trecho = texto[ini:fim]
    m = re.search(r"\s*\((?:PubMed|By similarity|Ref\.)[^)]*\)\s*\.?\s*$", trecho, I)
    corte = ini + (m.start() if m else len(trecho.rstrip()))
    return corte


def algum(padroes, texto):
    return any(p.search(texto) for p in padroes)


def classificar(texto):
    """Devolve (sugestões, dúvidas). Cada item é (categoria, regra, início, fim, observação)."""
    spans = frases(texto)
    sugestoes, duvidas = [], []
    estado = []  # regras aplicadas em cada frase, para consultar a frase anterior
    for k, (ini, fim) in enumerate(spans):
        bruta = texto[ini:fim]
        frase = CITACAO.sub(" ", bruta)
        corte = fim_sem_citacao(texto, ini, fim)
        if not frase.strip(" ."):
            estado.append(set())
            continue
        ini_trecho = spans[k - 1][0] if k > 0 and RETOMA_ANTERIOR.search(frase) else ini
        aplicadas = set()

        def sugerir(categoria, regra, inicio=ini_trecho):
            sugestoes.append((categoria, regra, inicio, corte, ""))
            aplicadas.add(regra)

        # R02: outra informação (encerra a frase)
        # versão 2: quando a frase retoma um valor anterior ("this value"), a temperatura da frase anterior conta
        anterior_txt = CITACAO.sub(" ", texto[spans[k - 1][0]:spans[k - 1][1]]) if k > 0 else ""
        tem_temperatura = MENCIONA_TEMPERATURA.search(frase) or (
            RETOMA_ANTERIOR.search(frase) and MENCIONA_TEMPERATURA.search(anterior_txt))
        if R02_NAO_DETERMINADO.search(frase) or R02_CRESCIMENTO.search(frase) or (R02_PH.search(frase) and not tem_temperatura):
            sugerir("outra_informacao", "R02", ini)
            estado.append(aplicadas)
            continue

        # R01: temperatura ótima; o restante da frase segue para as outras regras
        restante = frase
        if not OTIMO_EXCLUSAO.search(frase):
            for padrao in R01:
                m = padrao.search(frase)
                if m:
                    valor = re.compile(TEMP + r"(?:\s*Celsius)?", I).search(frase, m.start())
                    if valor:
                        sugerir("temperatura_otima", "R01")
                        restante = frase[valor.end():]
                    break

        # Estabilidade: R09, R05, R06, R04
        anterior = estado[k - 1] if k > 0 else set()
        estabilidade = False
        if re.match(r"\s*(?:at\s+(?:higher|lower)\s+temperatures|above\s+this\s+temperature|at\s+these\s+temperatures)", frase, I) \
                and "R05" in anterior:
            sugerir("estabilidade_termica", "R09", spans[k - 1][0])
            estabilidade = True
        else:
            if algum(R05, frase) and R05_RESULTADO.search(frase):
                sugerir("estabilidade_termica", "R05")
                estabilidade = True
            if algum(R06, frase) and (tem_temperatura or re.search(r"\bheat", frase, I)):
                sugerir("estabilidade_termica", "R06")
                estabilidade = True
            if R04.search(frase):
                sugerir("estabilidade_termica", "R04")
                estabilidade = True

        # Atividade: R08 (dúvida) ou R03, só se não houve estabilidade no restante
        if not estabilidade and tem_temperatura:
            if R08.search(restante) and "R05" not in anterior:
                if "R03" in anterior:
                    sugerir("atividade_em_temperatura", "R03")
                else:
                    duvidas.append(("", "R08", ini, corte,
                                    "retains/maintains activity sem indicação de exposição prévia ao calor"))
                    aplicadas.add("R08")
            elif algum(R03, restante):
                sugerir("atividade_em_temperatura", "R03")

        # R10: thermophilic dito da proteína (decidido depois, com a descrição inteira)
        if R10.search(frase) and not R10_ORGANISMO.search(frase) and not aplicadas:
            aplicadas.add("R10?")

        # R07: condição experimental, só sem resultado na frase
        if not aplicadas and R07.search(frase) and not RESULTADO.search(frase):
            sugerir("condicao_experimental", "R07")

        estado.append(aplicadas)

    # R10 e R11, que dependem da descrição inteira
    tem_atividade = any(regra in {"R01", "R03"} for _, regra, *_ in sugestoes)
    fim_texto = fim_sem_citacao(texto, *spans[-1]) if spans else len(texto)
    for k, (ini, fim) in enumerate(spans):
        frase = CITACAO.sub(" ", texto[ini:fim])
        if "R10?" in estado[k]:
            estado[k].discard("R10?")
            if tem_atividade:
                sugestoes.append(("atividade_em_temperatura", "R10", spans[0][0], fim_texto, ""))
                estado[k].add("R10")
        # versão 2: qualquer frase não classificada vira dúvida, mesmo sem temperatura escrita
        if not estado[k] and frase.strip(" ."):
            duvidas.append(("", "R11", ini, fim_sem_citacao(texto, ini, fim),
                            "frase não reconhecida pelas regras"))
    return sugestoes, duvidas


def main():
    if not AMOSTRA.exists():
        raise SystemExit(f"{AMOSTRA.parent.name}/{AMOSTRA.name} não encontrado.")
    with open(AMOSTRA, newline="", encoding="utf-8") as f:
        amostra = list(csv.DictReader(f))

    linhas = []
    for descricao in amostra:
        did, texto = descricao["description_id"], descricao["text_original"]
        sugestoes, duvidas = classificar(texto)
        situacao = ("sem_decisao" if not sugestoes else "parcial" if duvidas else "com_sugestoes")
        vistas, bloco = set(), []
        for categoria, regra, ini, fim, obs in sorted(sugestoes + duvidas, key=lambda s: (s[2], s[3], s[1])):
            trecho = texto[ini:fim]
            chave = (categoria, regra, trecho)
            if chave in vistas:
                continue
            vistas.add(chave)
            bloco.append({"description_id": did, "tipo_informacao": categoria, "trecho_evidencia": trecho,
                          "regra_id": regra, "situacao_metodo": situacao, "observacao": obs})
        if not bloco:
            bloco.append({"description_id": did, "tipo_informacao": "", "trecho_evidencia": "", "regra_id": "",
                          "situacao_metodo": situacao, "observacao": "nenhuma regra se aplicou ao texto"})
        linhas += bloco

    # conferências estruturais da saída
    textos = {d["description_id"]: d["text_original"] for d in amostra}
    assert {l["description_id"] for l in linhas} == set(textos), "faltam descrições na saída"
    assert all(l["trecho_evidencia"] in textos[l["description_id"]] for l in linhas), "trecho não literal"

    PASTA.mkdir(exist_ok=True)
    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)

    situacoes = {}
    for d in amostra:
        s = next(l["situacao_metodo"] for l in linhas if l["description_id"] == d["description_id"])
        situacoes[s] = situacoes.get(s, 0) + 1
    categorias = {}
    for l in linhas:
        if l["tipo_informacao"]:
            categorias[l["tipo_informacao"]] = categorias.get(l["tipo_informacao"], 0) + 1
    print(f"{len(amostra)} descrições, {len(linhas)} linhas")
    print("situação:", ", ".join(f"{n} {s}" for s, n in sorted(situacoes.items())))
    print("sugestões por categoria:", ", ".join(f"{n} {c}" for c, n in sorted(categorias.items())))
    print(f"Gravado em {PASTA.name}/{SAIDA.name}")


def argumentos():
    p = argparse.ArgumentParser(description="Aplica as regras da versão 2 a uma amostra de descrições.")
    p.add_argument("--amostra", default="anotacao_temperatura/amostra_temperatura.csv",
                   help="CSV com as descrições, relativo à raiz do projeto (padrão: amostra da etapa 3)")
    p.add_argument("--pasta", default="classificacao_temperatura",
                   help="pasta de saída, relativa à raiz do projeto (padrão: pasta da etapa 3)")
    return p.parse_args()


if __name__ == "__main__":
    args = argumentos()
    AMOSTRA = RAIZ / args.amostra
    PASTA = RAIZ / args.pasta
    SAIDA = PASTA / "predicoes_temperatura.csv"
    main()