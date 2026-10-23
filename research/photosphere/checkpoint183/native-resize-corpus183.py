#!/usr/bin/env python3
"""Run deterministic one-channel/RGB3 probes through native resize wrapper."""
import hashlib
import importlib.util
import json
import struct
from pathlib import Path

from unicorn.arm64_const import *

HERE = Path(__file__).resolve().parent
PROBE_PATH = HERE / "native-resize-followup.py"
MANIFEST_PATH = HERE / "native-resize-corpus183.json"
EXPECTED_MANIFEST_SHA256 = "ac94e34ef817a6ee55abc748d0281d037f903eca583358fc682161138170a971"
SPEC = importlib.util.spec_from_file_location("native_resize_followup", PROBE_PATH)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)

SHAPES = [
    (1, 1, 1, 1),
    (2, 2, 2, 2),
    (3, 3, 3, 3),
    (5, 3, 5, 2),
    (5, 5, 3, 3),
    (7, 5, 4, 3),
    (9, 3, 8, 2),
    (11, 7, 6, 4),
    (8, 7, 5, 7),
    (3, 9, 3, 8),
    (6, 4, 5, 3),
    (12, 8, 1, 1),
]
CHANNELS = (1, 3)
PATTERN_SEEDS = range(9)
SRC_PAD_BYTES = (0, 1, 3)
DST_PAD_BYTES = (0, 2, 1)
SOURCE_PADDING = 0xD3
DESTINATION_PADDING = 0xA5


def sha(data):
    return hashlib.sha256(data).hexdigest()


def generated_case(case_index, src_w, src_h, dst_w, dst_h, channels, seed):
    src_active = src_w * channels
    dst_active = dst_w * channels
    src_stride = src_active + SRC_PAD_BYTES[seed % len(SRC_PAD_BYTES)]
    dst_stride = dst_active + DST_PAD_BYTES[(seed + case_index) % len(DST_PAD_BYTES)]
    source = bytearray([SOURCE_PADDING] * (src_stride * src_h))
    active_source = bytearray()
    for y in range(src_h):
        for x in range(src_w):
            for channel in range(channels):
                value = (y * 41 + x * 17 + channel * 73 + seed * 29 + case_index * 11) & 255
                source[y * src_stride + x * channels + channel] = value
                active_source.append(value)
    destination = bytes([DESTINATION_PADDING] * (dst_stride * dst_h))
    return src_stride, dst_stride, bytes(source), destination, bytes(active_source)


def execute_wrapper(src_w, src_h, dst_w, dst_h, channels, src_stride, dst_stride, source, destination):
    raw = probe.check_elf()
    uc, allocation, events = probe.native_machine(raw)
    source_address = probe.NATIVE_BASE
    destination_address = probe.NATIVE_BASE + 0x20000
    state_address = probe.NATIVE_BASE + 0x40000
    uc.mem_write(source_address, source)
    uc.mem_write(destination_address, destination)
    uc.mem_write(state_address, bytes(0x100))

    # Wrapper args 1..8 occupy x0..x7. Args 9 and 10 are separate 8-byte
    # stack slots: destination stride, then channel count.
    sp = probe.STACK_BASE + 0x8000
    probe.set_reg(uc, UC_ARM64_REG_SP, sp)
    uc.mem_write(sp, struct.pack("<Q", dst_stride) + struct.pack("<Q", channels))
    for register, value in (
        (UC_ARM64_REG_X0, state_address),
        (UC_ARM64_REG_X1, source_address),
        (UC_ARM64_REG_X2, src_w),
        (UC_ARM64_REG_X3, src_h),
        (UC_ARM64_REG_X4, src_stride),
        (UC_ARM64_REG_X5, destination_address),
        (UC_ARM64_REG_X6, dst_w),
        (UC_ARM64_REG_X7, dst_h),
        (UC_ARM64_REG_X30, probe.STOP),
    ):
        probe.set_reg(uc, register, value)
    uc.emu_start(0x39E91C, probe.STOP, count=1_000_000)
    result_code = uc.reg_read(UC_ARM64_REG_X0) & 1
    state = struct.unpack("<20I", uc.mem_read(state_address, 80))
    destination_after = bytes(uc.mem_read(destination_address, dst_stride * dst_h))
    if result_code != 1:
        raise AssertionError(f"native wrapper returned failure for {src_w}x{src_h}->{dst_w}x{dst_h} c{channels}")
    if (state[0], state[1], state[4], state[5], state[6], state[7]) != (
        src_w, src_h, dst_w, dst_h, dst_stride, channels
    ):
        raise AssertionError(f"native wrapper initialized unexpected state: {state!r}")
    return destination_after, state, events


def active_output(full_destination, width, height, channels, stride):
    active = width * channels
    return b"".join(full_destination[y * stride : y * stride + active] for y in range(height))


def main():
    cases = []
    case_index = 0
    for shape_index, shape in enumerate(SHAPES):
        src_w, src_h, dst_w, dst_h = shape
        for channels in CHANNELS:
            for seed in PATTERN_SEEDS:
                src_stride, dst_stride, source, destination, active_source = generated_case(
                    case_index, src_w, src_h, dst_w, dst_h, channels, seed
                )
                result, state, events = execute_wrapper(
                    src_w, src_h, dst_w, dst_h, channels,
                    src_stride, dst_stride, source, destination,
                )
                active = active_output(result, dst_w, dst_h, channels, dst_stride)
                padding_ok = all(
                    result[y * dst_stride + dst_w * channels : (y + 1) * dst_stride]
                    == bytes([DESTINATION_PADDING]) * (dst_stride - dst_w * channels)
                    for y in range(dst_h)
                )
                source_padding_ok = all(
                    source[y * src_stride + src_w * channels : (y + 1) * src_stride]
                    == bytes([SOURCE_PADDING]) * (src_stride - src_w * channels)
                    for y in range(src_h)
                )
                if not padding_ok or not source_padding_ok:
                    raise AssertionError("padding fixture construction/guard failed")
                cases.append(
                    {
                        "case": case_index,
                        "shape_index": shape_index,
                        "seed": seed,
                        "source_width": src_w,
                        "source_height": src_h,
                        "destination_width": dst_w,
                        "destination_height": dst_h,
                        "channels": channels,
                        "source_stride_bytes": src_stride,
                        "destination_stride_bytes": dst_stride,
                        "source_pattern": "active[y*src_stride+x*channels+c]=(y*41+x*17+c*73+seed*29+case*11)&255; row padding=0xd3",
                        "source_active_hex": active_source.hex(),
                        "source_active_sha256": sha(active_source),
                        "native_active_output_hex": active.hex(),
                        "native_active_output_sha256": sha(active),
                        "native_full_destination_sha256": sha(result),
                        "destination_row_padding_preserved": padding_ok,
                        "source_padding_initialized": source_padding_ok,
                        "state_words": [hex(word) for word in state],
                        "intercepted_calls": events,
                    }
                )
                case_index += 1
    manifest = {
        "elf_sha256": probe.ELF_SHA256,
        "native_entry": "0x39e91c",
        "stack_abi": "x0..x7 args1..8; [entry_sp] arg9 destination stride; [entry_sp+8] arg10 channels; each stack slot 8 bytes",
        "case_count": len(cases),
        "active_input_bytes_total": sum(len(bytes.fromhex(c["source_active_hex"])) for c in cases),
        "cases_per_channel_count": {"1": sum(c["channels"] == 1 for c in cases), "3": sum(c["channels"] == 3 for c in cases)},
        "unique_shapes": [list(shape) for shape in SHAPES],
        "pattern_seed_count_per_shape_and_channel": len(PATTERN_SEEDS),
        "padding": {"source_byte": hex(SOURCE_PADDING), "destination_byte": hex(DESTINATION_PADDING), "destination_row_padding_preserved_in_all_cases": all(c["destination_row_padding_preserved"] for c in cases)},
        "total_intercepted_calls": {name: sum(c["intercepted_calls"][name] for c in cases) for name in ("malloc", "free", "memset")},
        "case_outputs_are_native_observations": True,
        "cases": cases,
    }
    encoded = json.dumps(manifest, indent=2) + "\n"
    canonical_digest = sha(encoded.encode())
    if canonical_digest != EXPECTED_MANIFEST_SHA256:
        raise AssertionError(f"corpus manifest hash mismatch: {canonical_digest}")
    MANIFEST_PATH.write_text(encoded)
    print(f"wrote {MANIFEST_PATH} ({len(cases)} cases, {manifest['active_input_bytes_total']} active input bytes)")


if __name__ == "__main__":
    main()
