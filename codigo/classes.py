#!/usr/bin/env python3
"""Q8. Recalcula as tabelas fonte 39 e fonte 249, sem ler nem rodar geradores antigos."""
import csv
from array import array
from collections import Counter
from math import comb, isqrt
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"
BITS = range(8, 25)
LIMITE = 1 << max(BITS)


def crivo():
    primo = bytearray(b"\x01") * LIMITE
    primo[0] = primo[1] = 0
    for d in range(2, isqrt(LIMITE - 1) + 1):
        if primo[d]:
            multiplos = range(d * d, LIMITE, d)
            primo[d*d::d] = bytes(len(multiplos))
    return primo


def maiores_raizes():
    """No índice i fica o maior r com r² dividindo 2i+1."""
    raiz = array("H", [1]) * LIMITE
    for r in range(3, isqrt(2 * LIMITE - 1) + 1, 2):
        passo = r * r
        inicio = (passo - 1) // 2
        # A última escrita vence. É indispensável passar também pelos r compostos.
        tamanho = len(range(inicio, LIMITE, passo))
        raiz[inicio::passo] = array("H", [r]) * tamanho
    return raiz


def parte(raiz, i):
    return (2 * i + 1) // (raiz[i] ** 2)


def estatisticas(tamanhos, classe_tres):
    """Dados de fonte 249. A classe 3 é a testemunha de máximo indicada na fonte."""
    pares = classes = elementos = 0
    maior = 1
    for m in tamanhos:
        if m >= 2:
            pares += comb(m, 2)
            classes += 1
            elementos += m
            maior = max(maior, m)
    if classe_tres != maior:
        raise ValueError(f"A classe 3 tem tamanho {classe_tres}, máximo {maior}")
    return [pares, classes, elementos, maior, 3]


def tabela_primos(lista, raiz, comparar_controle):
    mais = Counter(parte(raiz, p) for p in lista)
    if comparar_controle:
        positivas = estatisticas(mais.values(), mais[3])
    else:
        positivas = [sum(comb(m, 2) for m in mais.values())]
    repetidas = {s for s, m in mais.items() if m > 1}
    del mais
    menos = Counter(parte(raiz, p - 1) for p in lista)
    abaixo = sum(comb(m, 2) for m in menos.values())
    del menos
    # Cada interseção exige repetição da classe positiva. Contamos os pares
    # de classes sem impor disjunção e sem somar por independência.
    duplas = Counter()
    for p in lista:
        superior = parte(raiz, p)
        if superior in repetidas:
            duplas[superior, parte(raiz, p - 1)] += 1
    ambos = sum(comb(m, 2) for m in duplas.values())
    return positivas, abaixo, ambos


def controle_impares(inicio, fim, raiz):
    """No controle de fonte 249, 2n+1 = s u² e n ímpar equivalem a s ≡ 3 mod 4 e u ímpar."""
    def quantidade(s):
        # u positivo e ímpar, com 2*inicio < s*u² < 2*fim.
        ate_fim = isqrt((2 * fim - 1) // s)
        antes = isqrt((2 * inicio) // s)
        return (ate_fim + 1) // 2 - (antes + 1) // 2

    # Um par requer ao menos um u >= 3. Classes maiores só podem ser unitárias.
    candidatos = range(3, (2 * fim - 1) // (3 * 3) + 1, 4)
    tamanhos = (quantidade(s) for s in candidatos if raiz[s // 2] == 1)
    return estatisticas(tamanhos, quantidade(3))


def conferir_tabela(arquivo, linhas):
    with (DADOS / arquivo).open(encoding="utf-8", newline="") as f:
        fonte = list(csv.reader(f))
    if len(fonte) != len(linhas):
        raise ValueError(f"{arquivo} | quantidade de linhas diferente")
    for posicao, (original, calculada) in enumerate(zip(fonte, linhas), start=1):
        if original != list(map(str, calculada)):
            raise ValueError(f"{arquivo}, linha {posicao} | {original=} | {calculada=}")


def main():
    primo = crivo()
    raiz = maiores_raizes()
    bilateral = [["bits", "faixa", "primos", "pares", "acima", "abaixo", "ambos", "uniao"]]
    unilateral = [["bits", "conjunto", "elementos", "pares_total", "pares_sim",
                   "classes_com_par", "elementos_com_par", "max_classe", "exemplo_maior_classe"]]
    for b in BITS:
        inicio, fim = 1 << (b - 1), 1 << b
        faixa = [n for n in range(inicio + 1, fim, 2) if primo[n]]
        piso = [p for p in faixa if p * p >= 1 << (2 * b - 1)]
        for nome, lista in (("inteira", faixa), ("piso", piso)):
            positivas, abaixo, ambos = tabela_primos(lista, raiz, nome == "inteira")
            acima = positivas[0]
            n = len(lista)
            bilateral.append([b, nome, n, comb(n, 2), acima, abaixo, ambos, acima + abaixo - ambos])
            if nome == "inteira":
                unilateral.append([b, "primos", n, comb(n, 2), *positivas])
        impares = (fim - inicio) // 2
        unilateral.append([b, "impares", impares, comb(impares, 2),
                           *controle_impares(inicio, fim, raiz)])
    conferir_tabela("dois_lados.csv", bilateral)
    conferir_tabela("censo_mais.csv", unilateral)
    print("Q8 | VERIFICAÇÃO FINITA | classes de partes livres")
    for linha in bilateral:
        print(",".join(map(str, linha)))
    print("OK | fonte 39 | todos os campos das duas faixas de 8 a 24 bits")
    print("OK | fonte 249 | somente o sinal positivo, primos e controle de ímpares")
    for linha in (unilateral[0], *unilateral[-2:]):
        print(",".join(map(str, linha)))


if __name__ == "__main__":
    main()
