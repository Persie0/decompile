#!/usr/bin/env python3
"""Execute the ORIGINAL 0x2d70a4 seed-argument selection and chained tail calls.

The native instructions run unchanged up to, but NOT including, Android
Bionic's srand PLT. This measures its argument; it does not model or execute
Bionic srand/random, nor prove that a capture invokes this helper.
"""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CASES = [
    ("minus_one_sentinel", 0xffffffffffffffff),
    ("zero", 0),
    ("one", 1),
    ("default_value_explicit", 0x10e1),
    ("low_32_bits_all_ones_not_sentinel", 0x00000000ffffffff),
    ("high_32_bits_only", 0x0000000100000000),
    ("large_unsigned_input", 0x0123456789abcdef),
    ("minimum_signed_64", 0x8000000000000000),
]
ENTRY = 0x2d70a4
TAILS = (0x2d70b0, 0x2cbb90, 0x2d80d8)
PLT = 0x3fbf20

def main():
    p = argparse.ArgumentParser()
    p.add_argument("elf", type=Path)
    p.add_argument("--output", type=Path, default=Path("checkpoint301-native-seed-argument.json"))
    args = p.parse_args()
    elf = args.elf.read_bytes()
    assert hashlib.sha256(elf).hexdigest() == EXPECTED_SHA
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_W0, UC_ARM64_REG_PC

    outputs = []
    for name, input_x0 in CASES:
        machine = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        machine.mem_map(0x2c0000, 0x140000)
        machine.mem_write(ENTRY, elf[ENTRY:ENTRY+0x10])
        machine.mem_write(0x2cbb90, elf[0x2cbb90:0x2cbb94])
        machine.mem_write(0x2d80d8, elf[0x2d80d8:0x2d80dc])
        pcs = []
        machine.hook_add(UC_HOOK_CODE, lambda uc, address, size, user_data: pcs.append(address))
        machine.reg_write(UC_ARM64_REG_X0, input_x0)
        machine.emu_start(ENTRY, PLT, timeout=1_000_000, count=12)
        assert machine.reg_read(UC_ARM64_REG_PC) == PLT, (name, pcs)
        assert pcs == [ENTRY, ENTRY+4, ENTRY+8, *TAILS], (name, pcs)
        actual = machine.reg_read(UC_ARM64_REG_W0)
        expected = (0x10e1 if input_x0 == 0xffffffffffffffff else input_x0) & 0xffffffff
        assert actual == expected, (name, actual, expected)
        outputs.append({
            "name":name, "input_x0_u64":input_x0,
            "original_srand_argument_w0_u32":actual,
            "executed_original_pcs":[hex(pc) for pc in pcs],
            "original_branch_destination":hex(PLT),
        })
    report = {
        "checkpoint":301,
        "original_elf_sha256":EXPECTED_SHA,
        "original_native_entry":hex(ENTRY),
        "original_srand_plt":hex(PLT),
        "original_native_input_case_count":len(outputs),
        "cases":outputs,
        "original_srand_implementation_executed":False,
        "original_real_device_seed_state_known":False,
    }
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print("CHECKPOINT301_ORIGINAL_SEED_NATIVE_CASES",json.dumps([
        (o["name"],o["original_srand_argument_w0_u32"]) for o in outputs]))
    print("CHECKPOINT301_ORIGINAL_NATIVE_SEED_ARGUMENT_PASSED",len(outputs))

if __name__ == "__main__":
    main()
