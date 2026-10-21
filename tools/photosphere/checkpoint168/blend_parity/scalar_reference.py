"""Independent scalar reference for the mapped alternate-collapse edge pass.

The normal inverse upsample kernel still needs its complete 2D phase table.
This module only implements the separately recovered width>=6 edge helper
(`FUN_0042cc34`) and its caller's two-pass repetition.
"""

from __future__ import annotations


def _sat_i16(value: int) -> int:
    return min(32767, max(-32767, value))


def _trunc_div3(value: int) -> int:
    """C/C++ signed integer division: truncate toward zero."""
    return value // 3 if value >= 0 else -((-value) // 3)


def _mean3(a: int, b: int, c: int) -> int:
    return _sat_i16(_trunc_div3(a + b + c))


def edge_pass(rows: list[list[int]]) -> None:
    """Apply one in-place native-contract horizontal boundary pass.

    For width >= 6, the helper updates p1 first, then derives p0 from that
    updated value. The last output uses old neighbors, then the penultimate
    output sees the updated last sample. Rows are independent;
    each list is the logical row, so any byte stride/padding is outside this
    compact reference representation.
    """
    if not rows or len(rows[0]) < 6:
        return
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("all rows must have the same width")
    for row in rows:
        old = row[:]
        row[1] = _mean3(old[0], old[1], old[2])
        row[0] = _mean3(old[-1], old[0], row[1])
        row[-1] = _mean3(old[0], old[-1], old[-2])
        row[-2] = _mean3(old[-3], old[-2], row[-1])


def alternate_collapse_edge_correction(rows: list[list[int]]) -> None:
    """Run the two ordered edge passes used before each alternate upsample."""
    edge_pass(rows)
    edge_pass(rows)


def _self_test() -> None:
    row = [[0, 30, 60, 90, 120, 150]]
    alternate_collapse_edge_correction(row)
    assert row == [[66, 50, 60, 90, 91, 83]], row

    # Native signed division truncates toward zero, then clamps to avoid -32768.
    assert _mean3(-1, -1, 0) == 0
    assert _mean3(-32768, -32768, -32768) == -32767

    # Widths below six are untouched by the native helper.
    short = [[-4, 0, 5, 11, 24]]
    before = [short[0][:]]
    edge_pass(short)
    assert short == before


if __name__ == "__main__":
    _self_test()
    print("alternate edge scalar reference: 3 contract checks passed")
