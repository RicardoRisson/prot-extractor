import argparse
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "avaliacao_temperatura"
AMOSTRA = PASTA / "amostra_avaliacao.csv"
ANOTACOES = PASTA / "anotacoes_temperatura.csv"
DECISOES = PASTA / "decisoes_descricoes.csv"
SAIDA = PASTA / "referencia_descricoes.csv"
COLUNAS_DECISOES = ["description_id", "uso_na_comparacao", "motivo", "fonte", "responsavel"]
COLUNAS = ["description_id", "categorias_referencia", "uso_na_comparacao", "observacao"]
USOS = ["incluir", "pendente", "fonte_externa"]
DECIDIDOS = {"anotado", "revisado"}
ANOTADOR = "Ricardo Risson Machado"


def ler_csv(caminho, colunas=None):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        if colunas and leitor.fieldnames != colunas:
            raise SystemExit(f"{caminho.name} não tem as colunas esperadas.\n"
                             f"Encontrado: {leitor.fieldnames}\nEsperado:   {colunas}")
        return list(leitor)


def pendencias(anotacoes, d):
    return [a for a in anotacoes if a["description_id"] == d and a["status"] == "pendente"]


def criar_modelo(ids, anotacoes):
    if DECISOES.exists():
        raise SystemExit(f"{DECISOES.name} já existe. Nada foi alterado.")
    linhas = []
    for d in ids:
        pend = pendencias(anotacoes, d)
        motivo = "; ".join(f"{a['annotation_id'].rsplit(':', 1)[-1]}: {a['observacao']}" for a in pend)
        linhas.append({"description_id": d, "uso_na_comparacao": "pendente" if pend else "incluir",
                       "motivo": motivo, "fonte": "", "responsavel": ANOTADOR})
    with open(DECISOES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS_DECISOES)
        w.writeheader()
        w.writerows(linhas)
    print(f"{DECISOES.name} criado com {len(linhas)} linhas: "
          f"{sum(l['uso_na_comparacao'] == 'pendente' for l in linhas)} pendente, o resto incluir. "
          "Ajuste uso, motivo, fonte e responsável conforme as decisões.")


def gerar(ids, anotacoes):
    decisoes = ler_csv(DECISOES, COLUNAS_DECISOES)
    por_id = {l["description_id"]: l for l in decisoes}
    problemas = []
    if sorted(por_id) != ids or len(decisoes) != len(ids):
        problemas.append("a tabela de decisões não tem exatamente uma linha para cada uma das 100 descrições")
    for l in decisoes:
        d, uso = l["description_id"], l["uso_na_comparacao"]
        if uso not in USOS:
            problemas.append(f"{d}: uso_na_comparacao inválido ({uso})")
        if uso in ("pendente", "fonte_externa") and not l["motivo"].strip():
            problemas.append(f"{d}: {uso} sem motivo")
        if uso == "fonte_externa" and not l["fonte"].strip():
            problemas.append(f"{d}: fonte_externa sem fonte")
        if not l["responsavel"].strip():
            problemas.append(f"{d}: sem responsável")
        if pendencias(anotacoes, d) and uso != "pendente":
            problemas.append(f"{d}: tem anotação pendente, mas a decisão é {uso}")
    for d in ids:
        if not any(a["description_id"] == d for a in anotacoes):
            problemas.append(f"{d}: sem anotação")
    if problemas:
        raise SystemExit("Problemas encontrados; nada foi gravado:\n  " + "\n  ".join(problemas))

    linhas = []
    for d in ids:
        decisao = por_id[d]
        cats = sorted({a["tipo_informacao"] for a in anotacoes
                       if a["description_id"] == d and a["status"] in DECIDIDOS})
        observacao = decisao["motivo"].strip()
        if decisao["fonte"].strip():
            observacao = f"{observacao} (fonte: {decisao['fonte'].strip()})".strip()
        linhas.append({"description_id": d, "categorias_referencia": ";".join(cats),
                       "uso_na_comparacao": decisao["uso_na_comparacao"], "observacao": observacao})
    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)

    contagem = {u: sum(l["uso_na_comparacao"] == u for l in linhas) for u in USOS}
    print(f"{len(linhas)} descrições: " + ", ".join(f"{n} {u}" for u, n in contagem.items()))
    for l in linhas:
        if l["uso_na_comparacao"] != "incluir":
            print(f"  {l['uso_na_comparacao']:<14} {l['description_id']}")
    print(f"Gravado em {PASTA.name}/{SAIDA.name}")


def main():
    p = argparse.ArgumentParser(description="Tabela de decisões e referência por descrição da etapa 4.")
    p.add_argument("--modelo", action="store_true",
                   help="cria decisoes_descricoes.csv a partir das anotações, para ser ajustado à mão")
    args = p.parse_args()
    ids = sorted(l["description_id"] for l in ler_csv(AMOSTRA))
    anotacoes = ler_csv(ANOTACOES)
    if args.modelo:
        criar_modelo(ids, anotacoes)
    else:
        gerar(ids, anotacoes)


if __name__ == "__main__":
    main()