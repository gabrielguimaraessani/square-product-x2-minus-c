#!/usr/bin/env python3
"""Q7. Confronta produtos deslocados, fórmulas de Q e interseção de Pell."""
from itertools import combinations
from math import comb, isqrt

LIMITE = 10_000


def primo(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n)+1))


def decompor(n):
    """Devolve s,u em n=s*u² pela maior raiz de um quadrado divisor."""
    for u in range(isqrt(n), 0, -1):
        if n % (u*u) == 0:
            return n//(u*u), u
    raise ValueError("Era esperado um inteiro positivo")


def validar_posicao(p, q, sinal, raiz, classes):
    x = (raiz-1)//2
    c = p*q
    s, u = classes[p, sinal]
    t, v = classes[q, sinal]
    if s != t or raiz != s*u*v or not (v > u > 0 and v % 2 == u % 2 == 1):
        raise ValueError(f"Classe incompatível em {p=}, {q=}, {sinal=}")
    soma, diferenca = (v+u)//2, (v-u)//2
    if sinal == 1:
        previstos = (s*diferenca**2, s*soma**2)
        fatores = (p, q)
    else:
        previstos = (-s*soma**2, -s*diferenca**2)
        fatores = (-q, -p)
    valores = (x*x-c, (x+1)**2-c)
    z = (q-p)//2
    T = x*(x+1)-c
    if valores != previstos or valores[0]*valores[1] != z*z or (T-z, T+z) != fatores:
        raise ValueError(f"Recíproca incorreta em {p=}, {q=}, {sinal=}, {x=}")
    return x


def main():
    primos = [n for n in range(3, LIMITE+1, 2) if primo(n)]
    termos = {1}
    anterior, atual = 1, 13
    while atual <= LIMITE:
        if atual % 12 != 1:
            raise ValueError(f"Resíduo inesperado no termo {atual}")
        termos.add(atual)
        anterior, atual = atual, 14*atual-anterior

    # A lista publicada em A117808 inclui 3. Testamos esse caso sem
    # identificar a lista com a sequência definida pela fórmula.
    produtos = [(2*3+e)*(2*13+e) for e in (1, -1)]
    if 3 in termos or produtos != [189, 125] or any(isqrt(n)**2 == n for n in produtos):
        raise ValueError("O controle da exceção (3,13) falhou")

    classes = {(p, e): decompor(2*p+e) for p in primos for e in (1, -1)}
    contagens = {1: 0, -1: 0}
    simultaneos = []
    for p, q in combinations(primos, 2):
        posicoes = {}
        for e in (1, -1):
            n = (2*p+e)*(2*q+e)
            raiz = isqrt(n)
            if raiz*raiz == n:
                posicoes[e] = validar_posicao(p, q, e, raiz, classes)
                contagens[e] += 1
        ambos = len(posicoes) == 2
        if ambos != (p in termos and q in termos):
            raise ValueError(f"Interseção divergente em {p=}, {q=}")
        if ambos:
            if 13*q < 181*p or ((13*q == 181*p) != ((p, q) == (13, 181))):
                raise ValueError(f"Razão divergente em {p=}, {q=}")
            simultaneos.append((p, q, posicoes[1], posicoes[-1]))
    if (13, 181, 49, 47) not in simultaneos:
        raise ValueError("Faltou a testemunha da razão mínima")
    print("Q7 | VERIFICAÇÃO FINITA | interseção sem impor equilíbrio")
    print(f"OK | primos ímpares até {LIMITE} | {comb(len(primos), 2)} pares")
    print(f"OK | {contagens[1]} superiores | {contagens[-1]} inferiores | {len(simultaneos)} em ambos")
    print("OK | (3,13) | 189 e 125 não quadrados | 3 fora da recorrência")
    print("p q x_superior x_inferior")
    for registro in simultaneos:
        print(*registro)


if __name__ == "__main__":
    main()
