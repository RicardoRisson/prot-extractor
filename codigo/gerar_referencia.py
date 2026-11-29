import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ANOTACAO = RAIZ / "anotacao_temperatura"
AMOSTRA = ANOTACAO / "amostra_temperatura.csv"
ANOTACOES = ANOTACAO / "anotacoes_temperatura.csv"
PASTA = RAIZ / "classificacao_temperatura"
SAIDA = PASTA / "referencia_descricoes.csv"
DECIDIDOS = {"anotado", "revisado"}

# Descrições cuja classificação só foi resolvida com informação do artigo original
# (decisão do orientador no passo 1 do guia da etapa 3).
FONTE_EXTERNA = {
    "A0A261GRE4": "doi 10.1002/2211-5463.13906",
    "A1A3T0": "doi 10.1007/s00253-020-11084-y",
    "B3A0L4": "doi 10.1007/s12275-012-1372-6",
}


def ler(caminho):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    amostra, anotacoes = ler(AMOSTRA), ler(ANOTACOES)
    linhas = []
    for descricao in amostra:
        did = descricao["description_id"]
        grupo = [a for a in anotacoes if a["description_id"] == did]
        categorias = sorted({a["tipo_informacao"] for a in grupo if a["status"] in DECIDIDOS})
        pendentes = [a for a in grupo if a["status"] == "pendente"]
        artigo = FONTE_EXTERNA.get(descricao["accession"])
        motivos = []
        if pendentes:
            motivos.append("Anotação pendente: " + "; ".join(
                f"{a['annotation_id'].rsplit(':', 1)[-1]} ({a['observacao']})" for a in pendentes))
        if artigo:
            motivos.append(f"Classificação esclarecida pelo artigo original ({artigo}); "
                           "a informação não aparece no texto do UniProt.")
        uso = "pendente" if pendentes else "fonte_externa" if artigo else "incluir"
        linhas.append({"description_id": did, "categorias_referencia": ";".join(categorias),
                       "uso_na_comparacao": uso, "observacao": " ".join(motivos)})

    PASTA.mkdir(exist_ok=True)
    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["description_id", "categorias_referencia", "uso_na_comparacao", "observacao"])
        w.writeheader()
        w.writerows(linhas)

    contagem = {u: sum(l["uso_na_comparacao"] == u for l in linhas) for u in ("incluir", "pendente", "fonte_externa")}
    print(f"{len(linhas)} descrições: " + ", ".join(f"{n} {u}" for u, n in contagem.items()))
    for l in linhas:
        if l["uso_na_comparacao"] != "incluir":
            print(f"  {l['uso_na_comparacao']:<14} {l['description_id']}")
    print(f"Gravado em {PASTA.name}/{SAIDA.name}")


if __name__ == "__main__":
    main()