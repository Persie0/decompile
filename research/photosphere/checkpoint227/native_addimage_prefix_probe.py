#!/usr/bin/env python3
"""Bounded execution of original GCam AlignmentEstimator::AddImage function PREFIX.

Calls original 0x11d570 with a minimal estimator and a real null-correction
camera, intercepting only the virtual index/count provider and imported tanf.
The original AddImage body, camera clone and mismatch-width branch execute;
the test stops at 0x11d5f0 before feature-vector allocations/registration.
This is NOT a complete AddImage or feature-ray parity claim.
"""
import importlib.util
import json
import math
import struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
import traceback
from unicorn.arm64_const import (
    UC_ARM64_REG_S0, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4,
    UC_ARM64_REG_X8, UC_ARM64_REG_SP, UC_ARM64_REG_X30,
    UC_ARM64_REG_PC, UC_ARM64_REG_W0,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROBE = ROOT / "research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec = importlib.util.spec_from_file_location("checkpoint218", PROBE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert mod.SHA == SHA

def words(v, obj):
    return list(struct.unpack("<9I", v.uc.mem_read(obj + 8, 36)))

def execute(name, fov, decoded_size, index, matcher_width):
    vm = mod.VM()
    tanf_stub = vm.ns["RET"] + 0x480
    vm.uc.mem_write(0x415188, struct.pack("<Q", tanf_stub))
    tangent = []
    def tanf(v):
        arg = v.uc.reg_read(UC_ARM64_REG_S0)
        val = mod.bits(math.tan(mod.value(arg)))
        tangent.append([arg, val])
        v.uc.reg_write(UC_ARM64_REG_S0, val)
        v.ret()
    vm.overrides[tanf_stub] = tanf

    camera = vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0, mod.bits(fov))
    vm.call(0x331344, camera, 1600, 1200)
    vm.call(0x3317bc, camera, *decoded_size)
    original = words(vm, camera)
    assert vm.u64(camera) == 0x40d540 and vm.u64(camera + 0x30) == 0

    provider = vm.alloc(0x20)
    vtable = vm.alloc(0x80)
    index_stub = vm.ns["RET"] + 0x580
    vm.uc.mem_write(provider, struct.pack("<Q", vtable))
    vm.uc.mem_write(vtable + 0x20, struct.pack("<Q", index_stub))
    observed = {"index_calls": 0, "clone_seen": False, "width_mismatch_branch": False}
    def count(v):
        observed["index_calls"] += 1
        v.ret(index)
    vm.overrides[index_stub] = count

    estimator = vm.alloc(0x130)
    vm.uc.mem_write(estimator + 0x78, struct.pack("<Q", provider))
    vm.uc.mem_write(estimator + 0x88, struct.pack("<I", matcher_width))
    pose = vm.alloc(0x40)

    def native_hook(uc, pc, size, _):
        if pc == 0x11d5c8:
            p = uc.reg_read(UC_ARM64_REG_X0)
            observed.update(clone_seen=True, clone_pointer=p,
                cloned_words=words(vm, p),
                clone_correction_pointer=vm.u64(p + 0x30))
        elif pc == 0x11e0b0:
            # 0x11e0b0..0x11e144 only formats the width-mismatch
            # diagnostic using uninitialized Android logging globals.
            # Bypass ONLY that diagnostic; the original +0x68 camera
            # virtual call at 0x11e148..0x11e158 executes unchanged.
            observed["width_mismatch_branch"] = True
            observed["native_logging_skipped"] = True
            uc.reg_write(UC_ARM64_REG_PC, 0x11e148)
        elif pc == 0x11d5f0:
            p = uc.reg_read(UC_ARM64_REG_X28) if False else observed.get("clone_pointer")
            assert p, "no camera clone produced"
            observed.update(terminated_at="0x11d5f0",
                final_cloned_words=words(vm, p),
                final_camera_correction_pointer=vm.u64(p + 0x30),
                source_unchanged=original == words(vm, camera))
            uc.reg_write(UC_ARM64_REG_PC, vm.ns["RET"])
    trace = []
    def trace_width_branch(uc, pc, size, _):
        if 0x11e0b0 <= pc < 0x11e230 or 0x3fb000 <= pc < 0x3fc100:
            trace.append(hex(pc))
    vm.uc.hook_add(UC_HOOK_CODE, native_hook)
    vm.uc.hook_add(UC_HOOK_CODE, trace_width_branch)

    # The native AddImage prefix reads only estimator+0x78/+0x88,
    # input camera x3, and index-provider vcall; x1/x2/x4 are saved,
    # but not dereferenced before the bounded stop.
    try:
        vm.call(0x11d570, estimator, 0, 0, camera, pose)
    except Exception:
        print("FAILED CASE:", name, "OBSERVED:", observed, "TRACE:", trace[-150:],
            "ORIGINAL SOURCE WORDS:", original, file=__import__("sys").stderr)
        raise
    assert observed.get("terminated_at") == "0x11d5f0", observed
    assert observed["index_calls"] == 1
    assert observed["source_unchanged"]
    assert observed["clone_correction_pointer"] == 0
    assert observed["final_camera_correction_pointer"] == 0
    assert observed["width_mismatch_branch"] == (decoded_size[0] != matcher_width)
    return {
        "name": name, "source_fov_bits": mod.bits(fov), "decoded_size": list(decoded_size),
        "index": index, "matcher_width": matcher_width,
        "source_words": original, **observed, "tanf_calls": tangent,
    }

vm_disasm = mod.VM()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
print("WIDTH_BRANCH_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x11e0b0, 0x160)), 0x11e0b0):
    print(hex(ins.address), ins.mnemonic, ins.op_str, file=__import__("sys").stderr)
print("WIDTH_BRANCH_DISASM_END",file=__import__("sys").stderr)
cases = []
for name, fov, decoded_size, idx, matcher in [
    ("identity_width", 62., (1600, 1200), 0, 1600),
    ("match_image_1280", 62., (1280, 960), 1, 1280),
    ("normalize_1280", 62., (1280, 960), 1, 1600),
    ("normalize_portrait", 68.25, (3024, 4032), 2, 1600),
]:
    case = execute(name, fov, decoded_size, idx, matcher)
    cases.append(case)
    print("PASSED CASE:",name,case["final_cloned_words"],file=__import__("sys").stderr)
print(json.dumps({"elf_sha256": SHA, "entry": "0x11d570",
                  "stop_before": "0x11d5f0",
                  "scope": "Original integrated AddImage clone and original width-resize virtual call, bypassing ONLY Android logging in the mismatch branch. Injected count provider and tanf. No image features, per-image rosette child, finalizer, correction provenance or device equality.",
                  "cases": cases}, separators=(",", ":")))
