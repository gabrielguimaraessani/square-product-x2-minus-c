"""Testes finitos da Proposição 7. Python 3.9+, só biblioteca padrão."""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import gcd, isqrt, lcm, prod


def fatores(n):
    """Fatoração por divisão para os pequenos inteiros positivos do teste."""
    resultado = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            resultado[d] = resultado.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        resultado[n] = 1
    return resultado


def parte_livre(n):
    return prod(p for p, a in fatores(n).items() if a % 2)


def primos_ate(limite):
    return [n for n in range(2, limite + 1)
            if all(n % d for d in range(2, isqrt(n) + 1))]


def peso(n):
    return prod(Fraction(p, p - 1) ** 2 for p in fatores(n))


def testar_crivo(u, v, sinal, nivel):
    """O nível varia livremente para testar também d compostos em intervalos curtos."""
    delta = 2 * u * v * (v - u) * (v + u)
    assert delta % 6 == 0
    assert peso(delta) <= sum(peso(n) ** 4 for n in (u, v, v-u, v+u))
    proibidas = {}
    for p in primos_ate(nivel):
        if delta % p == 0:
            continue
        raizes = {sinal * pow(t, -2, p) % p for t in (u, v)}
        assert len(raizes) == 2 and p >= 5
        assert raizes == {s for s in range(p)
                          if ((s*u*u-sinal) * (s*v*v-sinal)) % p == 0}
        proibidas[p] = raizes

    # Em cada período, valores[d][s] é o numerador de f_d(s).
    indices = [d for d in range(1, nivel + 1)
               if gcd(d, delta) == 1 and parte_livre(d) == d]
    den, valores, g = {}, {}, {}
    for d in indices:
        ps = fatores(d)
        den[d] = prod(p - 2 for p in ps)
        g[d] = Fraction(2 ** len(ps), den[d])
        valores[d] = [prod(2 - p if s % p in proibidas[p] else 2 for p in ps)
                      for s in range(d)]
        assert max(map(abs, valores[d])) <= den[d]

    periodos = 0
    for d, e in combinations_with_replacement(indices, 2):
        periodo = lcm(d, e)
        soma = sum(valores[d][s % d] * valores[e][s % e] for s in range(periodo))
        assert Fraction(soma, periodo * den[d] * den[e]) == (g[d] if d == e else 0)
        periodos += 1

    # Um denominador comum permite acumular o segundo momento em inteiros.
    escala = lcm(*den.values())
    total = sum(g.values())
    for inicio in (1, 8, 64, 256):
        momento = sobreviventes = 0
        for s in range(inicio, 2 * inicio):
            soma = sum(valores[d][s % d] * (escala // den[d]) for d in indices)
            momento += soma * soma
            if all(s % p not in raizes for p, raizes in proibidas.items()):
                assert soma == escala * total
                sobreviventes += 1
        momento = Fraction(momento, escala ** 2)
        assert sobreviventes * total ** 2 <= momento
        assert abs(momento - inicio * total) <= 2 * sum(indices) ** 2

    # Decomposição n = d b na estimativa de G, com d e b coprimos.
    for n in range(1, nivel + 1):
        d = prod(p for p, a in fatores(n).items() if a == 1 and delta % p)
        b = n // d
        assert d in g and gcd(d, b) == 1
        assert Fraction(2 ** len(fatores(d)), d) <= g[d]
        assert all(delta % p == 0 or a >= 2 for p, a in fatores(b).items())
    return periodos, sum(len(fatores(d)) >= 2 for d in indices)


def comparar_pares(x, inverso_alfa, separacao):
    """Compara produtos diretos e enumeração de s,u, inclusive para os dois sinais."""
    primos = {p for p in primos_ate(x) if p % 2 and inverso_alfa * p >= x}
    direto, por_classe = set(), set()
    for sinal in (-1, 1):
        for p, q in combinations(sorted(primos), 2):
            produto = (2*p + sinal) * (2*q + sinal)
            if q-p > separacao and isqrt(produto) ** 2 == produto:
                livre = parte_livre(2*p + sinal)
                posicao = (isqrt(produto) - 1) // 2
                for t in (posicao, posicao+1):
                    assert parte_livre(abs(t*t - p*q)) == livre
                direto.add((p, q, sinal, livre))
        for s in range(1, 2*x + 2, 2):
            if parte_livre(s) != s:
                continue
            classe = []
            for u in range(1, isqrt((2*x + 1) // s) + 1, 2):
                p = (s*u*u - sinal) // 2
                if p in primos:
                    classe.append(p)
            for p, q in combinations(classe, 2):
                if q-p > separacao:
                    por_classe.add((p, q, sinal, s))
    assert direto == por_classe
    limites = (1, 2, 3, 8, 100, 2*x+2)
    contagens = []
    for limite in limites:
        pares = {(p, q) for p, q, _, s in direto if s >= limite}
        # Os blocos usados na majoração podem começar antes de L.
        blocos = {(p, q) for p, q, _, s in por_classe if 2 ** s.bit_length() > limite}
        assert pares <= blocos
        contagens.append(len(pares))
    assert contagens[-1] == 0
    if (x, inverso_alfa, separacao) == (192, 16, 0):
        assert {(13, 181, -1, 1), (13, 181, 1, 3)} <= direto
    print(x, inverso_alfa, separacao, *contagens)


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para preservar as verificações.")
    print("Proposição 7 | verificação finita exata | sem inferência assintótica")
    niveis = (1, 3, 5, 11, 35, 55)
    casos = periodos = compostos = 0
    for u, v in combinations(range(1, 13), 2):
        for sinal in (-1, 1):
            for nivel in niveis:
                quantidade, nao_primos = testar_crivo(u, v, sinal, nivel)
                casos += 1
                periodos += quantidade
                compostos += nao_primos
    assert compostos > 0
    print("OK | crivos", casos, "| períodos", periodos, "| índices compostos", compostos)
    print("OK | raízes, pesos, ortogonalidade, sobreviventes, erro e decomposição")
    print("X 1/alfa delta*X | pares para L = 1 2 3 8 100 2X+2")
    for x in (192, 512, 1024):
        for inverso_alfa in (4, 16):
            for separacao in (0, x // 8):
                comparar_pares(x, inverso_alfa, separacao)
    print("OK | produtos diretos, sinais, partes livres, classes e blocos")


if __name__ == "__main__":
    main()
