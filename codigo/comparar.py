"""Compara as previsões do classificador com a referência humana (etapa 3).

Gera classificacao_temperatura/comparacao_descricoes.csv (passo 6 do guia)
e classificacao_temperatura/resumo_classificacao.csv (passo 7),
depois de conferir a estrutura dos arquivos (passo 9).

Etapa 4: a amostra e a pasta (com referência e previsões) podem ser escolhidas
na linha de comando (--amostra e --pasta). Sem argumentos, usa os arquivos da
etapa 3. Os critérios de comparação e as métricas não mudaram.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AMOSTRA = RAIZ / "anotacao_temperatura" / "amostra_temperatura.csv"
PASTA = RAIZ / "classificacao_temperatura"
REFERENCIA = PASTA / "referencia_descricoes.csv"
PREDICOES = PASTA / "predicoes_temperatura.csv"
COMPARACAO = PASTA / "comparacao_descricoes.csv"
RESUMO = PASTA / "resumo_classificacao.csv"

CATEGORIAS = ["temperatura_otima", "atividade_em_temperatura", "estabilidade_termica",
              "condicao_experimental", "outra_informacao"]
SITUACOES = ["com_sugestoes", "parcial", "sem_decisao"]
USOS = ["incluir", "pendente", "fonte_externa"]
COLUNAS = ["description_id", "categorias_referencia", "categorias_previstas", "categorias_corretas",
           "categorias_indevidas", "categorias_omitidas", "situacao_metodo", "uso_na_comparacao", "resultado"]


def ler(caminho, colunas=("description_id",)):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        leitor = csv.DictReader(f)
        faltando = [c for c in colunas if c not in (leitor.fieldnames or [])]
        if faltando:
            raise SystemExit(f"{caminho.parent.name}/{caminho.name} não tem a(s) coluna(s) {', '.join(faltando)}. "
                             f"Cabeçalho encontrado: {leitor.fieldnames}. Se o arquivo foi gerado por um script, "
                             "gere de novo; se foi salvo por uma planilha, ela pode ter trocado o separador.")
        return list(leitor)


def lista(categorias):
    return ";".join(sorted(categorias))


def proporcao(parte, total):
    return round(parte / total, 4) if total else "nao_calculavel"


def conferir(amostra, referencia, predicoes):
    textos = {d["description_id"]: d["text_original"] for d in amostra}
    problemas = []
    ids_ref = [r["description_id"] for r in referencia]
    if sorted(ids_ref) != sorted(textos) or len(set(ids_ref)) != len(ids_ref):
        problemas.append("a referência não tem exatamente uma linha por descrição da amostra")
    if {p["description_id"] for p in predicoes} != set(textos):
        problemas.append("as previsões não cobrem exatamente os identificadores da amostra")
    situacoes = defaultdict(set)
    for p in predicoes:
        situacoes[p["description_id"]].add(p["situacao_metodo"])
        if p["tipo_informacao"] and p["tipo_informacao"] not in CATEGORIAS:
            problemas.append(f"categoria inválida: {p['tipo_informacao']}")
        if p["situacao_metodo"] not in SITUACOES:
            problemas.append(f"situação inválida: {p['situacao_metodo']}")
        if p["tipo_informacao"] and not p["regra_id"]:
            problemas.append(f"sugestão sem regra: {p['description_id']}")
        if p["trecho_evidencia"] and p["trecho_evidencia"] not in textos.get(p["description_id"], ""):
            problemas.append(f"trecho não encontrado no texto: {p['description_id']}")
        if not p["tipo_informacao"] and not p["observacao"]:
            problemas.append(f"linha sem sugestão e sem motivo: {p['description_id']}")
    problemas += [f"situação diferente entre as linhas de {d}" for d, s in situacoes.items() if len(s) > 1]
    for r in referencia:
        if r["uso_na_comparacao"] not in USOS:
            problemas.append(f"uso_na_comparacao inválido: {r['uso_na_comparacao']}")
    if problemas:
        raise SystemExit("Problemas na estrutura dos arquivos:\n- " + "\n- ".join(dict.fromkeys(problemas)))


def main():
    amostra = ler(AMOSTRA, ("description_id", "text_original", "text_normalized"))
    referencia = ler(REFERENCIA, ("description_id", "categorias_referencia", "uso_na_comparacao"))
    predicoes = ler(PREDICOES, ("description_id", "tipo_informacao", "trecho_evidencia", "regra_id",
                                "situacao_metodo", "observacao"))
    conferir(amostra, referencia, predicoes)

    previstas, situacao = defaultdict(set), {}
    for p in predicoes:
        if p["tipo_informacao"]:
            previstas[p["description_id"]].add(p["tipo_informacao"])
        situacao[p["description_id"]] = p["situacao_metodo"]

    linhas = []
    for r in referencia:
        did, uso = r["description_id"], r["uso_na_comparacao"]
        ref = set(filter(None, r["categorias_referencia"].split(";")))
        prev = previstas[did]
        if uso == "incluir":
            corretas, indevidas, omitidas = ref & prev, prev - ref, ref - prev
            resultado = "coincide" if ref == prev else "diverge"
        else:
            corretas = indevidas = omitidas = set()
            resultado = "fora_da_comparacao"
        linhas.append({"description_id": did, "categorias_referencia": lista(ref), "categorias_previstas": lista(prev),
                       "categorias_corretas": lista(corretas), "categorias_indevidas": lista(indevidas),
                       "categorias_omitidas": lista(omitidas), "situacao_metodo": situacao[did],
                       "uso_na_comparacao": uso, "resultado": resultado})

    PASTA.mkdir(exist_ok=True)
    with open(COMPARACAO, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)

    # ---------- resumo (passo 7) ----------
    comparaveis = [l for l in linhas if l["uso_na_comparacao"] == "incluir"]
    n = len(comparaveis)
    resumo = [("descricoes", "total", len(linhas)),
              ("textos_normalizados_distintos", "total", len({d["text_normalized"] for d in amostra})),
              ("descricoes_na_comparacao", "incluir", n)]
    resumo += [("descricoes_fora_da_comparacao", u, sum(l["uso_na_comparacao"] == u for l in linhas))
               for u in ("pendente", "fonte_externa")]
    resumo += [("descricoes_comparaveis_por_situacao", s, sum(l["situacao_metodo"] == s for l in comparaveis))
               for s in SITUACOES]
    if n:
        iguais = sum(l["resultado"] == "coincide" for l in comparaveis)
        cobertas = sum(bool(l["categorias_previstas"]) for l in comparaveis)
        resumo += [("coincidencia_completa_quantidade", "total", iguais),
                   ("coincidencia_completa_proporcao", "total", proporcao(iguais, n)),
                   ("cobertura_quantidade", "total", cobertas),
                   ("cobertura_proporcao", "total", proporcao(cobertas, n))]
        for c in CATEGORIAS:
            def conta(coluna):
                return sum(c in l[coluna].split(";") for l in comparaveis)
            na_ref, prev, certas = conta("categorias_referencia"), conta("categorias_previstas"), conta("categorias_corretas")
            resumo += [("descricoes_na_referencia", c, na_ref), ("previsoes", c, prev), ("corretas", c, certas),
                       ("indevidas", c, conta("categorias_indevidas")), ("omitidas", c, conta("categorias_omitidas")),
                       ("precisao", c, proporcao(certas, prev)), ("revocacao", c, proporcao(certas, na_ref))]
    else:
        resumo.append(("sem_descricoes_comparaveis", "total", "proporcoes_nao_calculadas"))

    with open(RESUMO, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["medida", "categoria_ou_grupo", "valor"])
        w.writerows(resumo)

    for medida, grupo, valor in resumo:
        print(f"{medida:<38} {grupo:<26} {valor}")
    divergentes = [l for l in comparaveis if l["resultado"] == "diverge"]
    print(f"\n{len(divergentes)} descrições divergentes:")
    for l in divergentes:
        print(f"  {l['description_id']} | indevidas: {l['categorias_indevidas'] or '-'} | "
              f"omitidas: {l['categorias_omitidas'] or '-'}")
    print(f"\nGravados {PASTA.name}/{COMPARACAO.name} e {PASTA.name}/{RESUMO.name}")


def argumentos():
    p = argparse.ArgumentParser(description="Compara previsões e referência de uma amostra.")
    p.add_argument("--amostra", default="anotacao_temperatura/amostra_temperatura.csv",
                   help="CSV com as descrições, relativo à raiz do projeto (padrão: amostra da etapa 3)")
    p.add_argument("--pasta", default="classificacao_temperatura",
                   help="pasta com referência e previsões, relativa à raiz do projeto (padrão: pasta da etapa 3)")
    return p.parse_args()


if __name__ == "__main__":
    args = argumentos()
    AMOSTRA = RAIZ / args.amostra
    PASTA = RAIZ / args.pasta
    REFERENCIA = PASTA / "referencia_descricoes.csv"
    PREDICOES = PASTA / "predicoes_temperatura.csv"
    COMPARACAO = PASTA / "comparacao_descricoes.csv"
    RESUMO = PASTA / "resumo_classificacao.csv"
    main()