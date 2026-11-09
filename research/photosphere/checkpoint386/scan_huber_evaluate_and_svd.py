#!/usr/bin/env python3
"""Source-only original HuberLoss Evaluate vtable and third SVD callsite."""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
LOSS_VTABLE=0x3fe228
LOSS_EVALUATE_SLOT=0x10
WINDOWS={
    "source_original_huber_loss_factory":(0x129e80,0x129ed0),
    "source_third_two_pair_svd_entry":(0x31082c,0x3108ac),
    "source_third_sampler_covariance":(0x30fde8,0x30ff18),
}
def main():
    a=argparse.ArgumentParser()
    a.add_argument("elf",type=Path)
    a.add_argument("--output",type=Path)
    args=a.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as f:
        elf=ELFFile(f)
        assert elf["e_machine"]=="EM_AARCH64"
        reloc=[]
        for section in elf.iter_sections():
            if section["sh_type"]!="SHT_RELA":continue
            for r in section.iter_relocations():
                if r["r_offset"]==LOSS_VTABLE+LOSS_EVALUATE_SLOT:
                    assert r["r_info_type"]==1027
                    reloc.append(int(r["r_addend"]))
        assert len(reloc)==1,("Ceres HuberLoss Evaluate source vtable",reloc)
        evaluate_pc=reloc[0]
    assert 0x1000<=evaluate_pc<0x3fa000,hex(evaluate_pc)
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    windows={}
    for name,(a,b) in {
        **WINDOWS,
        "source_original_huber_evaluate":(evaluate_pc,evaluate_pc+0x80)
    }.items():
        ops=list(dis.disasm(raw[a:b],a))
        assert len(ops)==(b-a)//4
        windows[name]=[{
            "pc":hex(x.address),"mnemonic":x.mnemonic,
            "operands":x.op_str,
            "original_word_le":raw[x.address:x.address+4].hex()
        } for x in ops]
    report={
        "checkpoint":386,
        "original_elf_sha256":SHA,
        "original_huber_vtable":hex(LOSS_VTABLE),
        "source_huber_evaluate_vtable_slot":hex(LOSS_EVALUATE_SLOT),
        "source_huber_evaluate_relocated_pc":hex(evaluate_pc),
        "original_vtable_relocation_type":"R_AARCH64_RELATIVE",
        "source_code_windows":windows,
        "original_native_math_executed":False,
        "original_third_ransac_completed":False,
    }
    if args.output:
        args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT386_ORIGINAL_HUBER_EVALUATE_AND_SVD_SCAN_PASS",
        hex(evaluate_pc),*(len(windows[k]) for k in windows))
if __name__=="__main__":
    main()
