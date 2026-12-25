#!/usr/bin/env python3
"""ex04_1 — Filtros de suavização (média, Gaussiano, mediana) em uma banda Exemplo sintético.

Salva comparação lado a lado em figuras/filtros_suavizacao.png
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

repo = Path(__file__).resolve().parents[4]
if str(repo) not in sys.path:
    sys.path.insert(0, str(repo))

from study_utils.io import read_band


def percentile_stretch(img: np.ndarray, p_low: float = 2, p_high: float = 98) -> np.ndarray:
    lo, hi = np.percentile(img, (p_low, p_high))
    if hi <= lo:
        return np.zeros_like(img, dtype=np.float64)
    out = (img - lo) / (hi - lo)
    return np.clip(out, 0, 1)


def apply_filters(band: np.ndarray, size: int = 5, sigma: float = 1.5):
    try:
        from scipy import ndimage
    except ImportError as exc:
        raise ImportError("scipy é necessário (scipy.ndimage).") from exc

    mean = ndimage.uniform_filter(band, size=size)
    gauss = ndimage.gaussian_filter(band, sigma=sigma)
    median = ndimage.median_filter(band, size=size)
    return mean, gauss, median


def main():
    default_tif = (
        repo
        / "data" / "exemplos"
        / "exemplo_sintetico.tif"
    )
    out_dir = Path(__file__).resolve().parents[1] / "figuras"

    parser = argparse.ArgumentParser(description="Filtros média / Gaussiano / mediana")
    parser.add_argument(
        "infile",
        nargs="?",
        default=str(default_tif),
        help="GeoTIFF de entrada (default: Exemplo sintético Cap. 1)",
    )
    parser.add_argument("-b", "--band", type=int, default=1, help="Índice da banda (1-based)")
    parser.add_argument("--size", type=int, default=5, help="Tamanho da janela (média/mediana)")
    parser.add_argument("--sigma", type=float, default=1.5, help="Sigma do Gaussiano")
    parser.add_argument(
        "-o",
        "--output",
        default=str(out_dir / "filtros_suavizacao.png"),
        help="PNG de saída",
    )
    args = parser.parse_args()

    band = read_band(args.infile, args.band)
    mean, gauss, median = apply_filters(band, size=args.size, sigma=args.sigma)

    panels = [
        ("Original", band),
        (f"Média {args.size}×{args.size}", mean),
        (f"Gaussiano σ={args.sigma}", gauss),
        (f"Mediana {args.size}×{args.size}", median),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(14, 4))
    for ax, (title, img) in zip(axes, panels):
        ax.imshow(percentile_stretch(img), cmap="gray")
        ax.set_title(title, fontsize=10)
        ax.axis("off")
    fig.suptitle(f"Filtros de suavização — banda {args.band}", fontsize=12)
    fig.tight_layout()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"salvo: {out}")


if __name__ == "__main__":
    main()
