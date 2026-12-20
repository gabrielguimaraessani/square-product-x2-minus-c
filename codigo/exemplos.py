#!/usr/bin/env python3
"""Certificados pequenos de Q4–Q7. Os valores de referência estão em fonte 161, fonte 160 e fonte 41."""
from fractions import Fraction
from math import isqrt


def exigir(condicao, contexto):
    if not condicao:
        raise ValueError(contexto)


def primo(n):
    return n > 1 and all(n % d for d in range(2, isqrt(n) + 1))


def valores(c, x, k):
    return x*x - c, (x + k)**2 - c


def reescala():
    total = 0
    for c in range(1, 32):
        for k in range(1, 10):
            for x in range(-15, 16):
                t = Fraction(x, k)
                b = Fraction(c, k*k)
                f = t*t-b
                A, B = valores(c, x, k)
                T = x*(x+k)-c
                exigir(f*((t+1)**2-b) == (f+t)**2-b, "Identidade de Gaitanas")
                exigir(k**4*((f+t)**2-b) == A*B == T*T-c*k*k, "Reescala")
                total += 1
    print(f"OK | {total} reescalas exatas | 1 <= c <= 31, 1 <= k <= 9, -15 <= x <= 15")


def familia_composta():
    total = 0
    for s in range(7, 1001, 4):
        if not primo(s):
            continue
        x = (3*s-1)//2
        a, b = (s-1)//2, (9*s-1)//2
        exigir(1 < a < b and a % 2 == b % 2 == 1, "Fatores ímpares")
        exigir(a*b == x*x-s and valores(a*b, x, 1) == (s, 4*s), "Família composta")
        total += 1
    print(f"OK | família composta | {total} primos s de 7 a 1000, s = 3 módulo 4")


def casos_primos():
    for c, x, k, a, b in ((13, 4, 1, 3, 12), (7, 3, 2, 2, 18),
                           (924337, 1177, 1, 460992, 463347)):
        exigir(primo(c) and x*x > c, f"Domínio em {c=}")
        exigir(valores(c, x, k) == (a, b), f"Valores em {c=}")
        if k == 1:
            t = (x - 1) // 3
            exigir(t >= 1 and x == 3*t+1 and c == 6*t*(t+1)+1, "Parâmetro, k=1")
            exigir((a, b) == (3*t*t, 3*(t+1)**2), "Recíproca, k=1")
        else:
            t = (x + 1) // 2
            exigir(t >= 2 and x == 2*t-1 and c == 2*t*t-1, "Parâmetro, k=2")
            exigir((a, b) == (2*(t-1)**2, 2*(t+1)**2), "Recíproca, k=2")
        exigir(isqrt(a*b)**2 == a*b, "Produto")
        print(f"OK | fonte 161 | {c=} {x=} {k=} | Q={a},{b}")


    a, b = valores(7, 5, 2)
    exigir((a, b) == (2*3**2, 42) and 27**2 < a*b < 28**2, "Lista necessária")
    print("OK | c=7 x=5 k=2 | Q=18,42 | produto 756 não quadrado")


def casos_semiprimos():
    # Para cada sinal, confrontamos os valores de Q com o produto deslocado.
    for p, q, c, x, sinal in ((3307, 3967, 13118869, 3622, 1),
                              (3121, 3613, 11276173, 3357, -1)):
        exigir(primo(p) and primo(q) and p < q < 2*p and p*q == c, f"Fatores de {c}")
        exigir(all(r.bit_length() == 12 and r*r > 2**(2*12 - 1) for r in (p, q)), "Piso")
        a, b = valores(c, x, 1)
        exigir(a*sinal > 0 and b*sinal > 0, f"Sinais em {c=}")
        z = isqrt(a*b)
        t = x*(x+1) - c
        exigir(z*z == a*b and 2*z == q-p and 2*t == sinal*(p+q), "Raiz e soma")
        fatores = (t-z, t+z)
        exigir(fatores == ((p, q) if sinal == 1 else (-q, -p)), "Ordem dos fatores")
        exigir(valores(c, -x-1, 1) == (b, a), "Reflexão")
        exigir((2*p+sinal)*(2*q+sinal) == (2*x+1)**2, "Produto deslocado")
        oposto = (2*p-sinal)*(2*q-sinal)
        exigir(isqrt(oposto)**2 != oposto, "O outro ramo também seria quadrado")
        if sinal == 1:
            exigir((a, b) == (15, 7260) and b == 15*22**2, "Valores de fonte 161")
            exigir(all(a % (d*d) for d in range(2, isqrt(a)+1)) and a > 3, "Parte comum")
            exigir((t, z) == (3637, 330), "Retratação de fonte 160")
            print(f"OK | fonte 161 e fonte 160 | {c=} {x=} | s={a} T={t} {z=} | fatores {p},{q}")
        else:
            exigir(p > 1997 and (2*p-1, 2*q-1) == (79**2, 85**2), "Piso e raízes de fonte 41")
            exigir((a, b, z) == (-82**2, -3**2, 246), "Valores de fonte 41")
            exigir(6717**2 < oposto == 45_118_161 < 6718**2, "Intervalo em fonte 41")
            print(f"OK | fonte 41 | {c=} {x=} | Q={a},{b} {z=} | fatores -q,-p | sem ramo superior")


if __name__ == "__main__":
    print("Q4–Q7 | VERIFICAÇÃO FINITA | exemplos e retratação")
    reescala()
    casos_primos()
    casos_semiprimos()
    familia_composta()
