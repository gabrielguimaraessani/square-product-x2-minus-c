#!/usr/bin/env python3
"""Controles finitos do Teorema 8. Não implementa o crivo de Ford."""
from itertools import combinations
from math import gcd, isqrt

PARAMETROS = tuple(range(251, 350, 2))
EXEMPLOS = (3, 5, 7, 13, 101, 251, 349)


def conferir(condicao, caso):
    if not condicao:
        raise ValueError(f"Falha na verificação de {caso}")


def primo(n):
    if n <= 2 or n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, isqrt(n) + 1, 2))


def parte_livre(n):
    conferir(n > 0, n)
    d = 2
    while d*d <= n:
        while n % (d*d) == 0:
            n //= d*d
        d += 1
    return n


def forma(R, u, n):
    return R*R*u*u*n + (R*u*u - 1)//2


def residuo(R, l):
    if l == 2:
        return ((3 - R)//2) % 2
    if l == R:
        return 0
    return -pow(2*R, -1, l) % l


def verificar_familia(R, primos):
    for u in PARAMETROS:
        a, b = R*R*u*u, (R*u*u - 1)//2
        conferir(a > 0 and gcd(a, b) == 1, (R, u))
        for n in range(-4, 5):
            M = R*(2*R*n + 1)
            conferir(M % 2 == u % 2 == 1 and 2*forma(R, u, n) == M*u*u - 1, (R, u, n))
    for u, v in combinations(PARAMETROS, 2):
        det = R*R*u*u*forma(R, v, 0) - R*R*v*v*forma(R, u, 0)
        conferir(2*det == R*R*(v*v - u*u) > 0, (R, u, v))
    comum, modulo = 0, 1
    for l in primos:
        n = residuo(R, l)
        M = R*(2*R*n + 1)
        conferir(M % 4 == 3 if l == 2 else M % l == 0, (R, l, n))
        for u in PARAMETROS:
            valor = forma(R, u, n)
            conferir(valor % l != 0, (R, l, u))
            if l > 2:
                conferir((2*valor + 1) % l == 0, (R, l, u))
        # TCR incremental para os primos até 47, incluindo a classe de paridade.
        if l <= 47:
            comum += modulo * ((n - comum) * pow(modulo, -1, l) % l)
            modulo *= l
    for l in primos:
        if l <= 47:
            conferir(comum % l == residuo(R, l), ("TCR", R, l))
    conferir(all(gcd(forma(R, u, comum), modulo) == 1 for u in PARAMETROS), ("TCR", R))


def exemplo(R):
    # Primeiro n positivo com dois acertos, e os dois menores parâmetros que servem.
    for n in range(1, 61):
        candidatos = []
        for u in PARAMETROS:
            p = forma(R, u, n)
            if primo(p):
                candidatos.append((u, p))
                if len(candidatos) == 2:
                    return n, candidatos
    raise ValueError(f"Não há exemplo para R={R} no recorte")


def conferir_exemplo(R):
    n, ((u, p), (v, q)) = exemplo(R)
    M = R*(2*R*n + 1)
    c, x = p*q, (M*u*v - 1)//2
    s = parte_livre(M)
    a, b = x*x - c, (x+1)**2 - c
    T, z = x*(x+1) - c, isqrt(a*b)
    conferir(primo(R) and M % R == 0 and M % (R*R) != 0 and s % R == 0, R)
    conferir(2 < p < q < 2*p and 2*(2*p-q) == M*(2*u*u-v*v)-1, (p, q))
    conferir(2*p+1 == M*u*u and 2*q+1 == M*v*v and 2*x+1 == M*u*v, (M, x))
    conferir(x > 0 and a == M*((v-u)//2)**2 > 0 and b == M*((u+v)//2)**2, (x, a, b))
    conferir(2*z == q-p and z*z == a*b and (T-z, T+z) == (p, q), (T, z))
    conferir(all(parte_livre(t) == s for t in (a, b, 2*p+1, 2*q+1)), (M, s))
    print(R, n, M, u, v, p, q, x, s)
    return s != M


def main():
    primos = [n for n in range(2, 350) if primo(n)]
    conferir(len(PARAMETROS) == len(set(PARAMETROS)) == 50, "50 formas")
    conferir(349**2 == 121801 < 126002 == 2*251**2, "extremos")
    print("Teorema 8 | verificação finita em inteiros | não prova infinitude")
    print("50 formas | 349² = 121801 | 2·251² = 126002 | margem = 4201")
    for R in primos[1:]:
        verificar_familia(R, primos)
    print(f"OK | {len(primos)-1} primos R ímpares até 349 | {len(primos)} módulos primos até 349")
    print("OK | coeficientes, paridade, determinantes, admissibilidade e TCR até 47")
    print("R n M u v p q x s")
    nao_livres = sum(conferir_exemplo(R) for R in EXEMPLOS)
    conferir(nao_livres > 0, "exemplo com s distinto de M")
    print(f"OK | {len(EXEMPLOS)} pares superiores não triviais | {nao_livres} com s diferente de M")


if __name__ == "__main__":
    main()
