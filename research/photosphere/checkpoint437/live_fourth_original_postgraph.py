"""Checkpoint437: bounded original ARM64 postgraph on source-owned six-pair graph.

This probe runs only after checkpoint436's native graph returned, and reuses its
unchanged four-image estimator and real original 128-byte matcher records.
No synthetic pair states, model callbacks, imported math or solver results.
It is a controlled finalizer ABI join, not a natural SessionImpl flush.
"""
import hashlib
import struct
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X19, UC_ARM64_REG_X22, UC_ARM64_REG_X30,
    UC_ARM64_REG_X10, UC_ARM64_REG_W11,
)

FINALIZER_START=0x11e934
FINALIZER_END=0x11e954
POSTGRAPH_CALL=0x11e950
POSTGRAPH_ENTRY=0x11ccfc
COUNT_CALL=0x11cd68
STATUS_LOAD=0x11cf10
STATUS_BRANCH=0x11cf14
WEIGHT_WRITE=0x11cfa8
UNKNOWN_LIBM=0x3fbcb0
CUTOFFS={0x11eaf4,0x122fcc,0x1287c0,UNKNOWN_LIBM}
PAIRS=6
PAIR_STRIDE=128

def inspect_original_postgraph(vm, estimator, graph, *, host_math_439=False,
                               branch_ledger_440=False):
    """Return a fail-closed receipt even if the native helper cannot finish."""
    uc=vm.uc
    assert graph["source_original_graph_entry_and_return_verified"]
    assert graph["source_original_solver_not_entered_verified"]
    owner=estimator+0xf8
    begin,end,capacity=struct.unpack("<3Q",bytes(uc.mem_read(owner,24)))
    assert begin and end-begin==PAIRS*PAIR_STRIDE and end<=capacity
    assert graph["source_original_pair_vector_owner"]==hex(owner)
    def snapshot():
        hdr=struct.unpack("<3Q",bytes(uc.mem_read(owner,24)))
        rows=[]
        for i in range(PAIRS):
            data=bytes(uc.mem_read(begin+i*PAIR_STRIDE,PAIR_STRIDE))
            a,b=struct.unpack_from("<2i",data,0x44)
            rows.append({
                "index":i,
                "endpoints":[a,b],
                "status_u32":struct.unpack_from("<I",data,0x40)[0],
                "score_f32_u32":struct.unpack_from("<I",data,0x24)[0],
                "sha256":hashlib.sha256(data).hexdigest(),
            })
        return {"header":[hex(v) for v in hdr],"pairs":rows}
    before=snapshot()
    assert [x["endpoints"] for x in before["pairs"]]==[
        [0,1],[0,2],[1,2],[0,3],[1,3],[2,3]]
    assert [x["status_u32"] for x in before["pairs"]]==[0,0,0,0,2,0]
    receipt={
        "source_original_same_estimator_verified":True,
        "source_original_graph_completed":True,
        "source_original_postgraph_start_pc":hex(FINALIZER_START),
        "source_original_postgraph_call_pc":hex(POSTGRAPH_CALL),
        "source_original_postgraph_helper_pc":hex(POSTGRAPH_ENTRY),
        "source_original_postgraph_return_pc":hex(FINALIZER_END),
        "source_original_call_boundary_join_not_natural_flush":True,
        "source_original_upstream_virtual_w0_still_test_supplied":True,
        "source_checkpoint437_installs_no_model_callback_override":True,
        "source_original_imported_postgraph_libm_not_host_supplied":True,
        "source_original_postgraph_test_controlled_host_math":False,
        "source_original_ceres_not_executed":True,
        "source_original_postgraph_completed":False,
        "source_original_postgraph_pair_before":before,
        "source_original_postgraph_pc_trace":[],
        "source_original_status_loads":[],
        "source_original_status_branches":[],
        "source_original_status_gate_440":[],
        "source_original_weight_writes":[],
        "source_original_pair_buffer_writes":[],
        "source_original_pair_status_field_writes":[],
    }
    math_import_installed=False
    if host_math_439:
        from importlib.util import spec_from_file_location, module_from_spec
        from pathlib import Path
        bridge_path=Path(__file__).resolve().parents[1] / (
            "checkpoint439/host_math_import_join.py")
        bridge_spec=spec_from_file_location("checkpoint439_host_math_import_join",bridge_path)
        bridge=module_from_spec(bridge_spec)
        bridge_spec.loader.exec_module(bridge)
        bridge.install_host_approximation(vm,receipt)
        math_import_installed=True
    cutoffs=(CUTOFFS-{UNKNOWN_LIBM}) if host_math_439 else CUTOFFS
    trace=receipt["source_original_postgraph_pc_trace"]
    records=receipt["source_original_status_loads"]
    changed=receipt["source_original_pair_buffer_writes"]
    statuses=receipt["source_original_pair_status_field_writes"]
    watched={FINALIZER_START,0x11e940,0x11e944,POSTGRAPH_CALL,
             POSTGRAPH_ENTRY,COUNT_CALL,STATUS_LOAD,STATUS_BRANCH,
             WEIGHT_WRITE,FINALIZER_END,*CUTOFFS}
    pending_branch=None
    def on_code(u,pc,size,_):
        nonlocal pending_branch
        if pending_branch is not None and pc!=STATUS_BRANCH:
            pending_branch["next_pc"]=hex(pc)
            pending_branch["taken_to_nonzero_skip"]=(pc==0x11cefc)
            pending_branch["fell_through_as_zero"]=(pc==0x11cf18)
            pending_branch=None
        if pc in watched and len(trace)<4096:
            trace.append(hex(pc))
        if pc in cutoffs:
            raise RuntimeError("stopped at unsupported original boundary "+hex(pc))
        if pc==COUNT_CALL:
            model=u.reg_read(UC_ARM64_REG_X0)
            vptr=struct.unpack("<Q",bytes(u.mem_read(model,8)))[0]
            callback=struct.unpack("<Q",bytes(u.mem_read(vptr+0x18,8)))[0]
            receipt["source_original_model_count_callback"]={
                "model_pointer":hex(model),
                "vtable_pointer":hex(vptr),
                "callback_pointer":hex(callback),
                "native_callback_target_observed_at_callsite":True,
                "callback_not_overridden_by_checkpoint437":True,
            }
        if pc==STATUS_LOAD:
            import unicorn.arm64_const as arm
            address=u.reg_read(arm.UC_ARM64_REG_X10)+0x40
            current=struct.unpack("<I",bytes(u.mem_read(address,4)))[0]
            if begin<=address<end and (address-begin-0x40)%PAIR_STRIDE==0:
                idx=(address-begin-0x40)//PAIR_STRIDE
                records.append({"pair_index":idx,"value_u32":current})
            else:
                records.append({"unmapped_source_owned_pair_address":hex(address),
                                "value_u32":current})
        if pc==STATUS_BRANCH:
            receipt["source_original_status_branches"].append(hex(pc))
            if branch_ledger_440:
                address=u.reg_read(UC_ARM64_REG_X10)+0x40
                assert begin<=address<end and (address-begin-0x40)%PAIR_STRIDE==0, (
                    "status branch pointer not native matcher pair",hex(address))
                index=(address-begin-0x40)//PAIR_STRIDE
                actual=struct.unpack("<I",bytes(u.mem_read(address,4)))[0]
                register_value=u.reg_read(UC_ARM64_REG_W11)&0xffffffff
                assert actual==register_value, (
                    "original LDR/CBNZ status value mismatch",index,actual,register_value)
                item={"pair_index":index,"status_u32":actual,
                      "status_register_w11":register_value,
                      "branch_pc":hex(pc),"next_pc":None,
                      "taken_to_nonzero_skip":None,
                      "fell_through_as_zero":None}
                receipt["source_original_status_gate_440"].append(item)
                pending_branch=item
        if pc==WEIGHT_WRITE:
            receipt["source_original_weight_writes"].append(hex(pc))
    def on_write(u,access,address,size,value,_):
        if address+size<=begin or address>=end:
            return
        if len(changed)<1024:
            changed.append({"address":hex(address),"size":size,
                "pc":hex(u.reg_read(UC_ARM64_REG_PC))})
        for i in range(PAIRS):
            field=begin+i*PAIR_STRIDE+0x40
            if address<field+4 and address+size>field:
                if len(statuses)<1024:
                    statuses.append({"pair_index":i,"address":hex(address),
                                     "size":size,
                                     "pc":hex(u.reg_read(UC_ARM64_REG_PC))})
    code_hook=uc.hook_add(UC_HOOK_CODE,on_code)
    write_hook=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    # 436 already restored X19 and the graph call's stack. X22 is the
    # original finalizer's graph member selected by 0x11e920.
    uc.reg_write(UC_ARM64_REG_X19,estimator)
    uc.reg_write(UC_ARM64_REG_X22,owner)
    uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
    uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
    try:
        uc.emu_start(FINALIZER_START,FINALIZER_END,
                     timeout=30_000_000,count=1_000_000)
        pc=uc.reg_read(UC_ARM64_REG_PC)
        receipt["source_original_postgraph_completion_pc"]=hex(pc)
        receipt["source_original_postgraph_completed"]=(
            pc==FINALIZER_END and
            hex(POSTGRAPH_CALL) in trace and
            hex(POSTGRAPH_ENTRY) in trace)
    except Exception as error:
        receipt["source_original_postgraph_execution_error"]={
            "type":type(error).__name__,
            "message":str(error)[:350],
            "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
            "recent_watched_pcs":trace[-20:],
        }
    finally:
        uc.hook_del(write_hook)
        uc.hook_del(code_hook)
        if math_import_installed:
            del vm.overrides[UNKNOWN_LIBM]
    receipt["source_original_postgraph_pair_after"]=snapshot()
    if branch_ledger_440:
        ledger=receipt["source_original_status_gate_440"]
        receipt["source_original_440_status_gate_all_completed"]=(
            len(ledger)==PAIRS and
            all(r["next_pc"] is not None and
                (r["taken_to_nonzero_skip"] or r["fell_through_as_zero"])
                for r in ledger))
    receipt["source_original_status_load_count"]=len(records)
    receipt["source_original_pair_field_writes_count"]=len(statuses)
    receipt["source_original_postgraph_entry_reached"]=hex(POSTGRAPH_ENTRY) in trace
    receipt["source_original_solver_boundary_not_crossed"]=(
        not any(hex(pc) in trace for pc in (0x11eaf4,0x122fcc,0x1287c0)))
    return receipt
