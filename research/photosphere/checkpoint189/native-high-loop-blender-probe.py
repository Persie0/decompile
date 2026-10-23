#!/usr/bin/env python3
"""Verify the state+0x10 blender dispatch in the pinned native ELF."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
ELF_PATH = ROOT / "native/liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

def load():
    raw = ELF_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == EXPECTED, digest
    with ELF_PATH.open("rb") as f:
        elf = ELFFile(f)
        loads = [{"type": s["p_type"], "vaddr": s["p_vaddr"], "offset": s["p_offset"], "filesz": s["p_filesz"]}
                 for s in elf.iter_segments()]
        relocs = {r.entry["r_offset"]: r.entry["r_addend"] for sec in elf.iter_sections()
                  if sec["sh_type"] == "SHT_RELA" for r in sec.iter_relocations()}
    return raw, loads, relocs, digest

def disasm(raw, loads, start, size):
    seg = next(s for s in loads if s["type"] == "PT_LOAD" and s["vaddr"] <= start
               and start + size <= s["vaddr"] + s["filesz"])
    off = seg["offset"] + start - seg["vaddr"]
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    return {i.address: {"mnemonic": i.mnemonic, "operands": i.op_str}
            for i in md.disasm(raw[off:off+size], start)}

def cstring(raw, loads, address):
    seg = next(s for s in loads if s["type"] == "PT_LOAD" and s["vaddr"] <= address < s["vaddr"] + s["filesz"])
    off = seg["offset"] + address - seg["vaddr"]
    return raw[off:raw.index(b"\0", off)].decode("ascii")

def check(ins, addr, mnemonic=None, operands=None):
    item = ins[addr]
    if mnemonic is not None: assert item["mnemonic"] == mnemonic, (hex(addr), item)
    if operands is not None: assert item["operands"] == operands, (hex(addr), item)

raw, loads, relocs, digest = load()
factory = disasm(raw, loads, 0x31c618, 0x560)
ctor_multi = disasm(raw, loads, 0x31f140, 0x1d0)
ctor_nonblend = disasm(raw, loads, 0x31f118, 0x30)
stitcher_ctor = disasm(raw, loads, 0x31cc5c, 0x80)
renderer_dispatch = disasm(raw, loads, 0x31d32c, 0x50)
renderer_loop_call = disasm(raw, loads, 0x31d6e0, 0x80)
loop = disasm(raw, loads, 0x31e8ac, 0x760)
no_mask_getter = disasm(raw, loads, 0x332f64, 0x10)
will_blend = disasm(raw, loads, 0x31fdcc, 0x240)
blend = disasm(raw, loads, 0x320058, 0x7c0)

# Config +0x34 selects the mask provider; config +0x30 independently selects
# the blender implementation (multiband when >= 1, NonBlending otherwise).
check(factory, 0x31c6c8, "ldr", "w8, [x20, #0x34]")
check(factory, 0x31c6cc, "cmp", "w8, #2")
check(factory, 0x31c6d4, "cmp", "w8, #1")
check(factory, 0x31cad0, "ldr", "w8, [x20, #0xc]")
check(factory, 0x31cae4, "bl", "#0x31f140")
check(factory, 0x31caec, "bl", "#0x31f118")
check(ctor_multi, 0x31f2e0, "adrp", "x8, #0x40c000")
check(ctor_multi, 0x31f2e8, "add", "x8, x8, #0xff8")
check(ctor_multi, 0x31f2f4, "str", "x8, [x19]")
check(ctor_nonblend, 0x31f124, "adrp", "x9, #0x40c000")
check(ctor_nonblend, 0x31f134, "stp", "x9, x8, [x0]")

MULTI_VT, NONBLEND_VT = 0x40cff8, 0x40cf80
assert relocs[MULTI_VT - 8] == 0x40d088
assert relocs[0x40d090] == 0x8b4ef
assert cstring(raw, loads, 0x8b4ef) == "N9cityblock8portable12_GLOBAL__N_129YUVMonolithicMultibandBlenderE"
assert relocs[NONBLEND_VT - 8] == 0x40cfd0
assert relocs[0x40cfd8] == 0x8b499
assert cstring(raw, loads, 0x8b499) == "N9cityblock8portable12_GLOBAL__N_118NonBlendingBlenderE"
assert relocs[MULTI_VT + 0x18] == 0x31fdcc
assert relocs[MULTI_VT + 0x20] == 0x320058
assert relocs[NONBLEND_VT + 0x18] == 0x31f334
assert relocs[NONBLEND_VT + 0x20] == 0x31f360

# The stitcher stores its processor/blender at state +0x10 and mapper at +0x18.
check(stitcher_ctor, 0x31ccc8, "stp", "x20, x21, [x0, #0x10]")
check(stitcher_ctor, 0x31ccd4, "stp", "x9, x19, [x0]")
# The renderer passes config byte +0x28, then the wrapper masks it to bit 0.
check(renderer_loop_call, 0x31d740, "ldrb", "w3, [x26, #0x28]")
check(renderer_dispatch, 0x31d348, "and", "w3, w3, #1")
# High loop first calls blender slot +0x18 (WillItBlend); on true it fetches
# provider RLE data through slot +0x28 and calls blender slot +0x20 (Blend).
check(loop, 0x31ec74, "ldp", "x0, x2, [x21, #0x10]")
check(loop, 0x31ec80, "ldr", "x8, [x8, #0x18]")
check(loop, 0x31ec84, "blr", "x8")
check(loop, 0x31ec88, "tbz", "w0, #0, #0x31ed20")
check(loop, 0x31ecc4, "ldr", "x8, [x8, #0x28]")
check(loop, 0x31ecc8, "blr", "x8")
check(loop, 0x31ece8, "ldr", "x8, [x8, #0x20]")
check(loop, 0x31ecec, "blr", "x8")
check(loop, 0x31ecf0, "mov", "w24, #1")
# NoMask +0x20 returns null; the loop immediately dispatches through that
# result's vptr, so the unrelated config-byte gate must protect reachability.
check(no_mask_getter, 0x332f64, "mov", "x0, xzr")
check(no_mask_getter, 0x332f68, "ret", "")
check(loop, 0x31ec64, "ldr", "x8, [x0]")
# Slot+0x18 throws the exact WillItBlend initialization assertion; slot+0x20
# throws the Blend initialization assertion and contains the blend-pyramid work.
assert cstring(raw, loads, 0x595d7) == "Init() must be called before WillItBlend()."
assert cstring(raw, loads, 0x60648) == "Init() must be called before Blend()."
check(will_blend, 0x31ffcc, "adrp", "x1, #0x59000")
check(will_blend, 0x31ffd4, "add", "x1, x1, #0x5d7")
check(blend, 0x3206cc, "adrp", "x1, #0x60000")
check(blend, 0x3206d4, "add", "x1, x1, #0x648")
# Confirm the provider's RLE mask callback is the call before the blender call.
assert relocs[0x40d5f8 + 0x28] == 0x33262c
assert relocs[0x40d760 + 0x28] == 0x334f20

result = {
    "elf_sha256": digest,
    "address_space": "ARM64 little-endian ELF virtual addresses",
    "factory": {
        "mask_mode_config_offset": "0x34",
        "processor_level_config_offset": "0x30",
        "multiband_branch": "config+0x30 >= 1 calls 0x31f140; final vptr 0x40cff8",
        "nonblending_branch": "config+0x30 < 1 calls 0x31f118; vptr 0x40cf80",
        "provider_mode_branch": "config+0x34 independently selects GlobalVoronoi (0), NoMask (1), FullProjection (2)"
    },
    "processor": {
        "state_field": "+0x10",
        "multiband_rtti": cstring(raw, loads, 0x8b4ef),
        "multiband_vptr": hex(MULTI_VT),
        "slot_18": hex(relocs[MULTI_VT + 0x18]),
        "slot_20": hex(relocs[MULTI_VT + 0x20]),
        "slot_18_method_assertion": cstring(raw, loads, 0x595d7),
        "slot_20_method_assertion": cstring(raw, loads, 0x60648),
        "nonblending_rtti": cstring(raw, loads, 0x8b499),
        "nonblending_slots_18_20": [hex(relocs[NONBLEND_VT + x]) for x in (0x18, 0x20)]
    },
    "high_loop": {
        "loop_gate": "renderer input config byte +0x28, masked to bit 0 at 0x31d348 before the call to 0x31e8ac",
        "blender_will_it_blend_call": "0x31ec74-0x31ec84 via state+0x10 slot+0x18",
        "false_result": "branches to the high-child per-index progress update at 0x31ed20 without fetching a mask or calling Blend",
        "true_result_mask_callback": "0x31ecc4-0x31ecc8 via mask provider state+8 slot+0x28",
        "blend_call": "0x31ece8-0x31ecec via state+0x10 slot+0x20",
        "blend_impl_multiband": "0x320058 (YUVMonolithicMultibandBlender::Blend by vtable/RTTI and assertion string)",
        "run_length_mask_provider_slots": {"GlobalVoronoiMaskGenerator": "0x33262c", "FullProjectionMaskGenerator": "0x334f20"}
    },
    "negative_evidence": [
        "The factory's config+0x34 provider mode and config+0x30 blender-level choice are separate fields; this probe does not connect the runtime high-loop flag at input config+0x28 to provider mode 1.",
        "NoMaskGenerator slot+0x20 returns null while the high loop dereferences its returned pointer; mode-1 reachability remains unresolved unless an upstream guard prevents this loop.",
        "The high-child denominator remains a camera-entry count and its numerator is vector position; identifying Blend calls does not make that callback a calibrated stage weight or prove every ID performs a Blend."
    ]
}
out = HERE.with_suffix(".json")
out.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"ok": True, "sha256": digest, "output": str(out), "verified": ["factory branch", "RTTI/vtables", "high-loop virtual calls", "Blend/WillItBlend assertions"]}))
