import csv
import json
import platform
import random
from collections import defaultdict
from pathlib import Path

from converter import celula

RAIZ = Path(__file__).resolve().parent.parent
CORPUS = RAIZ / "resultados_json" / "corpus.jsonl"
DESENVOLVIMENTO = RAIZ / "anotacao_temperatura" / "amostra_temperatura.csv"
PASTA = RAIZ / "avaliacao_temperatura"
GRUPOS = PASTA / "grupos_corpus.csv"
AMOSTRA = PASTA / "amostra_avaliacao.csv"
SEMENTE = 1042
QUANTIDADE = 100
COLUNAS = ["description_id", "accession", "organism", "sequence", "entry_version", "property_type",
           "text_original", "text_normalized", "evidences", "source_file", "source_path"]


def ler_csv(caminho):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        return leitor.fieldnames, list(leitor)


def main():
    if AMOSTRA.exists():
        raise SystemExit(f"{PASTA.name}/{AMOSTRA.name} já existe. Nada foi alterado, "
                         "porque o sorteio não deve ser refeito.")
    colunas_grupos, grupos = ler_csv(GRUPOS)
    if any(l["selecionado"] for l in grupos):
        raise SystemExit(f"A coluna selecionado de {GRUPOS.name} já está preenchida. Nada foi alterado.")
    _, desenvolvimento = ler_csv(DESENVOLVIMENTO)
    if not CORPUS.exists():
        raise SystemExit(f"{CORPUS.parent.name}/{CORPUS.name} não encontrado.")
    with open(CORPUS, encoding="utf-8") as f:
        corpus = {l["description_id"]: l for l in map(json.loads, filter(str.strip, f))}

    membros = defaultdict(list)
    for l in grupos:
        if l["situacao_grupo"] == "elegivel":
            membros[l["grupo_id"]].append(l["description_id"])
    elegiveis = sorted(membros)
    if len(elegiveis) < QUANTIDADE:
        raise SystemExit(f"Só há {len(elegiveis)} grupos elegíveis. O guia pede para avisar o orientador "
                         "antes de mudar o critério. Nada foi alterado.")

    gerador = random.Random(SEMENTE)
    sorteados = sorted(gerador.sample(elegiveis, QUANTIDADE))
    escolhidas = [gerador.choice(sorted(membros[g])) for g in sorteados]
    escolhidas.sort()

    linhas = [{k: celula(corpus[d][k]) for k in COLUNAS} for d in escolhidas]
    grupo_de = {l["description_id"]: l["grupo_id"] for l in grupos}
    proteinas_dev = {l["accession"] for l in desenvolvimento}
    grupos_dev = {grupo_de[l["description_id"]] for l in desenvolvimento}
    problemas = []
    if len(set(escolhidas)) != QUANTIDADE:
        problemas.append("identificadores repetidos")
    if len({grupo_de[d] for d in escolhidas}) != QUANTIDADE:
        problemas.append("grupos repetidos")
    if len({l["accession"] for l in linhas}) != QUANTIDADE:
        problemas.append("proteínas repetidas")
    if {grupo_de[d] for d in escolhidas} & grupos_dev:
        problemas.append("grupo em comum com o desenvolvimento")
    if {l["accession"] for l in linhas} & proteinas_dev:
        problemas.append("proteína em comum com o desenvolvimento")
    if any(corpus[d]["property_type"] != "temperature_dependence" for d in escolhidas):
        problemas.append("descrição que não é de temperatura")
    if problemas:
        raise SystemExit("Conferência falhou: " + "; ".join(problemas) + ". Nada foi gravado.")

    with open(AMOSTRA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    selecionadas = set(escolhidas)
    for l in grupos:
        l["selecionado"] = "sim" if l["description_id"] in selecionadas else "nao"
    with open(GRUPOS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colunas_grupos)
        w.writeheader()
        w.writerows(grupos)

    for d in escolhidas:
        print(f"{grupo_de[d]}  {d}")
    print(f"{QUANTIDADE} grupos sorteados entre {len(elegiveis)} elegíveis, com semente {SEMENTE} "
          f"(Python {platform.python_version()}).")
    print("Conferido: 100 identificadores, 100 grupos e 100 proteínas diferentes, "
          "sem grupo ou proteína em comum com o desenvolvimento.")
    print(f"Gravados {PASTA.name}/{AMOSTRA.name} e a coluna selecionado de {PASTA.name}/{GRUPOS.name}.")


if __name__ == "__main__":
    main()