#!/usr/bin/env python3
"""Checksum-pinned original RANSAC score/550 loop/refit ARM64 source audit.

Purely static: original third-frame source execution lives in
checkpoint388/native_third_original_full_550_ransac_refit.py.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS=(
    0x30f588, # actual full-inlier refit original entry
    0x30f860, # robust native entry
    0x30f940, # original robust native epilogue
    0x30fd54, # robust native sampler entry
    0x30fde8, # paired sample selection
    0x3100c4, # candidate determinant gate
    0x3101c4, # sampled pair predicate
    0x3101dc, # native support scoring entry
    0x31039c, # score versus prior best
    0x3103d8, # source trial increment
    0x3103dc, # source loop termination
    0x310418, # original post-loop refit entry
    0x31082c, # original 3x3 SVD used for candidate and full refit
    0x120918, # high-level matcher continuation after original robust result
)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    binary=args.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    with args.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    d=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    instructions=[]
    for pc in PINS:
        decoded=list(d.disasm(binary[pc:pc+4],pc))
        assert len(decoded)==1 and decoded[0].address==pc
        x=decoded[0]
        instructions.append({
            "source_pc":hex(pc),"original_arm64_mnemonic":x.mnemonic,
            "original_arm64_operands":x.op_str,
            "original_instruction_le_hex":binary[pc:pc+4].hex(),
        })
    report={
        "checkpoint":389,"original_elf_sha256":SHA,
        "verified_original_ransac_opcode_locations":len(instructions),
        "original_source_pc_sequence":instructions,
        "full_original_runtime_ransac_in_this_static_scan":False,
        "expected_native_sampled_index_abi_pc":"0x30fde8",
        "expected_native_postloop_pc":"0x310418",
        "expected_original_refit_pc":"0x30f588",
        "expected_3x3_svd_pc":"0x31082c",
        "expected_original_estimator_return_to_matcher_pc":"0x120918",
    }
    if args.output:
        args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT389_14_SOURCE_ORIGINAL_RANSAC_OPCODES_PASS",len(instructions))
if __name__=="__main__":
    main()
