#!/usr/bin/env python3
"""Pinned original ARM64 28-row cost prelude and third-matcher preprocessor scan.

This scan is static only; checkpoint378 runs the two bounded paths on
synthetic camera images in one persistent original-native VM.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "nonempty_28_first_cost":(0x128d84,0x128e54),
    "third_original_ray_preprocessor_to_ransac":(0x1208a0,0x120920),
}
PINS={
    0x128d90:("b.ne","#0x129a64"),
    0x128da4:("b.eq","#0x128ed4"),
    0x128da8:("mov","x25, xzr"),
    0x128dac:("mov","x24, xzr"),
    0x128db0:("b","#0x128e38"),
    0x128e40:("bl","#0x129e80"),
    0x120914:("bl","#0x30f860"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    data=a.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA
    with a.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    all_ops={}
    decoded={}
    for name,(start,end) in WINDOWS.items():
        ins=list(dis.disasm(data[start:end],start))
        assert len(ins)*4==end-start,(name,len(ins))
        all_ops.update({i.address:i for i in ins})
        decoded[name]=[{
            "pc":hex(i.address),
            "op":i.mnemonic,
            "args":i.op_str,
            "elf_word_le":data[i.address:i.address+4].hex()
        } for i in ins]
    for pc,expected in PINS.items():
        got=all_ops[pc]
        assert (got.mnemonic,got.op_str)==expected,(
            hex(pc),got.mnemonic,got.op_str,expected)
    result={
        "checkpoint":379,
        "original_elf_sha256":SHA,
        "original_exact_opcode_pins":len(PINS),
        "original_source_only_scan":True,
        "source28_nonempty_first_cost_caller_pc":"0x128e40",
        "source28_first_cost_constructor_target":"0x129e80",
        "third_robust_caller_pc":"0x120914",
        "third_robust_target":"0x30f860",
        "real_model_cost_body_executed_here":False,
        "third_native_ransac_executed_here":False,
        "windows":decoded,
    }
    if a.output:
        a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT379_SOURCE_PINNED_SCAN_PASS",len(PINS),
        *(len(decoded[k]) for k in WINDOWS))
if __name__=="__main__":
    main()
