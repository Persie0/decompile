#!/usr/bin/env python3
"""Source verify original ARM64 2D bin-coordinate affine conversion."""
import argparse
import hashlib
import json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
    0x313524:("sub","sp, sp, #0x60"),
    0x31352c:("tbnz","w2, #0x1f, #0x313598"),
    0x313530:("ldrsw","x8, [x0]"),
    0x313534:("cmp","w8, w2"),
    0x313538:("b.le","#0x3135d0"),
    0x313540:("ldr","x9, [x0, #0x20]"),
    0x313544:("ldp","s0, s1, [x1]"),
    0x31354c:("ldr","x10, [x0, #0x38]"),
    0x313550:("scvtf","s0, s0"),
    0x313554:("ldr","s2, [x9, x8]"),
    0x313558:("scvtf","s1, s1"),
    0x31355c:("ldr","s3, [x10, x8]"),
    0x313560:("fmul","s0, s2, s0"),
    0x313564:("fmul","s1, s3, s1"),
    0x313568:("fadd","s0, s0, s1"),
    0x31356c:("ldr","s1, [x0, #0x10]"),
    0x313570:("fadd","s0, s1, s0"),
    0x313574:("fcvtzs","w8, s0"),
    0x313578:("tbnz","w8, #0x1f, #0x313608"),
    0x31357c:("ldrsw","x1, [x0, #4]"),
    0x313580:("cmp","w1, w8"),
    0x313584:("b.le","#0x313640"),
    0x31358c:("mov","w0, w8"),
    0x313594:("ret",""),
    0x313598:("sxtw","x0, w2"),
    0x3135d0:("mov","w0, w2"),
    0x313608:("adrp","x2, #0x4a000"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint310-native-affine-pins.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with a.elf.open("rb") as f:
        e=ELFFile(f)
        txt=e.get_section_by_name(".text")
        assert int(txt["sh_offset"])==int(txt["sh_addr"])==0xed630
        fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"])) for x in e.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
    assert (0x313524,0x31367c) in fdes
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expect in PINS.items():
        got=list(cs.disasm(b[pc:pc+4],pc))
        assert len(got)==1
        assert (got[0].mnemonic,got[0].op_str)==expect,(hex(pc),expect,got[0].mnemonic,got[0].op_str)
    import_ops=list(cs.disasm(b[0x3146a4:0x3146b4],0x3146a4))
    assert import_ops[-1].mnemonic=="bl" and import_ops[-1].op_str=="#0x313524"
    rep={
        "checkpoint":310,
        "original_elf_sha256":SHA,
        "original_affine_function_owner":["0x313524","0x31367c"],
        "original_eh_frame_fde_count":len(fdes),
        "original_exact_arm64_instruction_pins":len(PINS),
        "original_callsite_in_numerical_phase_filter":"0x3146b0",
        "original_bin_negative_diagnostic_pc":"0x313598",
        "original_bin_too_large_diagnostic_pc":"0x3135d0",
        "original_affine_negative_diagnostic_pc":"0x313608",
        "original_affine_too_large_diagnostic_pc":"0x313640",
        "original_affine_f32_separate_mul_add":True,
        "original_conversion_truncates_towards_zero":True,
        "original_bin_upper_exclusive":True,
        "original_result_upper_exclusive":True,
        "original_external_math_executed":False,
        "original_actual_capture_executed":False,
    }
    a.output.write_text(json.dumps(rep,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT310_ORIGINAL_AFFINE_SOURCE_VERIFIED",len(PINS),len(fdes))
if __name__=="__main__":main()
