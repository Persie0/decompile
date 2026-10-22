#!/usr/bin/env python3
"""Execute the selected original multiband ROI area/chunk blocks."""
from __future__ import annotations

import hashlib
import json
import math
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

HERE = Path(__file__).resolve().parent
CHECKPOINT = HERE.parent / "checkpoint190"
sys.dont_write_bytecode = True
sys.path.insert(0, str(CHECKPOINT))
import native_chroma_resize_probe as vm

EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
IMAGE = 0x74000000
STOP = {0x3201F0, 0x320404, 0x3204BC, 0x320204, 0x32026C}


def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def signed32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x & (1 << 31) else x


def disassemble_selected():
    elf = vm.ELF_PATH.read_bytes()
    with vm.ELF_PATH.open("rb") as f:
        from elftools.elf.elffile import ELFFile
        e = ELFFile(f)
        segments = [s for s in e.iter_segments() if s["p_type"] == "PT_LOAD"]
        code = b""; base = 0
        for s in segments:
            if s["p_vaddr"] <= 0x3201A4 and 0x320270 <= s["p_vaddr"] + s["p_filesz"]:
                base, code = s["p_vaddr"], s.data()
                break
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    wanted = {
        0x3201A4, 0x3201A8, 0x3201AC, 0x3201B0, 0x3201B4, 0x3201B8,
        0x3201C0, 0x3201C4,
        0x3201C8, 0x3201CC, 0x3201D0, 0x3201D4,
        0x3201D8, 0x3201DC, 0x3201E0, 0x3201E4, 0x3201E8, 0x3201EC,
        0x3201F0, 0x3201F8, 0x3201FC, 0x320200, 0x320204, 0x320208, 0x32020C, 0x320210,
        0x320220, 0x320224, 0x320228, 0x32022C, 0x320230, 0x320234,
        0x320238, 0x32023C, 0x320240, 0x320244, 0x320248, 0x32024C,
        0x320254, 0x320258, 0x32025C, 0x320260, 0x320264,
        0x320268,
    }
    got = {}
    start, end = 0x3201A4, 0x32026C
    for ins in md.disasm(code[start-base:end-base], start):
        got[ins.address] = {"mnemonic": ins.mnemonic, "op_str": ins.op_str,
                            "bytes": ins.bytes.hex()}
    selected = {a: got[a] for a in wanted if a in got}
    assert set(selected) == wanted, sorted(wanted - set(selected))
    expected = {
        0x3201B0: ("mul", "w8, w9, w8"),
        0x3201B4: ("mov", "w9, #0xcccd"),
        0x3201B8: ("movk", "w9, #0x3d4c, lsl #16"),
        0x3201C0: ("scvtf", "s0, w8"),
        0x3201C4: ("fmov", "s1, w9"),
        0x3201D8: ("fmul", "s0, s0, s1"),
        0x3201DC: ("fcvtzs", "w10, s0"),
        0x3201E0: ("cmp", "w10, w8"),
        0x3201E4: ("csel", "w10, w10, w8, gt"),
        0x3201E8: ("cmp", "w11, w10"),
        0x3201EC: ("b.le", "#0x320404"),
        0x3201C8: ("sub", "w9, w20, w24"),
        0x3201CC: ("mov", "w8, #0x4b40"),
        0x3201D0: ("movk", "w8, #0x4c, lsl #16"),
        0x3201D4: ("mul", "w11, w9, w11"),
        0x320200: ("sdiv", "w8, w8, w9"),
        0x3201F8: ("add", "w9, w9, #1"),
        0x3201FC: ("mov", "w29, w25"),
        0x32020C: ("and", "w8, w29, #0xfffffffe"),
        0x320210: ("sub", "w28, w8, #2"),
        0x320220: ("add", "w9, w8, w9"),
        0x320224: ("sub", "w10, w9, #1"),
        0x320228: ("cmp", "w10, w26"),
        0x32022C: ("csel", "w10, w10, w26, lt"),
        0x320230: ("tst", "w10, #1"),
        0x320234: ("cset", "w8, eq"),
        0x320238: ("cmp", "w26, w9"),
        0x32023C: ("cset", "w9, ge"),
        0x320240: ("cmp", "w28, w25"),
        0x320244: ("and", "w8, w8, w9"),
        0x320248: ("csel", "w27, w25, w28, lt"),
        0x32024C: ("sub", "w8, w10, w8"),
        0x320264: ("stp", "w27, w24, [sp, #0xf0]"),
        0x320268: ("stp", "w8, w20, [sp, #0xf8]"),
    }
    for address, pair in expected.items():
        assert (got[address]["mnemonic"], got[address]["op_str"]) == pair, (hex(address), got[address])
    return {"elf_sha256": hashlib.sha256(elf).hexdigest(),
            "selected_instruction_assertions": [
                {"address": hex(a), **selected[a]} for a in sorted(selected)]}


def run_case(name: str, image_w: int, image_h: int, roi: tuple[int, int, int, int]):
    left, top, right, bottom = roi
    assert 0 <= left <= right < image_w and 0 <= top <= bottom < image_h
    uc = vm.create_vm()
    uc.mem_map(IMAGE, 0x10000)
    uc.mem_write(IMAGE + 0x14, struct.pack("<II", image_w, image_h))
    sp = vm.STACK + 0xE000
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.reg_write(UC_ARM64_REG_X19, IMAGE)
    uc.reg_write(UC_ARM64_REG_X28, vm.HEAP)
    uc.reg_write(UC_ARM64_REG_X30, vm.RETURN)
    uc.reg_write(UC_ARM64_REG_X0, sp + 0x110)
    uc.reg_write(UC_ARM64_REG_X1, IMAGE)
    uc.reg_write(UC_ARM64_REG_W25, left)
    uc.reg_write(UC_ARM64_REG_W26, right)
    uc.reg_write(UC_ARM64_REG_W24, top)
    uc.reg_write(UC_ARM64_REG_W20, bottom)
    stops = []
    watch = set(STOP)
    def hook(emu, address, _size, _user):
        if address in watch:
            stops.append(address)
            emu.emu_stop()
    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(0x3201A4, vm.RETURN, count=1000)
    stop = stops[-1]

    # The area branch multiplies coordinate differences, while chunk sizing
    # divides by the inclusive view height (+1). Keep both quantities explicit.
    roi_span_w, roi_span_h = right - left, bottom - top
    roi_area_math = roi_span_w * roi_span_h
    roi_area_word = roi_area_math & 0xFFFFFFFF
    roi_area = signed32(roi_area_word)
    roi_w, roi_h = roi_span_w + 1, roi_span_h + 1
    full_area_math = image_w * image_h
    full_area_word = full_area_math & 0xFFFFFFFF
    full_area_signed = signed32(full_area_word)
    f32_product = f32(f32(float(full_area_signed)) * f32(0.05))
    float_trunc = math.trunc(f32_product)
    exact_floor = full_area_math // 20
    threshold = max(float_trunc, 5_000_000)
    assert signed32(uc.reg_read(UC_ARM64_REG_W11)) == roi_area
    assert signed32(uc.reg_read(UC_ARM64_REG_W10)) == threshold
    expected_stop = 0x3201F0 if roi_area > threshold else 0x320404
    assert stop == expected_stop, (name, hex(stop), roi_area, threshold)

    chunk = None
    raw_chunk_width = None
    if stop == 0x3201F0:
        watch.remove(0x3201F0)
        uc.reg_write(UC_ARM64_REG_PC, 0x3201F0)
        uc.emu_start(0x3201F0, vm.RETURN, count=1000)
        assert stops[-1] == 0x320204, (name, [hex(x) for x in stops])
        raw_chunk_width = signed32(uc.reg_read(UC_ARM64_REG_W8))
        chunk_budget = 5_000_000
        assert raw_chunk_width == chunk_budget // roi_h, (name, raw_chunk_width, chunk_budget, roi_h)
        watch.remove(0x320204)
        uc.reg_write(UC_ARM64_REG_PC, 0x320204)
        uc.emu_start(0x320204, vm.RETURN, count=1000)
        assert stops[-1] == 0x32026C, (name, [hex(x) for x in stops])
        sp = uc.reg_read(UC_ARM64_REG_SP)
        chunk = {
            "chunk_pixel_budget": chunk_budget,
            "chunk_width_before_alignment": raw_chunk_width,
            "x_offset": signed32(uc.reg_read(UC_ARM64_REG_W2)),
            "view_width": signed32(uc.reg_read(UC_ARM64_REG_W4)),
            "view_height": signed32(uc.reg_read(UC_ARM64_REG_W5)),
            "crop_inclusive": list(struct.unpack("<4i", uc.mem_read(sp + 0xF0, 16))),
        }
        assert chunk["view_height"] == roi_h
    return {
        "name": name, "image_size": [image_w, image_h],
        "roi_inclusive_xyxy": list(roi), "roi_coordinate_span": [roi_span_w, roi_span_h],
        "roi_inclusive_view_size": [roi_w, roi_h],
        "roi_span_area_mathematical": roi_area_math,
        "roi_span_area_wrapped_u32": roi_area_word,
        "roi_span_area_signed_i32": roi_area,
        "full_image_area_mathematical": full_area_math,
        "full_image_area_wrapped_u32": full_area_word,
        "full_image_area_signed_i32": full_area_signed,
        "f32_0_05": f32(0.05), "f32_product_before_truncation": f32_product,
        "f32_trunc": float_trunc, "exact_integer_floor_area_over_20": exact_floor,
        "native_area_threshold": threshold, "native_chunk_pixel_budget": 5_000_000,
        "native_branch_pc": hex(stop), "chunk_first_iteration": chunk,
    }


def main():
    ins = disassemble_selected()
    cases = [
        run_case("small_roi_direct", 100, 100, (0, 0, 20, 20)),
        run_case("over_five_percent_splits", 20000, 10000, (0, 0, 11001, 1001)),
        run_case("hard_floor_threshold_splits", 10000, 10000, (0, 0, 2501, 2001)),
        run_case("f32_differs_from_exact_floor", 100000012, 1, (0, 0, 1, 0)),
        run_case("roi_height_above_cap", 3, 5_000_003, (0, 0, 1, 5_000_002)),
        run_case("odd_origin_even_boundary", 10000, 10000, (3, 5, 5000, 6000)),
        run_case("very_small_image", 1, 1, (0, 0, 0, 0)),
        run_case("signed_negative_area_wrap", 50000, 50000, (0, 0, 49000, 49000)),
        run_case("positive_area_wrap", 70000, 70000, (0, 0, 69999, 69999)),
        run_case("roi_area_wraps_to_zero", 70000, 70000, (0, 0, 65536, 65536)),
    ]
    assert cases[1]["native_area_threshold"] == 10_000_000
    assert cases[2]["native_area_threshold"] == 5_000_000
    assert cases[2]["native_branch_pc"] == "0x3201f0"
    assert cases[3]["f32_trunc"] != cases[3]["exact_integer_floor_area_over_20"]
    assert cases[4]["chunk_first_iteration"]["chunk_width_before_alignment"] == 0
    assert cases[4]["chunk_first_iteration"]["view_width"] == 0
    assert cases[5]["native_branch_pc"] == "0x3201f0"
    assert cases[6]["native_branch_pc"] == "0x320404"
    assert cases[7]["roi_span_area_mathematical"] > 0x7FFFFFFF
    assert cases[7]["roi_span_area_signed_i32"] < 0
    assert cases[7]["native_branch_pc"] == "0x320404"
    assert cases[8]["roi_span_area_mathematical"] > 0xFFFFFFFF
    assert 0 < cases[8]["roi_span_area_wrapped_u32"] <= 0x7FFFFFFF
    assert cases[8]["native_branch_pc"] == "0x3201f0"
    assert cases[9]["roi_span_area_mathematical"] == 1 << 32
    assert cases[9]["roi_span_area_signed_i32"] == 0
    assert cases[9]["native_branch_pc"] == "0x320404"
    for index in (1, 2, 5):
        crop = cases[index]["chunk_first_iteration"]["crop_inclusive"]
        x0, y0, x1, y1 = crop
        assert cases[index]["chunk_first_iteration"]["view_width"] == x1 - x0 + 1
        assert cases[index]["chunk_first_iteration"]["view_height"] == y1 - y0 + 1
        assert x1 < cases[index]["roi_inclusive_xyxy"][2] and x1 & 1
    report = {**ins, "probe": "Selected original instructions only: 0x3201a4–0x32026c; native execution stops before ROI-view helper.",
              "assertions": {"f32_0_05_literal_bits": "0x3d4ccccd",
                             "area_threshold_literal": "0x004c4b40 = 5,000,000 lower bound",
                             "chunk_budget_literal": "0x004c4b40 = 5,000,000 pixels",
                             "image_and_roi_products_wrap_modulo_2_32": True,
                             "products_are_interpreted_as_signed_i32": True,
                             "roi_cap_uses_coordinate_differences": True,
                             "chunk_divisor_uses_inclusive_height": True,
                             "threshold_is_max_of_f32_five_percent_and_5m": True,
                             "chunk_budget_is_fixed_5m_pixels": True,
                             "threshold_branch_and_chunk_cases_pass": True,
                             "height_above_cap_zero_width_observed": True},
              "cases": cases}
    out = HERE / "performance-work-bound-probe.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"cases": len(cases), "selected_instructions": len(ins["selected_instruction_assertions"]),
                      "elf_sha256": ins["elf_sha256"], "result": str(out)}, indent=2))


if __name__ == "__main__":
    main()
