import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "avaliacao_temperatura"
REVISAO = PASTA / "revisao"
AMOSTRA_REVISAO = REVISAO / "amostra_revisao.csv"
ANOTACOES_ALUNO = PASTA / "anotacoes_iniciais.csv"
ANOTACOES_REVISOR = REVISAO / "anotacoes_revisor.csv"
SAIDA = REVISAO / "concordancia.csv"
COLUNAS_ANOTACAO = ["annotation_id", "description_id", "tipo_informacao", "trecho_evidencia", "status", "observacao"]
COLUNAS = ["description_id", "categorias_aluno", "categorias_revisor", "resultado", "observacao"]
CATEGORIAS = {"temperatura_otima", "atividade_em_temperatura", "estabilidade_termica",
              "condicao_experimental", "outra_informacao", "indefinida"}
STATUS = {"anotado", "pendente"}


def ler_csv(caminho, colunas=None):
    if not caminho.exists():
        raise SystemExit(f"{caminho.parent.name}/{caminho.name} não encontrado.")
    with open(caminho, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        if colunas and leitor.fieldnames != colunas:
            raise SystemExit(f"{caminho.name} não tem as colunas esperadas.\n"
                             f"Encontrado: {leitor.fieldnames}\nEsperado:   {colunas}")
        return list(leitor)


def conferir(nome, anotacoes, textos):
    problemas = []
    for a in anotacoes:
        d = a["description_id"]
        if d not in textos:
            problemas.append(f"{a['annotation_id']}: descrição fora das 30 da revisão")
        elif a["trecho_evidencia"] not in textos[d] or not a["trecho_evidencia"].strip():
            problemas.append(f"{a['annotation_id']}: trecho não encontrado no texto")
        if not re.fullmatch(re.escape(d) + r":a\d{2}", a["annotation_id"]):
            problemas.append(f"{a['annotation_id']}: identificador fora do padrão")
        if a["tipo_informacao"] not in CATEGORIAS:
            problemas.append(f"{a['annotation_id']}: categoria inválida ({a['tipo_informacao']})")
        if a["status"] not in STATUS:
            problemas.append(f"{a['annotation_id']}: status inválido ({a['status']})")
    faltando = sorted(set(textos) - {a["description_id"] for a in anotacoes})
    problemas += [f"{d}: sem anotação" for d in faltando]
    if problemas:
        raise SystemExit(f"{nome} tem problemas; nada foi gravado:\n  " + "\n  ".join(problemas))


def categorias(anotacoes, d):
    grupo = [a for a in anotacoes if a["description_id"] == d]
    return sorted({a["tipo_informacao"] for a in grupo}), any(a["status"] == "pendente" for a in grupo)


def main():
    amostra = ler_csv(AMOSTRA_REVISAO)
    textos = {l["description_id"]: l["text_original"] for l in amostra}
    aluno = [a for a in ler_csv(ANOTACOES_ALUNO, COLUNAS_ANOTACAO) if a["description_id"] in textos]
    revisor = ler_csv(ANOTACOES_REVISOR, COLUNAS_ANOTACAO)
    if not revisor:
        raise SystemExit(f"{ANOTACOES_REVISOR.name} ainda está vazia. Nada foi gravado.")
    conferir(ANOTACOES_ALUNO.name, aluno, textos)
    conferir(ANOTACOES_REVISOR.name, revisor, textos)

    linhas = []
    for d in sorted(textos):
        cat_aluno, pend_aluno = categorias(aluno, d)
        cat_revisor, pend_revisor = categorias(revisor, d)
        if pend_aluno or pend_revisor:
            quem = " e ".join(n for n, p in (("aluno", pend_aluno), ("revisor", pend_revisor)) if p)
            resultado, observacao = "pendente", f"anotação pendente na leitura do {quem}"
        else:
            resultado = "coincide" if cat_aluno == cat_revisor else "diverge"
            observacao = ""
        linhas.append({"description_id": d, "categorias_aluno": ";".join(cat_aluno),
                       "categorias_revisor": ";".join(cat_revisor), "resultado": resultado,
                       "observacao": observacao})

    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)

    total = {r: sum(l["resultado"] == r for l in linhas) for r in ("coincide", "diverge", "pendente")}
    comparaveis = total["coincide"] + total["diverge"]
    proporcao = f"{total['coincide'] / comparaveis:.4f}" if comparaveis else "nao_calculavel"
    print(f"{len(linhas)} descrições: {total['coincide']} coincide, {total['diverge']} diverge, "
          f"{total['pendente']} pendente")
    print(f"proporção de coincidência entre as descrições sem pendência: {proporcao} "
          f"({total['coincide']} de {comparaveis})")
    for l in linhas:
        if l["resultado"] != "coincide":
            print(f"  {l['resultado']:<9} {l['description_id']} | aluno: {l['categorias_aluno'] or '-'} | "
                  f"revisor: {l['categorias_revisor'] or '-'}")
    print(f"Gravado em {PASTA.name}/{REVISAO.name}/{SAIDA.name}")


if __name__ == "__main__":
    main()