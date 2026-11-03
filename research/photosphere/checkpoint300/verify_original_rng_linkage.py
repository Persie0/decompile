#!/usr/bin/env python3
"""Original GCam 8.8.225 ARM64 RNG symbol / callsite / seed-linkage audit.

Parses original ELF dynamic relocation slots and *direct branch* sites.
Absence of srand symbol or direct call in liblightcycle.so does not
prove the Android process-global libc PRNG was never seeded elsewhere;
JNI/Java/libc/framework/another .so can affect process-global state.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

EXPECTED="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RNG_NAMES={
    "rand","srand","random","srandom","random_r","srandom_r",
    "arc4random","arc4random_uniform","arc4random_buf","getrandom",
    "drand48","erand48","lrand48","mrand48","srand48","seed48","lcong48",
    "time","clock_gettime","gettimeofday","getentropy"
}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint300-original-rng-linkage.json"))
    a=p.parse_args()
    original=a.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest()==EXPECTED

    from elftools.elf.elffile import ELFFile
    with a.elf.open("rb") as f:
        e=ELFFile(f)
        sec_text=e.get_section_by_name(".text")
        sec_plt=e.get_section_by_name(".plt")
        sec_rela_plt=e.get_section_by_name(".rela.plt")
        sec_dynsym=e.get_section_by_name(".dynsym")
        assert sec_text and sec_plt and sec_rela_plt and sec_dynsym
        start=int(sec_text["sh_addr"]);size=int(sec_text["sh_size"])
        assert start==0xed630 and size>0x300000,(hex(start),hex(size))
        plt_start=int(sec_plt["sh_addr"])
        symbol_table=e.get_section(int(sec_rela_plt["sh_link"]))
        symbol_plt=defaultdict(list)
        symbol_got=defaultdict(list)
        for i,r in enumerate(sec_rela_plt.iter_relocations()):
            sym=symbol_table.get_symbol(r["r_info_sym"])
            name=sym.name
            symbol_plt[name].append(plt_start+0x20+i*0x10)
            symbol_got[name].append(int(r["r_offset"]))
        dynamic_imports={}
        for name in sorted(symbol_plt):
            if name in RNG_NAMES or any(key in name for key in ("rand","seed","random","entropy")):
                dynamic_imports[name]=dict(
                    plt=[hex(v) for v in symbol_plt[name]],
                    got=[hex(v) for v in symbol_got[name]]
                )
        assert "rand" in dynamic_imports,dynamic_imports
        assert 0x3fbf30 in symbol_plt["rand"],symbol_plt["rand"]

        dyn=e.get_section_by_name(".dynamic")
        needed=[]
        if dyn:
            for d in dyn.iter_tags():
                if d.entry.d_tag=="DT_NEEDED":needed.append(d.needed)

        from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        direct_targets=defaultdict(list)
        direct_tail_targets=defaultdict(list)
        candidate_indirect=[]
        bl_count=0
        for i in cs.disasm(original[start:start+size],start):
            if i.mnemonic in ("bl","b"):
                try:
                    target=int(i.op_str.strip().lstrip("#"),16)
                except ValueError:
                    continue
                if i.mnemonic=="bl":
                    bl_count+=1
                    direct_targets[target].append(i.address)
                elif i.mnemonic=="b":
                    direct_tail_targets[target].append(i.address)
            if i.mnemonic=="blr":
                candidate_indirect.append(i.address)
        rng_calls={}
        for name in dynamic_imports:
            callsites=[]
            # The displayed dynamic_imports entry is a {plt,got} dictionary.
            # Iterate the integer PLT addresses from symbol_plt, not its
            # string dictionary keys (which would silently produce no calls).
            for addr in symbol_plt[name]:
                callsites.extend(direct_targets.get(addr,[]))
            tails=[]
            for addr in symbol_plt[name]:
                tails.extend(direct_tail_targets.get(addr,[]))
            rng_calls[name]=dict(
                total_direct_calls=len(callsites),
                callsites=[hex(pc) for pc in sorted(callsites)],
                total_direct_tail_branches=len(tails),
                tail_branches=[hex(pc) for pc in sorted(tails)],
                plt=dynamic_imports[name]["plt"]
            )
        assert any(0x30fd54 <= pc <= 0x30fdf0 for pc in direct_targets.get(0x3fbf30,[])),(
            "expected native robust sampler rand PLT direct call absent",
            [hex(i) for i in direct_targets.get(0x3fbf30,[])[:20]]
        )

        assert 0x2d80d8 in direct_tail_targets.get(0x3fbf20,[]),(
            "original wrapper tail-branches into libc srand",
            direct_tail_targets.get(0x3fbf20,[])
        )
        random_wrapper_sites={}
        for pc in (0x2d80d8,0x2d80dc,0x31394c):
            random_wrapper_sites[hex(pc)]={
                "incoming_direct_bl":[hex(x) for x in sorted(direct_targets.get(pc,[]))],
                "incoming_direct_b":[hex(x) for x in sorted(direct_tail_targets.get(pc,[]))],
            }
        requested_pc=[0x2d80d8,0x2d80e0,0x2d80e8,
                      0x30fd54,0x30fd5c,0x30fd60,0x30fd6c,
                      0x30fd64,0x30fd84,0x30fdb0,0x31394c]
        orig_inst={}
        for pc in requested_pc:
            rows=list(cs.disasm(original[pc:pc+4],pc))
            assert len(rows)==1,hex(pc)
            orig_inst[hex(pc)]=(rows[0].mnemonic+" "+rows[0].op_str).strip()
        site_context={}
        all_direct=sorted(set(
            int(pc_hex,16) for name in rng_calls
            for key in ("callsites","tail_branches") for pc_hex in rng_calls[name][key]
        ))
        for pc in all_direct:
            begin=max(start,pc-0x24)
            end=min(start+size,pc+0x34)
            site_context[hex(pc)]=[
                [hex(i.address),(i.mnemonic+" "+i.op_str).strip()]
                for i in cs.disasm(original[begin:end],begin)
            ]
        out={
            "checkpoint":300,
            "original_elf_sha256":EXPECTED,
            "elf_needed_libraries":needed,
            "text_start":hex(start),
            "text_size":size,
            "direct_bl_instruction_count":bl_count,
            "indirect_blr_sites_not_exhaustively_resolved":len(candidate_indirect),
            "rng_seed_and_clock_imports":dynamic_imports,
            "rng_seed_and_clock_direct_import_calls":rng_calls,
            "candidate_rng_wrapper_inbound_branch_sites":random_wrapper_sites,
            "original_ransac_sampling_instruction_pins":orig_inst,
            "direct_rng_callsite_context":site_context,
            "analysis_scope":"direct bl to recognized PLT entries in one original liblightcycle.so ELF only",
            "process_global_libc_RNG_initialized_elsewhere_cannot_be_excluded":True,
            "actual_android_rand_seed_or_values_observed":False,
            "real_device_RNG_consumers_outside_this_so_enumerated":False,
        }
        a.output.write_text(json.dumps(out,indent=2)+"\n")
        print("CHECKPOINT300_ORIGINAL_RNG_SYMBOLS",json.dumps(dynamic_imports,sort_keys=True))
        print("CHECKPOINT300_ORIGINAL_RNG_CALLS",json.dumps(rng_calls,sort_keys=True))
        print("CHECKPOINT300_RANSAC_INST",json.dumps(orig_inst,sort_keys=True))
        print("CHECKPOINT300_INCOMING_RNG_WRAPPERS",json.dumps(random_wrapper_sites,sort_keys=True))
        print("CHECKPOINT300_ORIGINAL_RNG_LINKAGE_PASSED",len(dynamic_imports),len(all_direct))

if __name__=="__main__":main()
