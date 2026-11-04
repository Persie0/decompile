#!/usr/bin/env python3
"""Checkpoint312: source-pin original GCam bin loop + both vector appends.

Original 0x3145c8..0x3148b8 with direct original 0x313524 affine
callee. This verifier models *only* source-executed preallocated
vector-buffer paths; original allocator/reallocation is separate.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
 0x3145c8:("sub","sp, sp, #0xa0"),
 0x3145ec:("ldp","x8, x9, [x2]"),
 0x3145f0:("fmov","s8, s1"),
 0x3145f4:("fmov","s9, s0"),
 0x314608:("cmp","x9, x8"),
 0x314610:("str","x8, [x19, #8]"),
 0x314614:("ldp","x10, x9, [x20]"),
 0x314624:("str","x10, [x20, #8]"),
 0x314628:("ldr","w11, [x22]"),
 0x314630:("b.lt","#0x314824"),
 0x31463c:("mov","w23, wzr"),
 0x31464c:("b","#0x314668"),
 0x314650:("str","w23, [x8], #4"),
 0x314654:("str","x8, [x19, #8]"),
 0x314658:("ldr","w8, [x22]"),
 0x31465c:("add","w23, w23, #1"),
 0x314660:("cmp","w23, w8"),
 0x314664:("b.ge","#0x31481c"),
 0x314668:("scvtf","s0, w23"),
 0x31466c:("ldr","s1, [x22, #0x14]"),
 0x314674:("fadd","s0, s0, s11"),
 0x314678:("fmul","s0, s0, s1"),
 0x314680:("fadd","s0, s0, s1"),
 0x314688:("fabd","s0, s0, s9"),
 0x31468c:("bl","#0x3fbf70"),
 0x314690:("fsub","s1, s10, s0"),
 0x314694:("fcmp","s1, s0"),
 0x314698:("fcsel","s0, s1, s0, mi"),
 0x31469c:("fcmp","s0, s8"),
 0x3146a0:("b.gt","#0x314658"),
 0x3146a4:("mov","x0, x22"),
 0x3146a8:("mov","x1, x28"),
 0x3146ac:("mov","w2, w23"),
 0x3146b0:("bl","#0x313524"),
 0x3146b4:("ldp","x9, x8, [x20, #8]"),
 0x3146c0:("b.hs","#0x3146d0"),
 0x3146c4:("str","w25, [x9], #4"),
 0x3146c8:("str","x9, [x20, #8]"),
 0x3146cc:("b","#0x314778"),
 0x314778:("ldp","x8, x9, [x19, #8]"),
 0x31477c:("cmp","x8, x9"),
 0x314780:("b.ne","#0x314650"),
 0x31481c:("ldp","x10, x9, [x20]"),
 0x314820:("ldr","x8, [x19]"),
 0x314824:("ldr","x11, [x19, #8]"),
 0x31482c:("asr","x1, x9, #2"),
 0x314834:("asr","x0, x8, #2"),
 0x314838:("cmp","x0, x1"),
 0x31483c:("b.ne","#0x314868"),
 0x314864:("ret",""),
 0x314868:("adrp","x2, #0x60000"),
 0x314890:("mov","w2, #0x84"),
 0x313524:("sub","sp, sp, #0x60"),
 0x313594:("ret",""),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint312-original-loop-pins.json"))
    args=p.parse_args()
    b=args.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as st:
        elf=ELFFile(st)
        txt=elf.get_section_by_name(".text")
        assert int(txt["sh_addr"])==int(txt["sh_offset"])==0xed630
        fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
        assert (0x3145c8,0x3148b8) in fdes
        assert (0x313524,0x31367c) in fdes
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        symbols=elf.get_section(int(rela["sh_link"]))
        imports={int(plt["sh_addr"])+0x20+i*0x10:symbols.get_symbol(re["r_info_sym"]).name for i,re in enumerate(rela.iter_relocations())}
        assert imports.get(0x3fbf70)=="fmodf"
    assert len(fdes)==8546
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,want in PINS.items():
        ops=list(dis.disasm(b[pc:pc+4],pc))
        assert len(ops)==1
        got=(ops[0].mnemonic,ops[0].op_str)
        assert got==want,(hex(pc),got,want)
    report={
        "checkpoint":312,
        "original_elf_sha256":SHA,
        "original_exact_arm64_pins":len(PINS),
        "original_eh_frame_fdes":len(fdes),
        "original_loop_function_owner":["0x3145c8","0x3148b8"],
        "original_affine_function_owner":["0x313524","0x31367c"],
        "original_direct_affine_callee":"0x313524",
        "original_libc_fmodf_import_plt":"0x3fbf70",
        "original_bin_loop_start":"0x314668",
        "original_tolerance_reject_next_bin":"0x314658",
        "original_result_vector_append":"0x3146c4",
        "original_bin_vector_append":"0x314650",
        "original_bin_vector_length_diagnostic":"0x314868",
        "original_zero_bin_return_path":"0x314824",
        "original_preallocated_nonreallocation_path_only":True,
        "original_android_bionic_fmodf_executed":False,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT312_ORIGINAL_LOOP_SOURCE_VERIFIED",len(PINS),len(fdes),"fmodf")
if __name__=="__main__":main()
