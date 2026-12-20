#!/usr/bin/env python3
"""Q7 e Q8. Duas enumerações diretas que dispensam o cálculo de partes livres."""
import csv
from itertools import combinations
from math import isqrt
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"


def primo(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def quadrado(n):
    return n >= 0 and isqrt(n) ** 2 == n


def ler(nome):
    with (DADOS / nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def faixas():
    fonte = ler("dois_lados.csv")
    controle = ler("censo_mais.csv")
    for bits in range(8, 13):
        impares = range(2**(bits - 1) + 1, 2**bits, 2)
        primos = [p for p in impares if primo(p)]
        for nome in ("inteira", "piso"):
            selecionados = [p for p in primos if nome == "inteira" or p*p >= 2**(2*bits - 1)]
            pares = acima = abaixo = intersecao = uniao = 0
            for p, q in combinations(selecionados, 2):
                positivo = quadrado((2*p + 1) * (2*q + 1))
                negativo = quadrado((2*p - 1) * (2*q - 1))
                pares += 1
                acima += positivo
                abaixo += negativo
                intersecao += positivo and negativo
                uniao += positivo or negativo
            resultado = [len(selecionados), pares, acima, abaixo, intersecao, uniao]
            chaves = ["primos", "pares", "acima", "abaixo", "ambos", "uniao"]
            esperado = [[int(r[k]) for k in chaves] for r in fonte
                        if int(r["bits"]) == bits and r["faixa"] == nome]
            if [resultado] != esperado:
                raise ValueError(f"fonte 39 | {bits=} {nome=} {resultado=} {esperado=}")
            print(bits, nome, pares, acima, abaixo, intersecao, uniao)
        # Controle unilateral de fonte 249 para a população de ímpares, sem crivo.
        positivos = sum(quadrado((2*n + 1) * (2*m + 1)) for n, m in combinations(impares, 2))
        referencia = [int(r["pares_sim"]) for r in controle
                      if int(r["bits"]) == bits and r["conjunto"] == "impares"]
        if [positivos] != referencia:
            raise ValueError(f"fonte 249 | {bits=} {positivos=} {referencia=}")


def enumerar(p, q):
    """Testa Q(x)Q(x+1) antes de consultar as fórmulas de (2p±1)(2q±1)."""
    c = p * q
    posicoes = {1: [], -1: []}
    x = 0
    # Se |T-z| e |T+z| têm produto c, a soma é no máximo c+1.
    while 2 * x * (x + 1) <= 3 * c + 1:
        a = x*x - c
        b = (x + 1)**2 - c
        produto = a * b
        if quadrado(produto):
            z = isqrt(produto)
            t = x * (x + 1) - c
            fatores = (t - z, t + z)
            if fatores not in ((1, c), (-c, -1)):
                sinal = 1 if a > 0 else -1
                previsto = (p, q) if sinal == 1 else (-q, -p)
                if fatores != previsto or 2*z != q-p or b*sinal <= 0:
                    raise ValueError(f"Sinal ou fatores incorretos em {p=}, {q=}, {x=}")
                posicoes[sinal].append(x)
            inverso = -x - 1
            if (inverso**2 - c, (inverso + 1)**2 - c, inverso*(inverso + 1) - c) != (b, a, t):
                raise ValueError(f"Reflexão incorreta em {p=}, {q=}, {x=}")
        x += 1
    return x, posicoes


def posicoes_ate_257():
    primos = [n for n in range(3, 257 + 1) if primo(n)]
    pares = visitadas = acima = abaixo = 0
    duplos = []
    for p, q in combinations(primos, 2):
        tamanho, posicoes = enumerar(p, q)
        pares += 1
        visitadas += tamanho
        for sinal in (1, -1):
            produto = (2*p + sinal) * (2*q + sinal)
            previstas = [(isqrt(produto) - 1) // 2] if quadrado(produto) else []
            if posicoes[sinal] != previstas:
                raise ValueError(f"Posições divergentes em {p=}, {q=}, {sinal=}, {posicoes=}")
        if q < 2*p and posicoes[1] and posicoes[-1]:
            raise ValueError(f"Sinais simultâneos em {p=}, {q=}")
        if posicoes[1] and posicoes[-1]:
            duplos.append((p, q, posicoes[1][0], posicoes[-1][0]))
        acima += len(posicoes[1])
        abaixo += len(posicoes[-1])
    if (pares, visitadas, acima, abaixo) != (1431, 176730, 12, 22):
        raise ValueError(f"fonte 41, p. 2 | {pares=} {visitadas=} {acima=} {abaixo=}")
    print(f"OK | fonte 41 | primos ímpares até 257 | {pares} pares | {visitadas} posições")
    print(f"OK | posições não triviais | {acima} superiores | {abaixo} inferiores")
    if duplos != [(13, 181, 49, 47)]:
        raise ValueError(f"Interseção divergente até 257 | {duplos=}")
    print(f"OK | ambos apenas em (13,181) | {acima+abaixo-len(duplos)} pares na união")


def main():
    print("Q7–Q8 | VERIFICAÇÃO FINITA | produtos diretos")
    print("bits faixa pares acima abaixo ambos uniao")
    faixas()
    print("OK | fonte 39 e controle de ímpares de fonte 249 até 12 bits")
    posicoes_ate_257()


if __name__ == "__main__":
    main()
