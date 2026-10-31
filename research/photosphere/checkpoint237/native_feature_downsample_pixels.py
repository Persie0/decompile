#!/usr/bin/env python3
"""Bounded original ARM64 feature-pyramid first level on actual small 8-bit pixels.

Calls 0x325770 (original descriptor holder ctor) and 0x311740 (original
first image downsample). Image storage, allocator, and imported memcpy/fatal
routines are VM-host shims; source samples and destination bytes are inspected.
No claim that this is the complete original six-slot feature pipeline.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint211"))
from native_worker_probe import VM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4,
    UC_ARM64_REG_X30, UC_ARM64_REG_SP,
)

ELF_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

def case(name, w, h, pattern):
    assert 2 <= w <= 33 and 2 <= h <= 25
    vm = VM()
    expected_w, expected_h = w // 2 + 1, h // 2 + 1
    stride = w + 5
    values = [
        (x * 37 + y * 59 + 13) % 256 if pattern == "ramp"
        else (255 if (x + y) % 2 else 0) if pattern == "checker"
        else (x * 19 ^ y * 101 ^ 0x5a) % 256 if pattern == "xor"
        else 127
        for y in range(h) for x in range(w)
    ]
    src_data = vm.alloc(stride * h)
    raw = bytearray([0xEE] * (stride * h))
    for y in range(h):
        raw[y * stride : y * stride + w] = bytes(values[y * w:(y+1) * w])
    vm.uc.mem_write(src_data, bytes(raw))
    src_desc = vm.alloc(0x50)
    vm.uc.mem_write(src_desc, vm.ns["desc"](src_data, w, h, stride, 1))
    vm.uc.mem_write(src_desc + 0x10, struct.pack("<I", 1))  # 1 channel
    vm.uc.mem_write(src_desc + 0x18, struct.pack("<I", 8))  # native format code
    holder = vm.alloc(0x38)
    vm.call(0x325770, holder, src_desc)
    assert vm.u64(holder + 8) == holder + 0x10
    assert bytes(vm.uc.mem_read(holder + 0x10, 40)) == bytes(vm.uc.mem_read(src_desc, 40))
    dest = vm.alloc(0x30)
    milestones = []
    def observe(uc, pc, _size, _arg):
        if pc in (0x311740, 0x31178c, 0x311790, 0x311800,
                  0x311864, 0x3118a8, 0x3118c0, 0x311924, 0x311b68):
            event={"pc":hex(pc)}
            if pc == 0x31178c:
                event["image_allocation_args"] = [
                    uc.reg_read(r) for r in (
                        UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                        UC_ARM64_REG_X3, UC_ARM64_REG_X4
                    )
                ]
            milestones.append(event)
    vm.uc.hook_add(UC_HOOK_CODE, observe)
    try:
        vm.call(0x311740, holder, dest)
    except Exception:
        print("FAIL_CASE", name, "tail", vm.state["tail_log"][-80:],
              "events", milestones[-25:], "invalid",vm.state["bad"][-5:],
              file=sys.stderr)
        raise
    desc = vm.u64(dest + 8)
    assert desc
    data,actual_w,actual_h,ch,actual_stride,code = struct.unpack(
        "<QIIIiI", bytes(vm.uc.mem_read(desc, 28)))
    assert (actual_w,actual_h) == (expected_w, expected_h), (name,actual_w,actual_h)
    assert actual_stride >= actual_w
    assert data != 0
    out = [v for y in range(actual_h)
           for v in vm.uc.mem_read(data+y*actual_stride,actual_w)]
    call = next(e["image_allocation_args"] for e in milestones
                if e["pc"] == "0x31178c")
    assert call[:4] == [expected_w,expected_h,1,8], (name, call)
    return {
        "name":name, "source_dimensions":[w,h], "source_stride":stride,
        "source_pixels":values, "source_padding":0xEE,
        "native_output_dimensions":[actual_w,actual_h],
        "native_output_stride":actual_stride,"native_pixels":out,
        "native_pixel_sha256":hashlib.sha256(bytes(out)).hexdigest(),
        "native_allocation_args":call[:4],"native_output_format_word":struct.unpack(
            "<I",bytes(vm.uc.mem_read(desc+24,4)))[0],
        "milestones":milestones,
        "host_shims":"checkpoint211 VM image allocator, native library imports and storage relocations"
    }

if __name__ == "__main__":
    data = {
      "elf_sha256": ELF_SHA, "entry": "0x311740",
      "scope": "Original feature first-level native downsample executed on bounded 8-bit source pixels; synthetic source descriptor/allocator and host-backed memory and selected PLT shims. No full feature pyramid, image processing ABI or physical-device parity.",
      "cases":[case(*args) for args in [
          ("ramp_9x7",9,7,"ramp"),
          ("checker_8x6",8,6,"checker"),
          ("xor_13x11",13,11,"xor"),
          ("constant_5x5",5,5,"constant"),
          ("checker_2x2",2,2,"checker"),
          ("xor_3x2",3,2,"xor"),
          ("ramp_17x13",17,13,"ramp"),
          ("checker_32x24",32,24,"checker"),
          ("xor_6x8",6,8,"xor"),
          ("ramp_5x4",5,4,"ramp"),
          ("checker_2x3",2,3,"checker"),
          ("xor_3x3",3,3,"xor"),
          ("ramp_2x4",2,4,"ramp"),
          ("checker_4x2",4,2,"checker"),
      ]]
    }
    print("CHECKPOINT237_JSON_BEGIN")
    print(json.dumps(data,separators=(",",":")))
    print("CHECKPOINT237_JSON_END")
    print("PASS original pixel oracle:",len(data["cases"]),"cases")
