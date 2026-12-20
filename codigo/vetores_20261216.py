#!/usr/bin/env python3
"""Refaz cada matriz dos 160 primos recuperados. A unicidade cabe a amostra.py."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from math import isqrt, prod
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
SUPLEMENTO = RAIZ / "suplemento"


def primo(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


COLUNAS = {p: j for j, p in enumerate(p for p in range(2, 252) if primo(p))}


def fatores(n):
    """Divisão inteira. Produz os fatores em ordem, incluindo repetições."""
    if n < 1:
        raise ValueError("Esperava-se um valor positivo")
    d = 2
    while d*d <= n:
        while n % d == 0:
            yield d
            n //= d
        d += 1
    if n > 1:
        yield n


def reconstruir(c):
    inicio = isqrt(c) + 1
    for bloco in range(4):
        grupos = {}
        for x in range(inicio + 128*bloco, inicio + 128*(bloco+1)):
            d = x*x - c
            lista = tuple(fatores(d))
            grandes = [p for p in lista if p > 31]
            r = prod(grandes)
            e = r.bit_length() - 1
            grupos.setdefault(e, []).append((x, d, r, lista, grandes))
        # O corte se faz antes de excluir os cofatores inadmissíveis.
        for e, grupo in grupos.items():
            for x, d, r, lista, grandes in grupo[:(len(grupo)+3)//4]:
                if len(grandes) > 2 or r > 1 and grandes[-1] > 251:
                    continue
                mascara = 0
                for p in lista:
                    mascara ^= 1 << COLUNAS[p]
                yield bloco, e, x, d, r, mascara


def posto(vetores):
    """Pivôs da coluna mais alta para a mais baixa em F_2."""
    base = {}
    for v in vetores:
        while v:
            coluna = v.bit_length() - 1
            if coluna not in base:
                base[coluna] = v
                break
            v ^= base[coluna]
    return len(base)


def tabela(linhas):
    texto = StringIO()
    csv.writer(texto, lineterminator="\n").writerows(linhas)
    return texto.getvalue().encode("ascii")


def conferir():
    with (DADOS / "amostra_reconstruida.csv").open(encoding="ascii", newline="") as f:
        casos = list(csv.DictReader(f))
    matrizes = (DADOS / "matrizes_q4.txt").read_bytes().splitlines(keepends=True)
    if len(casos) != 160 or len(matrizes) != 160:
        raise ValueError("Número de casos incorreto")
    indice = [("caso", "c", "n", "nulidade", "primeiro", "ultimo", "sha256_linha_original")]
    linhas = [("global", "caso", "local", "c", "bloco", "estrato", "x", "d", "r", "vetor")]
    vistos = set()
    soma = 0
    for caso, (registro, matriz) in enumerate(zip(casos, matrizes)):
        c = int(registro["c"])
        if c in vistos or not (750000 <= c <= 1250000 and primo(c)):
            raise ValueError(f"Primo inválido ou repetido no caso {caso}")
        vistos.add(c)
        n, nu, *vetores = map(int, matriz.split())
        if (caso, n, nu) != tuple(int(registro[k]) for k in ("caso", "linhas", "nulidade")):
            raise ValueError(f"Cabeçalho divergente no caso {caso}")
        valores = list(reconstruir(c))
        if len(valores) != n or len(vetores) != n or n - posto(vetores) != nu:
            raise ValueError(f"Tamanho ou nulidade incorretos no caso {caso}")
        primeiro = len(linhas) - 1
        for local, (valor, original) in enumerate(zip(valores, vetores)):
            if valor[-1] != original:
                raise ValueError(f"Vetor divergente no caso {caso}, posição {local}")
            linhas.append((primeiro + local, caso, local, c, *valor))
        indice.append((caso, c, n, nu, primeiro, primeiro + n - 1, sha256(matriz).hexdigest()))
        soma += nu
    if len(linhas)-1 != 4107 or soma != 912:
        raise ValueError("Totais distintos dos valores de controle")
    return tabela(indice), tabela(linhas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--indice", action="store_true", help="emite o índice de matrizes")
    grupo.add_argument("--vetores", action="store_true", help="emite o detalhe dos vetores")
    args = parser.parse_args()
    indice, vetores = conferir()
    if args.indice or args.vetores:
        sys.stdout.buffer.write(indice if args.indice else vetores)
        return
    for nome, conteudo in (("indice_160.csv", indice), ("vetores_4107.csv", vetores)):
        if (SUPLEMENTO / nome).read_bytes() != conteudo:
            raise ValueError(f"Cópia divergente de {nome}")
    print("Verificação finita | 160 primos distintos | 81920 posições")
    print("OK | 4107 vetores na ordem original | soma das nulidades = 912")
    print("OK | índice, SHA-256 das 160 linhas originais e detalhe dos vetores")
    print("A unicidade na faixa é verificada separadamente por amostra.py.")


if __name__ == "__main__":
    main()
