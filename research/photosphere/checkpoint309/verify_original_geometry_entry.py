#!/usr/bin/env python3
"""Verify source-exact GCam 8.8 geometry-entry pair comparison and diagnostics.

The two B.NE edges target separate diagnostic formatting blocks,
not the normal candidate-retry count gate 0x3140b0. Disassembly
shows error message/handler preparation with code 0x90 and 0x91.
No claim that this error handler is fatal or that live capture reaches it.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
    0x31399c:("ldr","x9, [sp, #0x148]"),
    0x3139a0:("ldrsw","x1, [sp, #0xf4]"),
    0x3139a4:("ldrsw","x0, [x9, #8]"),
    0x3139a8:("cmp","w0, w1"),
    0x3139ac:("b.ne","#0x314428"),
    0x3139b0:("ldrsw","x0, [x9, #0xc]"),
    0x3139b4:("ldrsw","x1, [sp, #0xf0]"),
    0x3139b8:("cmp","w0, w1"),
    0x3139bc:("b.ne","#0x314458"),
    0x314428:("adrp","x2, #0x4e000"),
    0x314430:("bl","#0x3b57fc"),
    0x314450:("mov","w2, #0x90"),
    0x314454:("b","#0x3144f0"),
    0x314458:("adrp","x2, #0x53000"),
    0x314460:("bl","#0x3b57fc"),
    0x314480:("mov","w2, #0x91"),
    0x314484:("b","#0x3144f0"),
    0x3144f0:("bl","#0x3b7378"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint309-geometry-entry-verifier.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with a.elf.open("rb") as stream:
        elf=ELFFile(stream)
        text=elf.get_section_by_name(".text")
        assert int(text["sh_addr"])==int(text["sh_offset"])==0xed630
        fdes=sorted((int(v["initial_location"]),int(v["initial_location"])+int(v["address_range"])) for v in elf.get_dwarf_info().EH_CFI_entries() if isinstance(v,FDE))
        assert (0x31367c,0x3145c8) in fdes
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        instructions=list(cs.disasm(b[pc:pc+4],pc))
        assert len(instructions)==1
        got=(instructions[0].mnemonic,instructions[0].op_str)
        assert got==expected,(hex(pc),got,expected)
    report={
        "checkpoint":309,
        "original_elf_sha256":SHA,
        "original_checked_arm64_instructions":len(PINS),
        "original_eh_frame_fde_count":len(fdes),
        "original_owner_fde":["0x31367c","0x3145c8"],
        "original_entry_pc":"0x31399c",
        "original_reference_struct_ptr_from":"sp+0x148",
        "original_reference_first_signed_word_at":"ptr+0x8",
        "original_selected_first_signed_word_at":"sp+0xf4",
        "original_reference_second_signed_word_at":"ptr+0xc",
        "original_selected_second_signed_word_at":"sp+0xf0",
        "original_first_mismatch_branch":"0x314428",
        "original_second_mismatch_branch":"0x314458",
        "original_diagnostic_first_code":144,
        "original_diagnostic_second_code":145,
        "original_diagnostic_shared_handler_pc":"0x3144f0",
        "original_normal_candidate_retry_gate_pc":"0x3140b0",
        "mismatch_paths_are_not_normal_candidate_retry":True,
        "diagnostic_handler_fatality_established":False,
        "real_device_executed":False,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT309_GEOMETRY_ENTRY_SOURCE_PINS_VERIFIED",len(PINS),len(fdes),report["original_diagnostic_first_code"],report["original_diagnostic_second_code"])
if __name__=="__main__":
    main()
