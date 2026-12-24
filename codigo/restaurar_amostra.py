import csv
import hashlib
import json
import random
from collections import defaultdict

from converter import celula
from sortear_avaliacao import AMOSTRA, COLUNAS, CORPUS, GRUPOS, PASTA, QUANTIDADE, SEMENTE


def main():
    if not GRUPOS.exists() or not CORPUS.exists():
        raise SystemExit("grupos_corpus.csv ou corpus.jsonl não encontrado.")
    with open(GRUPOS, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        if not {"description_id", "grupo_id", "situacao_grupo", "selecionado"} <= set(leitor.fieldnames or []):
            raise SystemExit(f"{GRUPOS.name} também está com o cabeçalho alterado: {(leitor.fieldnames or [])[:4]}")
        grupos = list(leitor)
    with open(CORPUS, encoding="utf-8") as f:
        corpus = {l["description_id"]: l for l in map(json.loads, filter(str.strip, f))}

    membros = defaultdict(list)
    for l in grupos:
        if l["situacao_grupo"] == "elegivel":
            membros[l["grupo_id"]].append(l["description_id"])
    gerador = random.Random(SEMENTE)
    sorteados = sorted(gerador.sample(sorted(membros), QUANTIDADE))
    escolhidas = sorted(gerador.choice(sorted(membros[g])) for g in sorteados)

    marcadas = sorted(l["description_id"] for l in grupos if l["selecionado"] == "sim")
    if escolhidas != marcadas:
        raise SystemExit("O sorteio refeito não bate com a coluna selecionado do grupos_corpus.csv. Nada foi gravado.")

    with open(AMOSTRA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows({k: celula(corpus[d][k]) for k in COLUNAS} for d in escolhidas)

    digital = hashlib.sha256(AMOSTRA.read_bytes().replace(b"\r", b"")).hexdigest()
    print(f"Sorteio refeito com semente {SEMENTE}: as {QUANTIDADE} descrições batem com a coluna selecionado.")
    print(f"{PASTA.name}/{AMOSTRA.name} regravado a partir do corpus, sem alterar nenhum texto.")
    print(f"impressão digital (sem \\r): {digital}")


if __name__ == "__main__":
    main()