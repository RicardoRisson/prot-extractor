import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "avaliacao_temperatura"
AMOSTRA = PASTA / "amostra_avaliacao.csv"
GRUPOS = PASTA / "grupos_corpus.csv"
ANOTACOES = PASTA / "anotacoes_iniciais.csv"
REVISAO = PASTA / "revisao" / "amostra_revisao.csv"
COLUNAS = ["annotation_id", "description_id", "tipo_informacao", "trecho_evidencia", "status", "observacao"]
CATEGORIAS = ["temperatura_otima", "atividade_em_temperatura", "estabilidade_termica",
              "condicao_experimental", "outra_informacao", "indefinida"]
STATUS = ["anotado", "pendente"]


def ler_csv(caminho):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        return leitor.fieldnames or [], list(leitor)


def resultado(nome, ids):
    return f"{nome}: ok" if not ids else f"{nome}: falhou em {len(ids)} (ex.: {', '.join(map(str, ids[:3]))})"


def main():
    _, amostra = ler_csv(AMOSTRA)
    _, grupos = ler_csv(GRUPOS)
    _, revisao = ler_csv(REVISAO)
    colunas, anotacoes = ler_csv(ANOTACOES)
    if colunas != COLUNAS:
        dica = " O arquivo foi salvo com BOM; salve de novo como UTF-8 sem BOM." if colunas and \
            colunas[0].startswith("\ufeff") else " Confira se o separador é vírgula e se não há espaços nos nomes."
        raise SystemExit(f"{ANOTACOES.name} não tem as colunas esperadas.\nEncontrado: {colunas}\n"
                         f"Esperado:   {COLUNAS}\n{dica.strip()}")

    textos = {l["description_id"]: l["text_original"] for l in amostra}
    selecionados = {l["description_id"] for l in grupos if l["selecionado"] == "sim"}
    na_revisao = {l["description_id"] for l in revisao}

    por_descricao = defaultdict(list)
    for a in anotacoes:
        por_descricao[a["description_id"]].append(a)
    fora_de_ordem = []
    for d, grupo in por_descricao.items():
        grupo = sorted(grupo, key=lambda a: a["annotation_id"])
        numeros = [a["annotation_id"].rsplit(":", 1)[-1] for a in grupo]
        posicoes = [textos.get(d, "").find(a["trecho_evidencia"]) for a in grupo]
        if numeros != [f"a{i:02d}" for i in range(1, len(grupo) + 1)] or posicoes != sorted(posicoes):
            fora_de_ordem.append(d)
    repetidas = Counter((a["description_id"], a["tipo_informacao"], a["trecho_evidencia"]) for a in anotacoes)

    texto = ["VERIFICAÇÃO DA ANOTAÇÃO INICIAL",
             f"{len(amostra)} descrições na amostra e {len(anotacoes)} anotações", "",
             f"amostra com 100 descrições, iguais às marcadas no grupos_corpus.csv: "
             f"{'ok' if len(textos) == 100 and set(textos) == selecionados else 'falhou'}",
             resultado("annotation_id únicos", [i for i, n in Counter(a["annotation_id"] for a in anotacoes).items()
                                                if n > 1]),
             resultado("description_id existente na amostra",
                       [a["annotation_id"] for a in anotacoes if a["description_id"] not in textos]),
             resultado("annotation_id igual ao description_id seguido de :aNN",
                       [a["annotation_id"] for a in anotacoes
                        if not re.fullmatch(re.escape(a["description_id"]) + r":a\d{2}", a["annotation_id"])]),
             resultado("numeração em sequência e na ordem do texto", fora_de_ordem),
             resultado("toda descrição da amostra com pelo menos uma anotação",
                       [d for d in textos if d not in por_descricao]),
             resultado("categoria válida", [a["annotation_id"] for a in anotacoes
                                            if a["tipo_informacao"] not in CATEGORIAS]),
             resultado("status anotado ou pendente (revisado não vale na anotação inicial)",
                       [a["annotation_id"] for a in anotacoes if a["status"] not in STATUS]),
             resultado("trecho encontrado literalmente no text_original",
                       [a["annotation_id"] for a in anotacoes if not a["trecho_evidencia"].strip()
                        or a["trecho_evidencia"] not in textos.get(a["description_id"], "")]),
             resultado("sem linhas repetidas por engano", [k[0] for k, n in repetidas.items() if n > 1]),
             resultado("pendente e outra_informacao com observação",
                       [a["annotation_id"] for a in anotacoes if not a["observacao"].strip()
                        and (a["status"] == "pendente" or a["tipo_informacao"] == "outra_informacao")]),
             resultado("indefinida sempre como pendente",
                       [a["annotation_id"] for a in anotacoes
                        if a["tipo_informacao"] == "indefinida" and a["status"] != "pendente"])]

    categorias = Counter(a["tipo_informacao"] for a in anotacoes)
    status = Counter(a["status"] for a in anotacoes)
    pendentes = [a for a in anotacoes if a["status"] == "pendente"]
    texto += ["", "anotações por categoria: " + ", ".join(f"{categorias[c]} {c}" for c in CATEGORIAS),
              "anotações por status: " + ", ".join(f"{status[s]} {s}" for s in STATUS),
              f"descrições com pendência: {len({a['description_id'] for a in pendentes})}"]
    if pendentes:
        texto.append("\nPENDÊNCIAS (as marcadas com * estão entre as 30 da revisão e só são discutidas "
                     "depois da leitura do revisor)")
        for a in pendentes:
            marca = "*" if a["description_id"] in na_revisao else " "
            texto.append(f"{marca} {a['annotation_id']} | {a['tipo_informacao']} | {a['observacao']}")

    print("\n".join(texto))
    falhas = [linha for linha in texto if ": falhou" in linha]
    if falhas:
        raise SystemExit(f"\n{len(falhas)} verificações falharam.")


if __name__ == "__main__":
    main()