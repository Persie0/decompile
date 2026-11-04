#!/usr/bin/env python3
"""Pin exact GCam original ARM64 angular fmodf shorter-arc filter and importer."""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
 0x314640:("fmov","s11, #0.50000000"),
 0x314644:("movk","w29, #0xc049, lsl #16"),
 0x314648:("movk","w21, #0x40c9, lsl #16"),
 0x314658:("ldr","w8, [x22]"),
 0x314668:("scvtf","s0, w23"),
 0x31466c:("ldr","s1, [x22, #0x14]"),
 0x314670:("fmov","s10, w21"),
 0x314674:("fadd","s0, s0, s11"),
 0x314678:("fmul","s0, s0, s1"),
 0x31467c:("fmov","s1, w29"),
 0x314680:("fadd","s0, s0, s1"),
 0x314684:("fmov","s1, s10"),
 0x314688:("fabd","s0, s0, s9"),
 0x31468c:("bl","#0x3fbf70"),
 0x314690:("fsub","s1, s10, s0"),
 0x314694:("fcmp","s1, s0"),
 0x314698:("fcsel","s0, s1, s0, mi"),
 0x31469c:("fcmp","s0, s8"),
 0x3146a0:("b.gt","#0x314658"),
 0x3146a4:("mov","x0, x22"),
 0x3146b0:("bl","#0x313524"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint311-original-angular-pins.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with a.elf.open("rb") as stream:
        elf=ELFFile(stream)
        text=elf.get_section_by_name(".text")
        assert int(text["sh_offset"])==int(text["sh_addr"])==0xed630
        fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"])) for x in elf.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
        assert (0x3145c8,0x3148b8) in fdes
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        symbols=elf.get_section(int(rela["sh_link"]))
        imports={int(plt["sh_addr"])+0x20+j*0x10:symbols.get_symbol(r["r_info_sym"]).name for j,r in enumerate(rela.iter_relocations())}
    assert len(fdes)==8546
    assert imports.get(0x3fbf70)=="fmodf",imports.get(0x3fbf70)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expect in PINS.items():
        i=list(cs.disasm(b[pc:pc+4],pc))
        assert len(i)==1
        got=(i[0].mnemonic,i[0].op_str)
        assert got==expect,(hex(pc),got,expect)
    report={
        "checkpoint":311,
        "original_elf_sha256":SHA,
        "original_exact_arm64_opcodes":len(PINS),
        "original_eh_frame_fdes":len(fdes),
        "original_helper_owner":["0x3145c8","0x3148b8"],
        "original_imported_libc_symbol":"fmodf",
        "original_imported_fmodf_plt_pc":"0x3fbf70",
        "original_fmodf_bl_pc":"0x31468c",
        "original_bin_step_f32_ptr_offset":"0x14",
        "original_bin_index_w23":True,
        "original_bin_half_step":"0x3f000000",
        "original_negative_pi_bits":"0xc0490fdb",
        "original_two_pi_bits":"0x40c90fdb",
        "original_angular_shortest_arc_fcmp_pc":"0x314694",
        "original_strict_tolerance_branch_pc":"0x3146a0",
        "original_reject_or_next_bin_pc":"0x314658",
        "original_accept_next_affine_lookup_pc":"0x3146a4",
        "original_affine_callee":"0x313524",
        "original_android_bionic_fmodf_executed":False,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT311_ORIGINAL_ANGULAR_SOURCE_VERIFIED",len(PINS),len(fdes),"fmodf")

if __name__=="__main__": main()
