#!/usr/bin/env python3
"""Diagnostic vectors for the recovered Photo Sphere mask feather.

This is a scalar reference for fixture construction only. It does not execute
or prove native code. Each mask pixel is treated as an occupancy bit; at the
selected feather levels the local 3x3 sum scales a signed coefficient by /9
with truncation toward zero. The output deliberately contrasts unit and
100-valued masks so a caller oracle can expose the fill-value mismatch.
"""

from __future__ import annotations

from math import trunc


def trunc_div(numerator: int, denominator: int) -> int:
    return trunc(numerator / denominator)


def neighborhood_sum(mask: list[list[int]], x: int, y: int, *, wrap_x: bool = False) -> int:
    height = len(mask)
    width = len(mask[0]) if height else 0
    total = 0
    for dy in (-1, 0, 1):
        yy = y + dy
        if yy < 0 or yy >= height:
            continue
        for dx in (-1, 0, 1):
            xx = x + dx
            if wrap_x and width:
                xx %= width
            if 0 <= xx < width:
                total += mask[yy][xx]
    return total


def feathered_coefficient(coefficient: int, local_sum: int) -> int:
    return trunc_div(coefficient * local_sum, 9)


def main() -> None:
    masks = {
        "one center": [[0, 0, 0], [0, 1, 0], [0, 0, 0]],
        "three in row": [[0, 0, 0], [1, 1, 1], [0, 0, 0]],
        "all occupied": [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
    }
    coefficients = (32767, 1000, -1000, -32768)
    for label, unit_mask in masks.items():
        unit_sum = neighborhood_sum(unit_mask, 1, 1)
        hundred_sum = neighborhood_sum(
            [[100 * value for value in row] for row in unit_mask], 1, 1
        )
        print(f"{label}: unit_S={unit_sum} fill100_S={hundred_sum}")
        for coefficient in coefficients:
            unit = feathered_coefficient(coefficient, unit_sum)
            fill100 = feathered_coefficient(coefficient, hundred_sum)
            print(f"  coeff={coefficient:6d} unit={unit:6d} fill100={fill100:7d}")


if __name__ == "__main__":
    main()
