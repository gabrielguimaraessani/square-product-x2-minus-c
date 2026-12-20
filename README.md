# When two values of x² − c have a square product

**Author:** Gabriel Magalhães Nunes Guimarães · ORCID [0000-0001-6289-2233](https://orcid.org/0000-0001-6289-2233)  
**License:** CC-BY-4.0  
**Repository:** https://github.com/gabrielguimaraessani/square-product-x2-minus-c  
**Status:** published on Zenodo (DOI: 10.5281/zenodo.25437087, https://zenodo.org/records/25437087).

Characterization of the square products Q(x)Q(x+k), Q(x) = x² − c, in terms of divisors of k², with consequences for Cosgrave–Dilcher primes and for the squarefree part.

The manuscript (English version) is in [manuscrito/main.pdf](manuscrito/main.pdf). The supplement and code are also deposited on Zenodo: [10.5281/zenodo.25437087](https://zenodo.org/records/25437087).

## Contents

- `manuscrito/`: `main.tex`, `main.bbl`, `main.pdf` (5 pages), `referencias.bib`, and the supplement `suplemento.pdf` (2 pages) with its source `suplemento.tex`.
- `codigo/`: verification programs, including those of the two review rounds, and reference outputs.
- `dados/`: minimal data.
- `suplemento/`: `indice_160.csv` and `vetores_4107.csv` (reproduction tables).

Notes on this public copy: internal project locators were replaced in the copies of code and outputs by neutral labels, without changing any computation. The documentary checker `origens.py` and the internal provenance manifests are not distributed.

## Reproduce the verifications

Requires Python 3.9 or later, standard library only. Run from the repository root:

```sh
for t in exemplos direto intersecao amostra distancias classes crivo_proposicao7_20261216 teorema_adicional_20261216 vetores_20261216; do
  python3 -B codigo/$t.py | cmp - codigo/saidas/$t.txt && echo "$t ok"
done
python3 -B codigo/amostra.py --emitir | cmp - dados/amostra_reconstruida.csv
python3 -B codigo/vetores_20261216.py --indice | cmp - suplemento/indice_160.csv
python3 -B codigo/vetores_20261216.py --vetores | cmp - suplemento/vetores_4107.csv
(cd dados && sha256sum -c SHA256SUMS)
```

`cmp` ends with no output and exit code zero when the bytes match.

The checks are finite verifications. They do not replace checking the proofs.

## Compile the manuscript

```sh
cd manuscrito
pdflatex -no-shell-escape main.tex        # run three times in total; main.bbl is included
pdflatex -no-shell-escape suplemento.tex  # supplement
```

## Integrity

`MANIFESTO.sha256` lists the SHA-256 of every file in this repository:

```sh
sha256sum -c MANIFESTO.sha256
```

## Resources

The development, writing and programs were assisted by AI. Reproduction requires neither AI nor network access. Independent human mathematical review is still pending.

## License

This material is licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).
