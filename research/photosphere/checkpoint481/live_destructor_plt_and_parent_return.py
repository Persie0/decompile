"""Checkpoint481: original ELF destructor PLT relocation + native caller RET.

Checkpoint480 reached original 0x134bc8 RET after the inherited
checkpoint188 host-substituted destructor at 0x3f1a98. Resolve that
entry's real branch destination in the hash-pinned ELF .rela.plt, and
source-execute only the actual RET to its parent caller. Stop *before*
the parent's first instruction. A returned parent PC is not proof of
complete source destructor/Bionic deallocation or all Ceres residuals.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_X30,
)

ENTRY=0x134bc8
DTOR_TRAMPOLINE=0x3f1a98
DTOR_PLT=0x3fbbf0
SOURCE_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def source_destructor_plt_provenance_481(path):
    """Resolve ARM64 trampoline->PLT slot->relocation->dynamic symbol."""
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    with path.open("rb") as handle:
        elf=ELFFile(handle)
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        assert plt is not None and rela is not None
        plt_addr=int(plt["sh_addr"])
        plt_size=int(plt["sh_size"])
        assert plt_addr+0x20<=DTOR_PLT<plt_addr+plt_size
        # ELF AArch64 PLT0 occupies 0x20 bytes; later slots are 0x10.
        slot=DTOR_PLT-(plt_addr+0x20)
        assert slot>=0 and slot%16==0
        idx=slot//16
        assert idx<rela.num_relocations()
        relocation=rela.get_relocation(idx)
        symbol_section=elf.get_section(rela["sh_link"])
        symbol=symbol_section.get_symbol(relocation["r_info_sym"])
        name=symbol.name
        assert name and symbol["st_shndx"]=="SHN_UNDEF"
        assert int(relocation["r_info_type"])==1026,(
            "Unexpected AArch64 PLT jump-slot relocation",
            relocation["r_info_type"])
        # Use VADDR->file offset from the ELF PT_LOAD mapping itself,
        # not from assumed .text or .plt file offsets.
        def original_at(virtual_address,count):
            matches=[seg for seg in elf.iter_segments()
                     if seg["p_type"]=="PT_LOAD" and
                     seg["p_vaddr"]<=virtual_address and
                     virtual_address+count<=seg["p_vaddr"]+seg["p_filesz"]]
            assert len(matches)==1,("checkpoint481 invalid ELF target",hex(virtual_address))
            seg=matches[0]
            offset=seg["p_offset"]+virtual_address-seg["p_vaddr"]
            return raw[offset:offset+count]
        stub=original_at(DTOR_TRAMPOLINE,8)
        decoded=list(cs.disasm(stub,DTOR_TRAMPOLINE))
        assert len(decoded)==2
        assert (decoded[0].mnemonic,decoded[0].op_str)==("bti","c")
        assert (decoded[1].mnemonic,decoded[1].op_str)==(
            "b",f"#0x{DTOR_PLT:x}")
        plt_data=original_at(DTOR_PLT,16)
        plt_inst=list(cs.disasm(plt_data,DTOR_PLT))
        assert plt_inst
        return {
            "source_elf_sha256":SOURCE_SHA,
            "trampoline_address":hex(DTOR_TRAMPOLINE),
            "trampoline_disassembly":[
                [hex(i.address),i.mnemonic,i.op_str] for i in decoded],
            "plt_destination":hex(DTOR_PLT),
            "plt_section_address":hex(plt_addr),
            "plt_section_bytes":plt_size,
            "plt_slot_index":idx,
            "plt_slot_bytes_sha256":hashlib.sha256(plt_data).hexdigest(),
            "plt_slot_disassembly":[
                [hex(i.address),i.mnemonic,i.op_str] for i in plt_inst],
            "relocation_section":".rela.plt",
            "relocation_type":int(relocation["r_info_type"]),
            "relocation_offset":hex(relocation["r_offset"]),
            "import_symbol":name,
            "import_symbol_undefined_in_native_elf":True,
            "original_import_body_not_executed":True,
        }


def source_original_parent_return_481(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    parent_pc=uc.reg_read(UC_ARM64_REG_X30)
    assert parent_pc and parent_pc%4==0
    assert parent_pc!=vm.ns["RET"]
    assert parent_pc!=ENTRY
    assert 0x1000<=parent_pc<0x3f0000,(
        "checkpoint481 parent return address outside original text",
        hex(parent_pc))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    ret=list(cs.disasm(bytes(uc.mem_read(ENTRY,4)),ENTRY))
    landing=list(cs.disasm(bytes(uc.mem_read(parent_pc,4)),parent_pc))
    assert len(ret)==len(landing)==1
    assert ret[0].mnemonic=="ret",ret[0]
    assert ret[0].op_str in ("","x30")
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",first_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_before,0x20)==(loss_owner,1)
    assert first_before[0x18]==loss_before[0x18]==1
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint481 predecessor changed before parent return",hex(ptr))
    visited=[]
    writes=[]
    reached_parent=False
    def on_write(u,access,address,size,value,_):
        writes.append({
            "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
            "address":hex(address),"size":size,"value":hex(value)})
    def on_code(u,pc,size,_):
        nonlocal reached_parent
        visited.append(pc)
        if pc==ENTRY:
            assert len(visited)==1
            return
        assert pc==parent_pc and len(visited)==2,(
            "checkpoint481 unexpected native return target",
            hex(pc),[hex(x) for x in visited])
        reached_parent=True
        u.emu_stop()
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=3)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)
    assert reached_parent
    assert visited==[ENTRY,parent_pc]
    assert uc.reg_read(UC_ARM64_REG_PC)==parent_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert not writes,("checkpoint481 original RET unexpectedly wrote",writes)
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==first_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_before
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint481 RET mutated protected predecessor",hex(ptr))
    return {
        "checkpoint":481,
        "source_original_ret_pc":hex(ENTRY),
        "source_original_ret_native_executed":True,
        "source_original_parent_return_pc":hex(parent_pc),
        "source_original_parent_return_reached":True,
        "source_original_parent_instruction_not_executed":True,
        "source_original_parent_instruction":[
            hex(parent_pc),landing[0].mnemonic,landing[0].op_str],
        "source_original_pc_trace":[hex(pc) for pc in visited],
        "source_original_sp_at_parent_return":hex(uc.reg_read(UC_ARM64_REG_SP)),
        "source_original_return_native_writes":writes,
        "source_original_first_cost_tree_count_one_retained":True,
        "source_original_huber_loss_tree_count_one_retained":True,
        "source_original_parameter_and_residual_predecessors_retained":True,
        "source_original_native_destructor_unexecuted":True,
        "source_original_ceres_all_residuals_registered_unverified":True,
        "source_original_ceres_optimizer_unexecuted":True,
    }


def source_original_destructor_plt_and_return_481(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,protected_snapshots):
    symbol=source_destructor_plt_provenance_481(vm.ns["ELF_PATH"])
    parent=source_original_parent_return_481(
        vm,solver_sp,pimpl_pointer=pimpl_pointer,
        first_node_pointer=first_node_pointer,
        loss_node_pointer=loss_node_pointer,
        cost_owner=cost_owner,loss_owner=loss_owner,
        protected_snapshots=protected_snapshots)
    parent["source_destructor_elf_plt_provenance"]=symbol
    native_482=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES482")=="1":
        assert parent["source_original_parent_return_pc"]=="0x128e08"
        assert parent["source_original_parent_instruction"]==[
            "0x128e08","ldr","x8, [x21]"]
        source482=(Path(__file__).resolve().parents[1]/
                   "checkpoint482/live_parent_residual_caller.py")
        spec482=spec_from_file_location(
            "photosphere_original_parent_ceres_caller482",source482)
        assert spec482 and spec482.loader
        module482=module_from_spec(spec482)
        spec482.loader.exec_module(module482)
        native_482=module482.source_original_parent_residual_caller_482(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert native_482["source_original_parent_next_boundary_not_executed"]
        assert native_482["source_original_parent_cost_tree_root_retained"]
        assert native_482["source_original_parent_huber_tree_root_retained"]
    parent["original_source_482_parent_residual_caller_probe"]=native_482
    return parent
