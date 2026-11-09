#!/usr/bin/env python3
"""Checksum-pinned original factory + third native sampler instruction survey."""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "original_ceres_loss_factory":(0x129e80,0x12a080),
    "native_robust_sampler_pair_selection":(0x30fd50,0x30fdf0),
}
PINS={
    0x128e40:("bl","#0x129e80"),
    0x120914:("bl","#0x30f860"),
}
def main():
    a=argparse.ArgumentParser()
    a.add_argument("elf",type=Path)
    a.add_argument("--output",type=Path)
    x=a.parse_args()
    raw=x.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with x.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    source={}
    for name,(a,b) in WINDOWS.items():
        instructions=list(cs.disasm(raw[a:b],a))
        assert len(instructions)*4==b-a
        source[name]=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
            "source_word_le":raw[i.address:i.address+4].hex()}
            for i in instructions]
    for pc,expected in PINS.items():
        ins=list(cs.disasm(raw[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected
    result={
        "checkpoint":383,
        "original_elf_sha256":SHA,
        "source_pins_verified":len(PINS),
        "source_factory_caller_pc":"0x128e40",
        "original_factory_pc":"0x129e80",
        "original_third_robust_estimator_pc":"0x30f860",
        "original_first_sample_pair_boundary":"0x30fde8",
        "original_factory_and_sampler_source_windows":source,
        "semantic_loss_parameter_without_source_execution":False,
    }
    if x.output:x.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT383_SOURCE_FACTORY_SAMPLER_SCAN_PASS",
        len(PINS),*(len(source[k]) for k in WINDOWS))
if __name__=="__main__":
    main()
