"""Checkpoint440: original four-vector FOV handoff on the live six-pair VM.

Run original GCam ARM64 0x11ec00..0x11ec3c following checkpoint439's
source-original four-image graph + postgraph return. This is a controlled
join AFTER the unexecuted optimizer/solver, not a natural SessionImpl Flush.
Only a zero-initialized FOV destination owner and its pointer at +0x270 are
test-supplied; no pair/vector source bytes, statuses, scores or graph data
are fabricated. Native helper execution fails closed on unsupported ABI.
"""
import hashlib
import struct

from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X19,
    UC_ARM64_REG_X22, UC_ARM64_REG_X30,
)

FINALIZER_COPY_START=0x11ec00
FINALIZER_COPY_STOP=0x11ec3c
HELPERS={"pair_deep_copy":0x124098,"node24_copy":0x124880,
         "triplet12_copy":0x12512c}
# Source-original estimator members and FOV-owned destination vector heads.
VECTORS=[
    ("pairs128",0xf8,0x48,128,6),
    ("nodes24",0x110,0x60,24,4),
    ("pair_triangles12",0x128,0x78,12,2),
    ("image_triangles12",0x140,0x90,12,2),
]
CUTOFFS={0x11eaf4,0x122fcc,0x1287c0,0x3fbcb0}

def inspect_original_four_vector_copy(vm,estimator,graph,postgraph):
    uc=vm.uc
    assert graph["source_original_graph_entry_and_return_verified"]
    assert postgraph["source_original_postgraph_completed"]
    assert postgraph["source_original_postgraph_entry_reached"]
    assert postgraph["source_original_same_estimator_verified"]
    assert postgraph["source_original_440_status_gate_all_completed"]
    assert postgraph["source_original_postgraph_test_controlled_host_math"]
    assert not postgraph["source_original_pair_status_field_writes"]
    assert [p["status_u32"] for p in
            postgraph["source_original_postgraph_pair_after"]["pairs"]]==[0,0,0,0,2,0]

    def vector(owner, offset, stride, expected, payload=True):
        begin,end,cap=struct.unpack("<3Q",bytes(uc.mem_read(owner+offset,24)))
        assert 0<=begin<=end<=cap and (end-begin)%stride==0
        size=end-begin
        assert size<=stride*128,("copy owner unexpectedly large",hex(owner),hex(offset),size)
        count=size//stride
        raw=bytes(uc.mem_read(begin,size)) if size else b""
        return {"begin":hex(begin),"end":hex(end),"capacity":hex(cap),
                "count":count,"stride":stride,
                "sha256":hashlib.sha256(raw).hexdigest(),
                "payload":raw}

    sources={}
    for name,source_off,target_off,stride,expected in VECTORS:
        info=vector(estimator,source_off,stride,expected)
        assert info["count"]==expected,(name,info["count"],expected)
        sources[name]=info
    pair_data=sources["pairs128"]["payload"]
    assert [struct.unpack_from("<I",pair_data,128*i+0x40)[0] for i in range(6)]==[0,0,0,0,2,0]
    assert [list(struct.unpack_from("<ii",pair_data,128*i+0x44))
            for i in range(6)]==[[0,1],[0,2],[1,2],[0,3],[1,3],[2,3]]

    receipt={
        "source_original_same_six_matcher_pairs_verified":True,
        "source_original_graph_and_postgraph_returned":True,
        "source_original_fov_copy_caller":hex(FINALIZER_COPY_START),
        "source_original_fov_copy_boundary_stop":hex(FINALIZER_COPY_STOP),
        "source_original_solver_phase_skipped":True,
        "source_original_fov_owner_pointer_test_supplied":True,
        "source_original_ceres_not_executed":True,
        "source_original_four_vector_copy_completed":False,
        "source_original_four_vector_copy_verified":False,
        "source_original_original_helper_visits":[],
        "source_original_copy_watched_pcs":[],
        "source_original_copy_source_headers_before":{
            key:dict((k,v) for k,v in value.items() if k!="payload")
            for key,value in sources.items()},
    }
    prior=vm.u64(estimator+0x270)
    receipt["source_original_fov_owner_prior_pointer"]=hex(prior)
    if prior:
        receipt["source_original_copy_execution_error"]={
            "type":"UnsupportedOwnerState",
            "message":"live estimator has nonzero native FOV owner; test will not replace it"}
        return receipt
    fov=vm.alloc(0x200)
    uc.mem_write(fov,bytes(0x200))
    uc.mem_write(estimator+0x270,struct.pack("<Q",fov))
    receipt["source_original_test_fov_owner_address"]=hex(fov)
    watched=set(HELPERS.values())|{FINALIZER_COPY_START,FINALIZER_COPY_STOP,
        0x11ec14,0x11ec20,0x11ec2c,0x11ec38,*CUTOFFS}
    def on_code(u,pc,size,_):
        if pc in watched:
            if len(receipt["source_original_copy_watched_pcs"])<128:
                receipt["source_original_copy_watched_pcs"].append(hex(pc))
        if pc in CUTOFFS:
            raise RuntimeError("unsupported source solver/Ceres/libm boundary "+hex(pc))
        if pc in HELPERS.values():
            receipt["source_original_original_helper_visits"].append(hex(pc))
    h=uc.hook_add(UC_HOOK_CODE,on_code)
    uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
    uc.reg_write(UC_ARM64_REG_X19,estimator)
    # Explicitly controlled finalizer join; source copy's X22 guard has
    # no naturally executed optimizer setup on this VM.
    uc.reg_write(UC_ARM64_REG_X22,0)
    uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
    try:
        uc.emu_start(FINALIZER_COPY_START,FINALIZER_COPY_STOP,
                     timeout=30_000_000,count=1_000_000)
        receipt["source_original_copy_completion_pc"]=hex(uc.reg_read(UC_ARM64_REG_PC))
        receipt["source_original_four_vector_copy_completed"]=(
            uc.reg_read(UC_ARM64_REG_PC)==FINALIZER_COPY_STOP)
    except Exception as error:
        receipt["source_original_copy_execution_error"]={
            "type":type(error).__name__,"message":str(error)[:500],
            "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
            "visited_helpers":receipt["source_original_original_helper_visits"][-8:],
            "watched_tail":receipt["source_original_copy_watched_pcs"][-24:],
        }
    finally:
        uc.hook_del(h)

    # Report source integrity even if a partial native copy failed.
    source_after={}
    for name,source_off,target_off,stride,expected in VECTORS:
        try:
            source_after[name]=vector(estimator,source_off,stride,expected)
        except Exception as error:
            receipt.setdefault("source_original_copy_source_read_errors",[]).append({
                "vector":name,"error":str(error)[:200]})
    receipt["source_original_copy_sources_unchanged"]=(
        len(source_after)==4 and
        all(sources[key]["payload"]==source_after[key]["payload"] and
            sources[key]["begin"]==source_after[key]["begin"] and
            sources[key]["end"]==source_after[key]["end"] and
            sources[key]["capacity"]==source_after[key]["capacity"]
            for key in sources))
    receipt["source_original_copy_source_headers_after"]={
        key:{k:v for k,v in data.items() if k!="payload"}
        for key,data in source_after.items()}
    if not receipt["source_original_four_vector_copy_completed"]:
        return receipt
    destinations={}
    try:
        for name,source_off,target_off,stride,expected in VECTORS:
            dest=vector(fov,target_off,stride,expected)
            destinations[name]=dest
            assert dest["count"]==expected,(name,dest["count"])
            assert int(dest["begin"],16)!=int(sources[name]["begin"],16),(
                name,"FOV destination aliases native source")
        copied_pairs=destinations["pairs128"]["payload"]
        exact_fields=[]
        for i in range(6):
            a=pair_data[128*i:128*(i+1)]
            b=copied_pairs[128*i:128*(i+1)]
            exact_fields.append({
                "pair_index":i,
                "source_status_u32":struct.unpack_from("<I",a,0x40)[0],
                "copied_status_u32":struct.unpack_from("<I",b,0x40)[0],
                "matrix_and_score_bytes_equal":a[:0x28]==b[:0x28],
                "status_and_endpoints_bytes_equal":a[0x40:0x4c]==b[0x40:0x4c],
                "whole_record_bytes_equal":a==b,
                "nested_payload_may_require_deep_copy":True,
            })
        receipt["source_original_copied_pair_field_comparisons"]=exact_fields
        receipt["source_original_native_triplet_copies_byte_equal"]=all(
            sources[name]["payload"]==destinations[name]["payload"]
            for name in ("pair_triangles12","image_triangles12"))
        receipt["source_original_four_vector_copy_verified"]=(
            receipt["source_original_copy_sources_unchanged"] and
            all(p["matrix_and_score_bytes_equal"] and
                p["status_and_endpoints_bytes_equal"] for p in exact_fields) and
            receipt["source_original_native_triplet_copies_byte_equal"] and
            receipt["source_original_original_helper_visits"]==[
                hex(HELPERS["pair_deep_copy"]),
                hex(HELPERS["node24_copy"]),
                hex(HELPERS["triplet12_copy"]),
                hex(HELPERS["triplet12_copy"])])
    except Exception as error:
        receipt["source_original_copy_validation_error"]={
            "type":type(error).__name__,"message":str(error)[:500]}
    receipt["source_original_fov_vector_dest_headers"]={
        name:{k:v for k,v in data.items() if k!="payload"}
        for name,data in destinations.items()}
    return receipt
