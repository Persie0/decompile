#!/usr/bin/env python3
"""Disassemble original GCam ARM64 point cost builder; static only.

Do not treat source opcode evidence as proof of native execution.
"""
import argparse
import hashlib
import json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
BEGIN=0x128e38
END=0x128ee0
PINS={
    0x128e40:("bl","#0x129e80"),
    0x128e44:("mov","x26, x0"),
    0x128e48:("mov","w0, #0x28"),
    0x128e4c:("bl","#0x3f19f4"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    ins=list(cs.disasm(raw[BEGIN:END],BEGIN))
    assert len(ins)==(END-BEGIN)//4
    rows=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
           "operands":i.op_str,
           "native_opcode_le_hex":raw[i.address:i.address+4].hex()}
          for i in ins]
    bypc={int(row["pc"],16):row for row in rows}
    for pc,expected in PINS.items():
        assert (bypc[pc]["mnemonic"],bypc[pc]["operands"])==expected,(
            hex(pc),bypc[pc],expected)
    result={"checkpoint":447,"original_elf_sha256":SHA,
            "native_source_cost_builder_executed":False,
            "native_ceres_cost_functor_evaluated":False,
            "point_builder_window":[hex(BEGIN),hex(END)],
            "point_builder_opcodes":rows,
            "pinned_original_native_instructions":len(PINS)}
    print("CHECKPOINT447_ORIGINAL_POINT_COST_SCAN",json.dumps(result,separators=(",",":")))
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    main()
