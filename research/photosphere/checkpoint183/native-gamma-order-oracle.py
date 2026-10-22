#!/usr/bin/env python3
"""Execute native GammaAdjuster pairwise coefficient assembly on synthetic stats."""
import hashlib
import importlib.util
import json
import math
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

HERE = Path(__file__).resolve().parent
PROBE_PATH = HERE / "native-resize-followup.py"
OUT_PATH = HERE / "native-gamma-order-oracle.json"
EXPECTED_NATIVE_MATRIX_SHA256 = "609a3dd76922d83d55fd53aaab716c8bb8c921d072cc4f1e408b777ba9ebcb92"
EXPECTED_NATIVE_RHS_SHA256 = "e1bdbf186478b66d8884f4d518b524e94c400f0b213fe21166cdd10c61b0dca6"
SPEC = importlib.util.spec_from_file_location("native_resize_followup", PROBE_PATH)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def execute_pairwise_assembly():
    uc, _allocation, events = probe.native_machine(probe.check_elf())
    sp = probe.STACK_BASE + 0x8000
    base = probe.NATIVE_BASE
    counts_address = base
    logs_address = base + 0x100
    matrix_address = base + 0x200
    rhs_address = base + 0x300
    bitset_address = base + 0x400

    # Two symmetric accepted overlaps. Row-major log[i,j] is explicitly the
    # normalized mean belonging to camera j, as recovered from collector stores.
    count_matrix = (0, 6, 6, 0)
    source_means = (100, 120)
    directed_logs = tuple(math.log(source_means[j] / 255.0) for i in range(2) for j in range(2))
    uc.mem_write(counts_address, struct.pack("<4I", *count_matrix))
    uc.mem_write(logs_address, struct.pack("<4d", *directed_logs))
    uc.mem_write(matrix_address, bytes(4 * 8))
    uc.mem_write(rhs_address, bytes(2 * 8))
    uc.mem_write(bitset_address, bytes(8))
    uc.mem_write(sp, bytes(0x200))
    uc.mem_write(sp + 8, struct.pack("<d", 1.0))
    uc.mem_write(sp + 0x14, struct.pack("<I", 5))
    uc.mem_write(sp + 0x158, struct.pack("<Q", matrix_address))
    uc.mem_write(sp + 0x160, struct.pack("<Q", 2))
    uc.mem_write(sp + 0x170, struct.pack("<Q", rhs_address))
    for register, value in (
        (UC_ARM64_REG_SP, sp),
        (UC_ARM64_REG_X20, 2),
        (UC_ARM64_REG_X21, counts_address),
        (UC_ARM64_REG_X24, logs_address),
        (UC_ARM64_REG_X25, bitset_address),
        (UC_ARM64_REG_X30, probe.STOP),
    ):
        probe.set_reg(uc, register, value)

    def stop_before_next_native_stage(machine, address, _size, _user_data):
        if address == 0x3417C8:
            machine.emu_stop()

    uc.hook_add(UC_HOOK_CODE, stop_before_next_native_stage)
    uc.emu_start(0x3416AC, 0x3417C8, count=100_000)
    if uc.reg_read(UC_ARM64_REG_PC) != 0x3417C8:
        raise AssertionError("native coefficient span did not reach its expected end")
    if any(events.values()):
        raise AssertionError(f"unexpected intercepted external calls in coefficient span: {events}")
    matrix_bytes = bytes(uc.mem_read(matrix_address, 4 * 8))
    rhs_bytes = bytes(uc.mem_read(rhs_address, 2 * 8))
    return {
        "elf_sha256": probe.ELF_SHA256,
        "entry": "0x3416ac",
        "stop_before": "0x3417c8",
        "native_code_span_only": True,
        "external_calls_intercepted": events,
        "camera_count": 2,
        "overlap_count_matrix_row_major": list(count_matrix),
        "accepted_pair_count": 6,
        "minimum_pair_count_exclusive": 5,
        "g": 1.0,
        "source_means_byte_luma": list(source_means),
        "normalized_log_matrix_row_major": list(directed_logs),
        "input_log_ownership": "log[i*n+j] = log(normalized_mean of source camera j); directly supplied at coefficient-span boundary based on collector store trace",
        "native_matrix_row_major": list(struct.unpack("<4d", matrix_bytes)),
        "native_rhs": list(struct.unpack("<2d", rhs_bytes)),
        "native_matrix_bytes_sha256": sha(matrix_bytes),
        "native_rhs_bytes_sha256": sha(rhs_bytes),
        "matrix_bytes_hex": matrix_bytes.hex(),
        "rhs_bytes_hex": rhs_bytes.hex(),
        "bitset_bytes_hex": bytes(uc.mem_read(bitset_address, 8)).hex(),
    }


def main():
    result = execute_pairwise_assembly()
    if result["native_matrix_bytes_sha256"] != EXPECTED_NATIVE_MATRIX_SHA256:
        raise AssertionError(f"native matrix hash changed: {result['native_matrix_bytes_sha256']}")
    if result["native_rhs_bytes_sha256"] != EXPECTED_NATIVE_RHS_SHA256:
        raise AssertionError(f"native rhs hash changed: {result['native_rhs_bytes_sha256']}")
    OUT_PATH.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
