#!/usr/bin/env python3
"""ex03_2.py — estimativa da covariância de ruído via diferenças espaciais (MNF)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_DEFAULT = (
    _HERE.parents[3]
    / "data" / "exemplos"
    / "exemplo_sintetico.tif"
)
if str(_HERE.parents[3]) not in sys.path:
    sys.path.insert(0, str(_HERE.parents[3]))

from study_utils.io import load_raster


def noisecovar(image: np.ndarray) -> np.ndarray:
    """Σ_N ≈ Cov(pixel - vizinho_vertical) / 2 (diferenças adjacentes sem wraparound)."""
    bands, rows, cols = image.shape
    if rows < 2:
        raise ValueError("São necessárias ao menos 2 linhas para diferenças verticais.")
    diff = image[:, 1:, :] - image[:, :-1, :]
    D = diff.reshape(bands, -1)
    return (D @ D.T) / (2 * max(D.shape[1] - 1, 1))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Estima matriz de covariância de ruído (diferenças espaciais)"
    )
    parser.add_argument(
        "infile",
        nargs="?",
        type=Path,
        default=_DEFAULT,
        help="GeoTIFF multibanda (default: Exemplo sintético Cap. 1)",
    )
    args = parser.parse_args()
    if not args.infile.exists():
        raise SystemExit(f"Arquivo não encontrado: {args.infile}")

    image = load_raster(args.infile)
    S_N = noisecovar(image)
    np.set_printoptions(precision=2, suppress=True, linewidth=120)
    print(f"Noise covariance, file {args.infile}")
    print(S_N)


if __name__ == "__main__":
    main()
