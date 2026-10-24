#!/usr/bin/env python3
"""Small independent reproduction of the recovered two-view Gamma system.

This is a bounded numeric probe, not a source edit or an image-level parity test.
It evaluates the documented native pair mean gate and the exact 2-camera matrix
assembly used by the current PhotosphereCleanroom photometric solver.
"""

import math


MIN_MEAN = 1.0 / 102.0
GAMMA_MIN = 1.0 / 1.75
GAMMA_MAX = 1.75


def solve_2_camera(mean_a: float, mean_b: float) -> tuple[float, float] | None:
    """Use one pair with n=1; n scales matrix and RHS equally."""
    if mean_a < MIN_MEAN or mean_b < MIN_MEAN:
        return None
    la, lb = math.log(mean_a), math.log(mean_b)
    # M_ii += n + 2n*L_i^2; M_ij = -2n*L_i*L_j; b_i = n.
    aa = 1.0 + 2.0 * la * la
    bb = 1.0 + 2.0 * lb * lb
    ab = -2.0 * la * lb
    det = aa * bb - ab * ab
    x = (bb - ab) / det
    y = (aa - ab) / det
    return max(GAMMA_MIN, min(GAMMA_MAX, x)), max(GAMMA_MIN, min(GAMMA_MAX, y))


def gamma_byte(value: int, exponent: float) -> int:
    return math.trunc((value / 255.0) ** exponent * 255.0)


if __name__ == "__main__":
    print(f"native minimum mean = {MIN_MEAN:.9f} (= {255 * MIN_MEAN:.6f} luma/255)")
    for value in (2, 3):
        print(f"constant luma {value}: normalized={value / 255:.9f}, accepted={value / 255 >= MIN_MEAN}")

    for dark, bright in ((50, 100), (20, 100)):
        solution = solve_2_camera(dark / 255.0, bright / 255.0)
        assert solution is not None
        gd, gb = solution
        print(
            f"constant luma {dark}/{bright}: gamma=({gd:.9f},{gb:.9f}), "
            f"LUT samples=({gamma_byte(dark, gd)},{gamma_byte(bright, gb)})"
        )

    assert solve_2_camera(2 / 255.0, 1.0) is None
    assert solve_2_camera(3 / 255.0, 1.0) is not None
    print("All bounded assertions passed.")
