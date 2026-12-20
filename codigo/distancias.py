#!/usr/bin/env python3
"""Q4. Confere cada produto dentro das janelas e as tabelas históricas."""
import csv
import json
from math import isqrt
from pathlib import Path
from random import Random

DADOS = Path(__file__).resolve().parents[1] / "dados"
DISTANCIAS = range(1, 65)


def conferir(obtido, esperado, contexto):
    if obtido != esperado:
        raise ValueError(f"{contexto} | calculado {obtido!r} | esperado {esperado!r}")


def primos_ate(limite):
    marca = bytearray(b"\x01") * (limite + 1)
    marca[0] = marca[1] = 0
    for primo in range(2, isqrt(limite) + 1):
        if marca[primo]:
            for multiplo in range(primo * primo, limite + 1, primo):
                marca[multiplo] = 0
    return [n for n, ativo in enumerate(marca) if ativo]


def series(primos):
    # Apenas os identificadores da coluna c entram na reconstrução.
    with (DADOS / "identificadores_anteriores.csv").open(encoding="utf-8", newline="") as f:
        anteriores = [int(linha["c"]) for linha in csv.DictReader(f)]
    conferir((len(anteriores), len(set(anteriores))), (320, 320), "séries anteriores")
    universo = [p for p in primos if 750_000 <= p <= 1_250_000]
    excluir = set(anteriores)
    conferir(excluir <= set(universo), True, "primalidade e intervalo dos identificadores")
    # Parâmetros de seleção do pacote de fonte 296. A ordem crescente é essencial.
    terceira = Random(72913).sample([p for p in universo if p not in excluir], 160)
    excluir.update(terceira)
    conferir(len(excluir), 480, "constantes excluídas")
    novas = Random(861281).sample([p for p in universo if p not in excluir], 160)
    conferir((len(set(novas)), excluir.isdisjoint(novas)), (160, True), "amostra nova")
    yield "censo", [p for p in primos if 3 <= p <= 30_000], 128
    yield "inedita", novas, 512


def parte_livre(n, primos):
    """Elimina fatores quadrados sucessivamente, sem precisar fatorar o resto."""
    for p in primos:
        quadrado = p * p
        if quadrado > n:
            break
        while n % quadrado == 0:
            n //= quadrado
    return n


def lista_do_teorema(k, primos):
    return {parte_livre(j * (j + 2), primos)
            for j in range(1, k * k + 1) if (k * k) % j == 0}


def parametrizacao(c, x, k):
    if k == 1:
        t, resto = divmod(x - 1, 3)
        return resto == 0 and t >= 1 and c == 6 * t * (t + 1) + 1
    t, resto = divmod(x + 1, 2)
    return resto == 0 and t >= 2 and c == 2 * t * t - 1


def posicoes_por_divisor(c, k, divisores, inicio, largura):
    """Inverte (2x+k)^2 para cada j. A lista não usa os produtos Q(x)Q(x+k)."""
    previstas = set()
    for j in divisores:
        alvo = (j+2) * (k*k//j + 2*c)
        raiz = isqrt(alvo)
        if raiz*raiz == alvo and (raiz-k) % 2 == 0:
            x = (raiz-k)//2
            if inicio <= x and x+k < inicio+largura:
                previstas.add(x)
    return previstas


def validar_fatoracao(c, x, k, s, z, permitidas, primos):
    t = x * (x + k) - c
    a, b = t - z, t + z
    if not (0 < a < b and a * b == c * k * k):
        raise ValueError(f"Fatores incorretos em {c=}, {x=}, {k=}")
    candidatos = [d for d in (a, b) if (k * k) % d == 0]
    if not candidatos or s not in permitidas or s > k * (k + 2):
        raise ValueError(f"Restrição violada em {c=}, {x=}, {k=}, {s=}")
    u, v = isqrt((x*x-c)//s), isqrt(((x+k)**2-c)//s)
    conferir((s*u*u, s*v*v), (x*x-c, (x+k)**2-c), "decomposição de Q")
    conferir((k*k+2*a, k*k+2*b), (s*(v-u)**2, s*(v+u)**2), "sinais de Q4")
    if not 0 < u < v or (a-b) % 2:
        raise ValueError("Raízes ou paridade inválidas")
    for d in candidatos:
        j = k*k//d
        conferir(parte_livre(k*k + 2*d, primos), s, f"{c=}, {x=}, {k=}, {d=}")
        conferir((2*x+k)**2, (j+2)*(d+2*c), "critério por divisor")
        if k % 2 == 0:
            h, ell = k//2, j//2
            if j % 2 or d % 2 or h*h % ell or s > h*(h+1):
                raise ValueError(f"Cota par violada em {c=}, {x=}, {k=}")
            conferir(parte_livre(ell*(ell+1), primos), s, "classe para k par")


def analisar(nome, constantes, largura, primos, permitidas):
    vistos = {k: set() for k in DISTANCIAS}
    tentativas = dict.fromkeys(DISTANCIAS, 0)
    acertos = dict.fromkeys(DISTANCIAS, 0)
    exemplos = []
    divisores = {k: [j for j in range(1, k*k+1) if k*k % j == 0] for k in DISTANCIAS}
    multiplos = acertos_pares = 0
    for c in constantes:
        inicio = isqrt(c) + 1
        valores = [x * x - c for x in range(inicio, inicio + largura)]
        partes = [parte_livre(n, primos) for n in valores]
        for k in DISTANCIAS:
            observadas = set()
            for i in range(largura - k):
                produto = valores[i] * valores[i + k]
                z = isqrt(produto)
                quadrado = z * z == produto
                tentativas[k] += 1
                if quadrado != (partes[i] == partes[i + k]):
                    raise ValueError(f"Partes e produto discordam em {c=}, x={inicio+i}, {k=}")
                if k <= 2 and quadrado != parametrizacao(c, inicio + i, k):
                    raise ValueError(f"Equivalência falhou em {c=}, x={inicio+i}, {k=}")
                if quadrado:
                    observadas.add(inicio+i)
                    multiplos += (k % c == 0)
                    acertos_pares += (k % 2 == 0)
                    s = partes[i]
                    validar_fatoracao(c, inicio + i, k, s, z, permitidas[k], primos)
                    acertos[k] += 1
                    vistos[k].add(s)
                    if nome == "inedita":
                        exemplos.append((c, inicio + i, k, valores[i], valores[i+k]))
            previstas = posicoes_por_divisor(c, k, divisores[k], inicio, largura)
            conferir(previstas, observadas, f"critério por divisor, {c=}, {k=}")
    if nome == "inedita":
        conferir(exemplos, [(924337, 1177, 1, 460992, 463347)], "acerto de fonte 161, p. 2")
    linhas = []
    for k in DISTANCIAS:
        conferir(tentativas[k], len(constantes) * (largura - k), f"{nome}, {k=}")
        linhas.append([nome, str(k), str(tentativas[k]), str(acertos[k]),
                       " ".join(map(str, sorted(vistos[k]))),
                       " ".join(map(str, sorted(permitidas[k])))])
    total = sum(tentativas.values())
    resumo = dict(polinomios=len(constantes), pontos=len(constantes) * largura,
                  pares=total, acertos=sum(acertos.values()), gap1=acertos[1],
                  gap2=acertos[2], conferencias_diretas=total, violacoes=0)
    return linhas, resumo, multiplos, acertos_pares


def main():
    primos = primos_ate(1_250_000)
    permitidas = {k: lista_do_teorema(k, primos) for k in DISTANCIAS}
    linhas = [["serie", "k", "pares_examinados", "pares_quadrados",
               "sf_observados", "sf_permitidos"]]
    resumos = {}
    totais_multiplos = totais_pares = 0
    for nome, constantes, largura in series(primos):
        if nome == "inedita":
            with (DADOS / "amostra_reconstruida.csv").open(encoding="ascii", newline="") as f:
                conferir(constantes, [int(r["c"]) for r in csv.DictReader(f)], "amostra ordenada")
        detalhe, resumos[nome], multiplos, acertos_pares = analisar(
            nome, constantes, largura, primos, permitidas)
        totais_multiplos += multiplos
        totais_pares += acertos_pares
        linhas.extend(detalhe)
    with (DADOS / "pares_por_distancia.csv").open(encoding="utf-8", newline="") as f:
        originais = list(csv.reader(f))
    conferir(len(linhas), len(originais), "comprimento da tabela por distância")
    for numero, (calculada, original) in enumerate(zip(linhas, originais), start=1):
        conferir(calculada, original, f"pares_por_distancia.csv, linha {numero}")
    conferir(resumos, json.loads((DADOS / "censo.json").read_text(encoding="utf-8")), "censo.json")
    total = sum(serie["pares"] for serie in resumos.values())
    conferir(total, 24_737_408, "total de fonte 161, p. 2")
    print("Q4 | VERIFICAÇÃO FINITA | partes livres e produtos diretos")
    for nome, resumo in resumos.items():
        print(nome, " ".join(f"{chave}={valor}" for chave, valor in resumo.items()))
    print(f"OK | {total} pares | k de 1 a 64 | equivalências para k=1,2")
    print("OK | censo.json e pares_por_distancia.csv | acerto da série reconstruída em c=924337, x=1177")
    print(f"OK | critério por divisor | {totais_multiplos} acertos com c dividindo k")
    print(f"OK | lista e cota refinadas | {totais_pares} acertos com k par")


if __name__ == "__main__":
    main()
