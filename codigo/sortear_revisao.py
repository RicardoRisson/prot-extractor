import csv
import platform
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "avaliacao_temperatura"
AMOSTRA = PASTA / "amostra_avaliacao.csv"
REVISAO = PASTA / "revisao"
AMOSTRA_REVISAO = REVISAO / "amostra_revisao.csv"
ANOTACOES_REVISOR = REVISAO / "anotacoes_revisor.csv"
SEMENTE = 1043
QUANTIDADE = 30
COLUNAS_ANOTACAO = ["annotation_id", "description_id", "tipo_informacao", "trecho_evidencia", "status", "observacao"]


def main():
    for caminho in (AMOSTRA_REVISAO, ANOTACOES_REVISOR):
        if caminho.exists():
            raise SystemExit(f"{REVISAO.name}/{caminho.name} já existe. Nada foi alterado, "
                             "porque o sorteio da revisão não deve ser refeito.")
    if not AMOSTRA.exists():
        raise SystemExit(f"{PASTA.name}/{AMOSTRA.name} não encontrado. Rode antes o sortear_avaliacao.py.")
    with open(AMOSTRA, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        colunas, amostra = leitor.fieldnames, list(leitor)
    if len(amostra) != 100 or len({l["description_id"] for l in amostra}) != 100:
        raise SystemExit(f"{AMOSTRA.name} deveria ter 100 descrições diferentes. Nada foi gravado.")

    ids = sorted(l["description_id"] for l in amostra)
    sorteados = sorted(random.Random(SEMENTE).sample(ids, QUANTIDADE))
    por_id = {l["description_id"]: l for l in amostra}

    REVISAO.mkdir(exist_ok=True)
    with open(AMOSTRA_REVISAO, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colunas)
        w.writeheader()
        w.writerows(por_id[d] for d in sorteados)
    with open(ANOTACOES_REVISOR, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(COLUNAS_ANOTACAO)

    for d in sorteados:
        print(d)
    print(f"{QUANTIDADE} de {len(ids)} descrições sorteadas com semente {SEMENTE} (Python {platform.python_version()}).")
    print(f"Gravados {PASTA.name}/{REVISAO.name}/{AMOSTRA_REVISAO.name} e "
          f"{PASTA.name}/{REVISAO.name}/{ANOTACOES_REVISOR.name} (vazia, só com o cabeçalho).")


if __name__ == "__main__":
    main()