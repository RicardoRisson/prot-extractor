import csv
import json
import re
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CORPUS = RAIZ / "resultados_json" / "corpus.jsonl"
DESENVOLVIMENTO = RAIZ / "anotacao_temperatura" / "amostra_temperatura.csv"
PASTA = RAIZ / "avaliacao_temperatura"
SAIDA = PASTA / "grupos_corpus.csv"
CATEGORIA = "temperature_dependence"
COLUNAS = ["description_id", "accession", "grupo_id", "texto_agrupamento", "situacao_grupo", "selecionado"]

CITACAO = re.compile(r"\((?:PubMed:|By similarity|Ref\.)[^)]*\)")
NUMERO = re.compile(r"(?<![^\W_])(?<!\d\.)\d+(?:\.\d+)?(?![^\W_])(?!\.\d)")
SEPARADOR = re.compile(r"[\W_]+")


def texto_agrupamento(texto):
    t = CITACAO.sub(" ", texto).lower()
    t = NUMERO.sub("num", t)
    return " ".join(SEPARADOR.sub(" ", t).split())


def trigramas(texto):
    p = texto.split()
    return frozenset(tuple(p[i:i + 3]) for i in range(len(p) - 2))


def semelhantes(a, b):
    # Jaccard >= 0,85, calculado com inteiros para evitar arredondamento
    return 100 * len(a & b) >= 85 * len(a | b)


class Conjuntos:
    def __init__(self, itens):
        self.pai = {i: i for i in itens}

    def raiz(self, i):
        while self.pai[i] != i:
            self.pai[i] = self.pai[self.pai[i]]
            i = self.pai[i]
        return i

    def unir(self, a, b):
        ra, rb = self.raiz(a), self.raiz(b)
        if ra != rb:
            self.pai[max(ra, rb)] = min(ra, rb)


def main():
    for caminho in (CORPUS, DESENVOLVIMENTO):
        if not caminho.exists():
            raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(CORPUS, encoding="utf-8") as f:
        descricoes = sorted((l for l in map(json.loads, filter(str.strip, f)) if l["property_type"] == CATEGORIA),
                            key=lambda l: l["description_id"])
    with open(DESENVOLVIMENTO, newline="", encoding="utf-8") as f:
        desenvolvimento = {l["description_id"] for l in csv.DictReader(f)}
    ids = [d["description_id"] for d in descricoes]
    if len(set(ids)) != len(ids):
        raise SystemExit("description_id repetido no corpus.")
    faltando = desenvolvimento - set(ids)
    if faltando:
        raise SystemExit(f"{len(faltando)} descrições do desenvolvimento não estão no corpus (ex.: {min(faltando)}).")

    textos = {d["description_id"]: texto_agrupamento(d["text_original"]) for d in descricoes}
    conjuntos = Conjuntos(ids)

    primeiro_da_proteina, primeiro_do_texto = {}, {}
    for d in descricoes:
        did = d["description_id"]
        conjuntos.unir(did, primeiro_da_proteina.setdefault(d["accession"], did))
        conjuntos.unir(did, primeiro_do_texto.setdefault(textos[did], did))

    distintos = sorted((t, trigramas(t)) for t in primeiro_do_texto if len(t.split()) >= 3)
    distintos.sort(key=lambda x: len(x[1]))
    pares_jaccard = 0
    for i, (texto_a, tri_a) in enumerate(distintos):
        for texto_b, tri_b in distintos[i + 1:]:
            if 100 * len(tri_a) < 85 * len(tri_b):
                break
            if semelhantes(tri_a, tri_b):
                conjuntos.unir(primeiro_do_texto[texto_a], primeiro_do_texto[texto_b])
                pares_jaccard += 1

    membros = defaultdict(list)
    for did in ids:
        membros[conjuntos.raiz(did)].append(did)
    grupos = sorted(membros.values(), key=min)
    grupo_de, situacao_de = {}, {}
    for n, grupo in enumerate(grupos, 1):
        gid = f"G{n:04d}"
        situacao = "excluido_por_desenvolvimento" if desenvolvimento & set(grupo) else "elegivel"
        for did in grupo:
            grupo_de[did], situacao_de[did] = gid, situacao

    linhas = [{"description_id": d["description_id"], "accession": d["accession"],
               "grupo_id": grupo_de[d["description_id"]], "texto_agrupamento": textos[d["description_id"]],
               "situacao_grupo": situacao_de[d["description_id"]], "selecionado": ""} for d in descricoes]

    if SAIDA.exists():
        with open(SAIDA, newline="", encoding="utf-8") as f:
            existente = list(csv.DictReader(f))
        chaves = COLUNAS[:-1]
        if [{k: l[k] for k in chaves} for l in existente] == [{k: l[k] for k in chaves} for l in linhas]:
            print(f"{PASTA.name}/{SAIDA.name} já existe e o agrupamento refeito é idêntico. Nada foi alterado.")
        else:
            raise SystemExit(f"{PASTA.name}/{SAIDA.name} já existe e o agrupamento refeito é diferente. "
                             "Nada foi alterado; confira antes de continuar.")
    else:
        PASTA.mkdir(exist_ok=True)
        with open(SAIDA, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUNAS)
            w.writeheader()
            w.writerows(linhas)
        print(f"Gravado em {PASTA.name}/{SAIDA.name}")

    excluidos = [g for g in grupos if desenvolvimento & set(g)]
    elegiveis = [g for g in grupos if not desenvolvimento & set(g)]
    print(f"descrições de temperatura: {len(descricoes)}")
    print(f"proteínas distintas: {len(primeiro_da_proteina)}")
    print(f"textos de agrupamento distintos: {len(primeiro_do_texto)}")
    print(f"pares de textos distintos ligados por Jaccard >= 0,85: {pares_jaccard}")
    print(f"grupos: {len(grupos)}")
    print(f"grupos excluídos por desenvolvimento: {len(excluidos)} ({sum(map(len, excluidos))} descrições)")
    print(f"grupos elegíveis: {len(elegiveis)} ({sum(map(len, elegiveis))} descrições)")
    print(f"maior grupo: {max(map(len, grupos))} descrições")
    if len(elegiveis) < 100:
        print("Atenção: há menos de 100 grupos elegíveis. O guia pede para avisar o orientador antes do sorteio.")


if __name__ == "__main__":
    main()