# SPDX-License-Identifier: MIT
"""Check a COMSOL sweep CSV, including mesh ordering and analytical normalization."""
import csv
import math
import sys
from pathlib import Path


def check(path):
    errors = {}
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.reader(line for line in f if line.strip() and not line.startswith("%")):
            mode, n, err2, ref2, rel = map(float, row)
            if (mode, n) in errors:
                raise ValueError("duplicate case")
            if not math.isclose(ref2, .25, rel_tol=1e-7):
                raise ValueError("reference integral differs from 1/4")
            if not (0 < rel < 1 and math.isclose(rel**2, err2/ref2, rel_tol=1e-7)):
                raise ValueError("invalid L2 normalization")
            errors[mode, n] = rel
    if set(errors) != {(k, n) for k in (1, 2) for n in (8, 16, 32)}:
        raise ValueError("expected both modes on three meshes")
    for k in (1, 2):
        rates = [math.log2(errors[k,n]/errors[k,2*n]) for n in (8, 16)]
        if min(rates) < 2.8 or max(rates) > 3.2 or errors[k,32] > 1e-4:
            raise ValueError(f"unexpected convergence in mode {k}")
        print(f"mode {k}: orders {rates[0]:.4f}, {rates[1]:.4f}; L2 {errors[k,32]:.4e}")


if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv) > 1 else "reference.csv"))
