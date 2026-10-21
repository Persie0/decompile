"""Independent scalar contracts for the mapped inverse-pyramid kernels."""
from __future__ import annotations


def _sat_i16(value: int) -> int:
    return min(32767, max(-32767, value))


def _trunc_div3(value: int) -> int:
    """C/C++ signed integer division: truncate toward zero."""
    return value // 3 if value >= 0 else -((-value) // 3)


def _mean3(a: int, b: int, c: int) -> int:
    return _sat_i16(_trunc_div3(a + b + c))


def _q90(a: int, b: int) -> int:
    return _sat_i16(((a * 0x7333 + b * 0x0CCD) * 2 + 0x8000) >> 16)


def _qhalf(a: int, b: int) -> int:
    return _sat_i16(((a + b) * 0x8000 + 0x8000) >> 16)


def _q801010(left: int, center: int, right: int) -> int:
    return _sat_i16(((center * 0x6666 + (left + right) * 0x0CCD) * 2 + 0x8000) >> 16)


def inverse_axis(
    values: list[int], out_len: int | None = None, *, saturate: bool = True, narrow: bool = True
) -> list[int]:
    """Upsample one axis using the native signed-16 Q16 phase table.

    Output samples follow the `2n-1` grid, optionally omitting its final sample
    (`2n-2`). The final 90/10 edge phase therefore exists only when the full
    even endpoint is present.
    """
    n = len(values)
    if n < 2:
        raise ValueError("inverse pyramid axis requires at least two samples")
    if out_len is None:
        out_len = 2 * n - 1
    if out_len not in (2 * n - 2, 2 * n - 1):
        raise ValueError("output axis length must be 2n-2 or 2n-1")
    out: list[int] = []
    def store(value: int) -> int:
        if saturate:
            return _sat_i16(value)
        if narrow:
            return ((value + 0x8000) & 0xFFFF) - 0x8000
        return value
    for k in range(out_len):
        if k == 0:
            out.append(store(((values[0] * 0x7333 + values[1] * 0x0CCD) * 2 + 0x8000) >> 16))
        elif k & 1:
            out.append(store(((values[k // 2] + values[k // 2 + 1]) * 0x8000 + 0x8000) >> 16))
        elif k == 2 * n - 2:
            out.append(store(((values[-1] * 0x7333 + values[-2] * 0x0CCD) * 2 + 0x8000) >> 16))
        else:
            i = k // 2
            out.append(store(((values[i] * 0x6666 + (values[i - 1] + values[i + 1]) * 0x0CCD) * 2 + 0x8000) >> 16))
    return out


def inverse_upsample_reference(
    source: list[list[int]], out_width: int, *, process_final_interior_row: bool = True
) -> list[list[int]]:
    """Scalar reference for the region handled by FUN_0042da60.

    The native caller handles the outer top/bottom borders separately. This
    function returns those rows as zero and models the kernel's final-row flag.
    Its supported native height is exactly `2 * source_height - 1`.
    """
    if not source or not source[0]:
        raise ValueError("source image must be non-empty")
    width = len(source[0])
    if any(len(row) != width for row in source):
        raise ValueError("all source rows must have the same width")
    if out_width not in (2 * width - 2, 2 * width - 1):
        raise ValueError("output width must be 2n-2 or 2n-1")

    horizontal = [inverse_axis(row, out_width, saturate=False) for row in source]
    out_height = 2 * len(source) - 1
    out = [[0] * out_width for _ in range(out_height)]
    last_row = out_height - 2 if process_final_interior_row else out_height - 3
    for x in range(out_width):
        vertical = inverse_axis([row[x] for row in horizontal])
        for y in range(1, last_row + 1):
            out[y][x] = vertical[y]
    return out


def full_plane_reference(
    source: list[list[int]], out_width: int, out_height: int, base: list[list[int]] | None = None
) -> list[list[int]]:
    """Complete plane collapse: unsaturated horizontal scratch, then vertical Q16 add."""
    if not source or not source[0]:
        raise ValueError("source image must be non-empty")
    width = len(source[0])
    height = len(source)
    if any(len(row) != width for row in source):
        raise ValueError("all rows must have the same width")
    if out_width not in (2 * width - 2, 2 * width - 1):
        raise ValueError("output width must be 2n-2 or 2n-1")
    if out_height not in (2 * height - 2, 2 * height - 1):
        raise ValueError("output height must be 2n-2 or 2n-1")
    horizontal = [inverse_axis(row, out_width, saturate=False) for row in source]
    out = [
        [inverse_axis([horizontal[y][x] for y in range(height)], out_height,
                      saturate=False, narrow=False)[oy]
         for x in range(out_width)]
        for oy in range(out_height)
    ]
    if base is not None:
        if len(base) != out_height or any(len(row) != out_width for row in base):
            raise ValueError("base plane dimensions must match output dimensions")
        out = [[_sat_i16(out[y][x] + base[y][x]) for x in range(out_width)]
               for y in range(out_height)]
    else:
        out = [[_sat_i16(value) for value in row] for row in out]
    return out


def full_plane_byte_reference(
    source: list[list[int]], out_width: int, out_height: int, base: list[list[int]] | None = None
) -> list[list[int]]:
    """Byte reconstruction with native signed-base and rounded Q7 increment."""
    coeffs = full_plane_reference(source, out_width, out_height)
    if base is None:
        base = [[0] * out_width for _ in range(out_height)]
    if len(base) != out_height or any(len(row) != out_width for row in base):
        raise ValueError("base plane dimensions must match output dimensions")
    out = []
    for y, row in enumerate(coeffs):
        out_row = []
        for x, coefficient in enumerate(row):
            base_signed = base[y][x] if base[y][x] < 128 else base[y][x] - 256
            adjustment = (coefficient + 0x7F) >> 7
            out_row.append(min(255, max(0, base_signed + adjustment)))
        out.append(out_row)
    return out


def edge_pass(rows: list[list[int]]) -> None:
    """Apply one in-place native-contract horizontal boundary pass.

    For width >= 6, the helper updates p1 first, then derives p0 from that
    updated value. The last output uses old neighbors, then the penultimate
    output sees the updated last sample. Rows are independent.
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
    assert _q90(1000, 0) == 900
    assert _q90(-1000, 0) == -900
    assert _qhalf(-1, 0) == 0
    assert _sat_i16(-34000) == -32767
    assert _q801010(100, 200, 300) == 200
    assert _mean3(-1, -1, 0) == 0
    assert _mean3(-32768, -32768, -32768) == -32767
    assert inverse_axis([0, 10, 20, 30]) == [1, 5, 10, 15, 20, 25, 29]
    short = [[-4, 0, 5, 11, 24]]
    before = [short[0][:]]
    edge_pass(short)
    assert short == before


if __name__ == "__main__":
    _self_test()
    print("inverse-pyramid scalar reference: phase and edge checks passed")

