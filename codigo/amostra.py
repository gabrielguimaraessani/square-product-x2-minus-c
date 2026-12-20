#!/usr/bin/env python3
"""Q4. Identifica cada matriz por busca na faixa inteira, antes de usar sementes."""
import argparse
from array import array
import csv
from math import isqrt
from pathlib import Path
from random import Random
import sys

DADOS = Path(__file__).resolve().parents[1] / "dados"
MINIMO, MAXIMO = 750_000, 1_250_000
JANELA, BLOCO = 512, 128
CASOS = 160


def primos(limite):
    crivo = bytearray([1]) * (limite+1)
    for p in range(2, isqrt(limite)+1):
        if crivo[p]:
            indices = range(p*p, limite+1, p)
            crivo[p*p::p] = bytes(len(indices))
    return [p for p in range(2, limite+1) if crivo[p]]


def preparar_valores():
    """Para cada d possível, tabula o estrato e o vetor de paridades aceito."""
    # d = (piso(sqrt(c))+i)^2 - c <= 2*i*piso(sqrt(c)) + i^2.
    teto = JANELA * (2*isqrt(MAXIMO) + JANELA)
    restantes = array("I", range(teto+1))
    mascaras = array("q", [0]) * (teto+1)
    base = primos(251)
    for coluna, p in enumerate(base):
        if p > 31:
            break
        # Cada potência que divide d contribui uma vez ao expoente.
        potencia = p
        while potencia <= teto:
            for d in range(potencia, teto+1, potencia):
                restantes[d] //= p
                mascaras[d] ^= 1 << coluna
            potencia *= p

    # Um cofator pode ter até dois primos no intervalo (31,251], com repetição.
    permitidos = {1: 0}
    for i, p in enumerate(base):
        if p > 31:
            permitidos[p] = 1 << i
            for j in range(i, len(base)):
                permitidos[p*base[j]] = (1 << i) ^ (1 << j)
    estrato = bytearray(teto+1)
    for d in range(1, teto+1):
        r = restantes[d]
        estrato[d] = r.bit_length()-1
        extras = permitidos.get(r)
        mascaras[d] = -1 if extras is None else mascaras[d] ^ extras
    return estrato, mascaras


def matriz(c, estrato, mascaras):
    inicio = isqrt(c)+1
    linhas = []
    for primeiro in range(inicio, inicio+JANELA, BLOCO):
        # A ordem dos estratos é a da primeira ocorrência no bloco.
        grupos = {}
        for x in range(primeiro, primeiro+BLOCO):
            d = x*x-c
            grupos.setdefault(estrato[d], []).append(mascaras[d])
        for grupo in grupos.values():
            # A cota precede o descarte de cofatores não admitidos.
            for v in grupo[:(len(grupo)+3)//4]:
                if v >= 0:
                    linhas.append(v)
    return tuple(linhas)


def nulidade(linhas):
    # Eliminação na coluna menos significativa, sobre F_2.
    pivos = {}
    for v in linhas:
        while v:
            coluna = v & -v
            if coluna not in pivos:
                pivos[coluna] = v
                break
            v ^= pivos[coluna]
    return len(linhas)-len(pivos)


def ler_matrizes():
    arquivo = DADOS / "matrizes_q4.txt"
    matrizes = []
    for caso, linha in enumerate(arquivo.read_text(encoding="ascii").splitlines()):
        n, nu, *vetores = map(int, linha.split())
        if min(vetores) < 0 or n != len(vetores) or nu != nulidade(vetores):
            raise ValueError(f"Matriz inválida no caso {caso}")
        matrizes.append(tuple(vetores))
    if len(matrizes) != CASOS or len(set(matrizes)) != CASOS:
        raise ValueError("Esperavam-se 160 matrizes distintas")
    return matrizes


def identificar(universo, matrizes):
    estrato, mascaras = preparar_valores()
    # Igualdade exata de tuplas. Nenhum hash funciona como teste de igualdade.
    solucoes = {m: [] for m in matrizes}
    for c in universo:
        m = matriz(c, estrato, mascaras)
        if m in solucoes:
            solucoes[m].append(c)
    for i, m in enumerate(matrizes):
        if len(solucoes[m]) != 1:
            raise ValueError(f"Caso {i}, candidatos {solucoes[m]}")
    return [solucoes[m][0] for m in matrizes]


def sorteio(universo):
    with (DADOS / "identificadores_anteriores.csv").open(encoding="utf-8", newline="") as f:
        anteriores = {int(r["c"]) for r in csv.DictReader(f)}
    opcoes = sorted(set(universo) - anteriores)
    if len(anteriores) != 320 or len(universo)-len(opcoes) != 320:
        raise ValueError("Exclusões iniciais inconsistentes")
    terceira = Random(72913).sample(opcoes, CASOS)
    return Random(861281).sample(sorted(set(opcoes) - set(terceira)), CASOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emitir", action="store_true", help="escreve só o CSV na saída padrão")
    args = parser.parse_args()
    universo = [p for p in primos(MAXIMO) if p >= MINIMO]
    matrizes = ler_matrizes()
    identificados = identificar(universo, matrizes)
    if identificados != sorteio(universo):
        raise ValueError("As matrizes e as sementes indicam constantes ou ordens diferentes")
    linhas = [["caso", "c", "linhas", "nulidade"]]
    for i, (c, m) in enumerate(zip(identificados, matrizes)):
        linhas.append([str(i), str(c), str(len(m)), str(nulidade(m))])
    if args.emitir:
        csv.writer(sys.stdout, lineterminator="\n").writerows(linhas)
        return
    with (DADOS / "amostra_reconstruida.csv").open(encoding="ascii", newline="") as f:
        if list(csv.reader(f)) != linhas:
            raise ValueError("Divergência no CSV reconstruído")
    print("Q4 | VERIFICAÇÃO FINITA | reconstrução condicionada à regra de coleta")
    print(f"OK | {len(universo)} primos em [{MINIMO}, {MAXIMO}] | {JANELA} posições por primo")
    print(f"OK | {len(matrizes)} matrizes distintas | {sum(map(len, matrizes))} vetores ordenados")
    print("OK | uma única constante por matriz em toda a faixa | mesma ordem que as sementes")
    print(f"OK | amostra_reconstruida.csv | c=924337 no caso {identificados.index(924337)} (base zero)")


if __name__ == "__main__":
    main()
