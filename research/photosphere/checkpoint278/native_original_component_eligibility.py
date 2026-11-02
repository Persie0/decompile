#!/usr/bin/env python3
"""Checkpoint278: real GCam ARM64 connected component eligibility query.

Execute original liblightcycle.so 0x122dbc graph edge helper and 0x11ef24
per-image largest-component query on explicitly synthetic node fixtures.
Original component construction 0x1252d4 and DFS 0x125514 must run; do not
replace them with host-component simulation. No original AddImage/camera
capture or device pixel parity is asserted by this isolated graph probe.
"""
import json
import struct
import sys
import traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/photosphere/checkpoint218"))
from native_linear_clone_probe import VM, SHA

ORIGINAL_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert SHA==ORIGINAL_SHA,("unpinned original ELF",SHA)

def u64(vm,ptr):
    return struct.unpack("<Q",bytes(vm.uc.mem_read(ptr,8)))[0]

def descriptor(vm,ptr):
    return list(struct.unpack("<3Q",bytes(vm.uc.mem_read(ptr,24))))

def test_case(name,count,undirected_edges,expected):
    # Synthetic estimator and 0x30-byte native graph-node records; graph
    # operations, traversal, cache build and eligibility are original ARM64.
    vm=VM()
    estimator=vm.alloc(0x280)
    vm.uc.mem_write(estimator,bytes(0x280))
    owners=[]
    for i in range(count):
        node=vm.alloc(0x30)
        vm.uc.mem_write(node,bytes(0x30))
        vm.uc.mem_write(node+8,struct.pack("<I",i))
        owners.append(node)
    vector=vm.alloc(max(8,count*8))
    vm.uc.mem_write(vector,struct.pack("<"+"Q"*count,*owners))
    vm.uc.mem_write(estimator+0x98,struct.pack("<3Q",
        vector,vector+count*8,vector+count*8))
    assert descriptor(vm,estimator+0xb0)==[0,0,0]

    # Genuine original C++ native directed adjacency helper; explicitly
    # invoke twice because original AddImage does so for an accepted pair.
    for a,b in undirected_edges:
        assert a!=b and 0<=a<count and 0<=b<count
        vm.call(0x122dbc,owners[a],owners[b])
        vm.call(0x122dbc,owners[b],owners[a])
    adjacency=[]
    for node in owners:
        begin,end,capacity=descriptor(vm,node+0x10)
        if begin:
            assert end>=begin and (end-begin)%8==0 and capacity>=end
            values=[u64(vm,p) for p in range(begin,end,8)]
        else:
            assert begin==end==capacity==0
            values=[]
        adjacency.append([owners.index(p) for p in values])
    for a,b in undirected_edges:
        assert b in adjacency[a] and a in adjacency[b]
    returned=[]
    first_cache=None
    for i in range(count):
        value=vm.call(0x11ef24,estimator,i)
        assert value in (0,1),(name,"nonboolean native return",i,value)
        returned.append(value)
        if i==0:
            first_cache=descriptor(vm,estimator+0xb0)
            assert first_cache[0]!=0 and first_cache[1]>first_cache[0]
        # Subsequent queries reuse native cache; do not repopulate it
        # between calls. The original exact return is authoritative.
    final_cache=descriptor(vm,estimator+0xb0)
    assert final_cache==first_cache,(name,"unexpected native component-cache rebuild")
    assert (final_cache[1]-final_cache[0])%24==0
    component_records=(final_cache[1]-final_cache[0])//24
    assert returned==expected,(name,"native original component eligibility",returned,expected)
    return {
        "case":name,
        "synthetic_owner_ids":list(range(count)),
        "input_undirected_edges":[list(e) for e in undirected_edges],
        "original_native_reciprocal_adjacency_by_image":adjacency,
        "expected_per_image_eligibility":expected,
        "original_native_0x11ef24_results":returned,
        "original_component_cache_record_count":component_records,
        "original_cache_b0_begin_end_cap":first_cache,
        "original_cache_reused_across_queries":True,
        "original_graph_link_function":"0x122dbc",
        "original_component_builder":"0x1252d4",
        "original_component_query":"0x11ef24",
        "original_actual_addimage_not_executed_in_this_fixture":True
    }

def main():
    cases=[
        ("two_linked",2,[(0,1)],[1,1]),
        ("three_one_link",3,[(0,1)],[1,1,0]),
        ("four_tied_two_links",4,[(0,1),(2,3)],[1,1,1,1]),
        ("three_isolated",3,[],[1,1,1]),
    ]
    results=[]
    for name,count,edges,expected in cases:
        try:
            outcome=test_case(name,count,edges,expected)
        except Exception as exc:
            print("CHECKPOINT278_NATIVE_COMPONENT_CASE_FAILED",
                  name,type(exc).__name__,str(exc),file=sys.stderr,flush=True)
            traceback.print_exc(file=sys.stderr)
            raise
        results.append(outcome)
        print("CHECKPOINT278_NATIVE_COMPONENT_CASE",name,
              "results",outcome["original_native_0x11ef24_results"],
              "records",outcome["original_component_cache_record_count"],
              "adjacency",outcome["original_native_reciprocal_adjacency_by_image"],
              flush=True)
    doc={
        "original_elf_sha256":SHA,
        "original_executed_functions":["0x122dbc","0x11ef24","0x1252d4","0x125514"],
        "source":"Original GCam 8.8.225 ARM64 on explicitly constructed native graph-node fixture",
        "cases":results,
        "real_bionic_rng_used":False,
        "original_addimage_executed":False,
        "camera_calibration_seams_and_device_pixels_verified":False
    }
    print("CHECKPOINT278_NATIVE_COMPONENT_BEGIN")
    print(json.dumps(doc,separators=(",",":")))
    print("CHECKPOINT278_NATIVE_COMPONENT_END")

if __name__=="__main__":
    main()
