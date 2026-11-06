#!/usr/bin/env python3
"""Checkpoint336: execute source-original ARM64 3x3 angular metric and triangle scorer.

The original code at 0xf4b7c (158 ARM64 instructions) and at 0x318084
(92 instructions) is unmodified and executed from a SHA256-pinned ELF.
The two imported C libm functions at PLT 0x3fbbd0 and 0x3fbbe0 are
explicitly stubbed with Python acos/sin rounded to f32, and replaced
ONLY at those external PLT entry points. Thus, this proves the original
ARM64 matrix arithmetic and branch behavior, NOT exact Android libm.

Inputs are synthetic 3x3 float32 matrices at the native ABI layout and
synthetic 12-byte triangle indices in the original graph context.
No original record producer, camera calibration, Android device or
panorama output is executed.
"""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X30,
    UC_ARM64_REG_S0,
)

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
HELPER=0xF4B7C
SCORER=0x318084
ACOS_PLT=0x3FBBD0
SIN_PLT=0x3FBBE0
RETURN=0x20100000
DATA=0x20000000
RECORDS=DATA+0x10000
TRIANGLES=DATA+0x30000
GRAPH=DATA+0x50000
MATRIX_A=DATA+0x60000
MATRIX_B=DATA+0x61000
SP=DATA+0xF8000
RET=b"\xc0\x03\x5f\xd6"

def f32(v):
    return struct.unpack("<f",struct.pack("<f",v))[0]
def bits(v):
    return struct.unpack("<I",struct.pack("<f",v))[0]
def unbits(v):
    return struct.unpack("<f",struct.pack("<I",v))[0]
def matrix(axis, degrees):
    t=math.radians(degrees)
    c=f32(math.cos(t)); s=f32(math.sin(t))
    if axis=="z":return [c,-s,0,s,c,0,0,0,1]
    if axis=="x":return [1,0,0,0,c,-s,0,s,c]
    if axis=="y":return [c,0,s,0,1,0,-s,0,c]
    raise AssertionError(axis)

I=[1.,0.,0.,0.,1.,0.,0.,0.,1.]
def flat(m):
    return struct.pack("<"+"f"*9,*m)

# name, A, B, mathematical angle (only for genuine orthogonal rotations).
HELPER_CASES=[
 ("identity",I,I,0.),
 ("z_10",I,matrix("z",10),10.),
 ("z_30",I,matrix("z",30),30.),
 ("z_60",I,matrix("z",60),60.),
 ("z_90",I,matrix("z",90),90.),
 ("z_120",I,matrix("z",120),120.),
 ("z_150",I,matrix("z",150),150.),
 ("x_30",I,matrix("x",30),30.),
 ("x_90",I,matrix("x",90),90.),
 ("y_45",I,matrix("y",45),45.),
 ("y_120",I,matrix("y",120),120.),
 ("same_z_30",matrix("z",30),matrix("z",30),0.),
 ("z_30_vs_z_60",matrix("z",30),matrix("z",60),30.),
 ("z_60_vs_z_30",matrix("z",60),matrix("z",30),30.),
 ("z_90_vs_z_120",matrix("z",90),matrix("z",120),30.),
 ("x_10_vs_x_30",matrix("x",10),matrix("x",30),20.),
 ("y_90_vs_y_120",matrix("y",90),matrix("y",120),30.),
]
# Full scorer input uses three record matrices, in source input order,
# and the synthetic 12-byte triad (0,1,2). The assembly computes its
# own 3x3 composition from records 0 and 2 and compares against 1.
PARENT_CASES=[
 ("three_identity",[I,I,I]),
 ("third_z_10",[I,I,matrix("z",10)]),
 ("third_z_30",[I,I,matrix("z",30)]),
 ("third_z_90",[I,I,matrix("z",90)]),
 ("first_z_30",[matrix("z",30),I,I]),
 ("second_z_30",[I,matrix("z",30),I]),
 ("first_30_third_30",[matrix("z",30),I,matrix("z",30)]),
 ("first_30_second_30",[matrix("z",30),matrix("z",30),I]),
 ("first_30_second_60_third_30",[matrix("z",30),matrix("z",60),matrix("z",30)]),
 ("first_30_second_0_third_minus30",[matrix("z",30),I,matrix("z",-30)]),
 ("all_z_30",[matrix("z",30)]*3),
 ("third_x_45",[I,I,matrix("x",45)]),
 ("third_y_45",[I,I,matrix("y",45)]),
 ("first_x_30_second_y_45_third_z_60",[matrix("x",30),matrix("y",45),matrix("z",60)]),
]

def run_vm(original,name,entry):
    vm=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    lower=0x10000
    length=((len(original)-lower+4095)//4096)*4096
    assert lower+length < DATA
    vm.mem_map(lower,length)
    vm.mem_write(lower,original[lower:])
    vm.mem_map(DATA,0x200000)
    vm.mem_write(RETURN,RET)
    for addr in (ACOS_PLT,SIN_PLT):
        vm.mem_write(addr,RET)  # ONLY imported external entries, never metric/scorer source
    vm.reg_write(UC_ARM64_REG_SP,SP)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    trace={"pcs":[],"libm":[],"helper_entered":False,"helper_return":False}
    def hook(u,pc,size,ctx):
        trace["pcs"].append(pc)
        if pc==RETURN:
            u.emu_stop()
            return
        if pc==HELPER:
            trace["helper_entered"]=True
        if pc==0xf4df0:
            trace["helper_return"]=True
        if pc in (ACOS_PLT,SIN_PLT):
            arg=unbits(u.reg_read(UC_ARM64_REG_S0))
            if pc==ACOS_PLT:
                op="acosf"
                ret=math.acos(arg) if -1.<=arg<=1. else float("nan")
            else:
                op="sinf"
                ret=math.sin(arg)
            retbits=bits(ret)
            trace["libm"].append({"name":op,"arg_f32_bits":bits(arg),"result_f32_bits":retbits})
            u.reg_write(UC_ARM64_REG_S0,retbits)
    vm.hook_add(UC_HOOK_CODE,hook)
    return vm,trace

def execute(original,name,mode,mats,expected_deg=None):
    vm,trace=run_vm(original,name,mode)
    if mode==HELPER:
        vm.mem_write(MATRIX_A,flat(mats[0]))
        vm.mem_write(MATRIX_B,flat(mats[1]))
        vm.reg_write(UC_ARM64_REG_X0,MATRIX_A)
        vm.reg_write(UC_ARM64_REG_X1,MATRIX_B)
    else:
        assert mode==SCORER and len(mats)==3
        body=bytearray(3*128)
        for i,m in enumerate(mats):
            body[i*128:i*128+36]=flat(m)
        vm.mem_write(RECORDS,bytes(body))
        vm.mem_write(TRIANGLES,struct.pack("<iii",0,1,2))
        vm.mem_write(GRAPH,struct.pack("<QQ",RECORDS,RECORDS+len(body)))
        vm.mem_write(GRAPH+0x30,struct.pack("<QQ",TRIANGLES,TRIANGLES+12))
        vm.reg_write(UC_ARM64_REG_X0,GRAPH)
        vm.reg_write(UC_ARM64_REG_X1,0)
    try:
        vm.emu_start(mode,RETURN+4,timeout=2_000_000,count=2000)
    except Exception:
        print("CHECKPOINT336_EXCEPTION",name,hex(mode),"recent",[hex(i) for i in trace["pcs"][-30:]],"libm",trace["libm"])
        raise
    assert trace["pcs"] and trace["pcs"][0]==mode and trace["pcs"][-1]==RETURN,(name,[hex(i) for i in trace["pcs"][-20:]])
    assert trace["helper_entered"] and trace["helper_return"],(name,trace["pcs"][-20:])
    out=vm.reg_read(UC_ARM64_REG_S0)
    score=unbits(out)
    assert math.isfinite(score),(name,out)
    assert len(trace["libm"])>=1,(name,trace)
    if expected_deg is not None:
        if mode==HELPER:
            assert abs(math.degrees(score)-expected_deg)<0.04,(name,score,expected_deg)
    return {
        "name":name,
        "source_entry_pc":hex(mode),
        "input_matrices_f32_bits":[[bits(t) for t in mat] for mat in mats],
        "original_native_output_f32_bits":out,
        "original_native_output_f32":score,
        "source_executed_original_helper":trace["helper_entered"] and trace["helper_return"],
        "imported_bionic_libm_stubbed":True,
        "source_imported_libm_calls":trace["libm"],
        "source_instruction_count":len(trace["pcs"]),
        "original_stop_pc":hex(trace["pcs"][-1]),
        "expected_canonical_angle_degrees":expected_deg,
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint336-original-numeric.json"))
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x318084:("sub","sp, sp, #0x50"),
        0x3180c0:("ldr","x8, [x0]"),
        0x3180d0:("add","x11, x8, x11, lsl #7"),
        0x3180d4:("add","x0, x8, x9, lsl #7"),
        0x318194:("bl","#0xf4b7c"),
        0x31819c:("fcvt","d0, s0"),
        0x3181a4:("ldr","d1, [x8, #0x8d0]"),
        0x3181a8:("fmul","d0, d0, d1"),
        0xf4b7c:("sub","sp, sp, #0x90"),
        0xf4c44:("fcvt","d3, s3"),
        0xf4c94:("bl","#0x3fbbd0"),
        0xf4ca8:("bl","#0x3fbbe0"),
        0xf4de8:("fsqrt","s0, s0"),
        0xf4df0:("ret",""),
    }
    for pc,expected in pins.items():
        got=list(cs.disasm(raw[pc:pc+4],pc))
        assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
    helpers=[execute(raw,name,HELPER,[A,B],angle) for name,A,B,angle in HELPER_CASES]
    parents=[execute(raw,name,SCORER,mats) for name,mats in PARENT_CASES]
    for row in helpers:
        print("CHECKPOINT336_HELPER_PASS",row["name"],hex(row["original_native_output_f32_bits"]),row["original_native_output_f32"],len(row["source_imported_libm_calls"]))
    for row in parents:
        print("CHECKPOINT336_SCORER_PASS",row["name"],hex(row["original_native_output_f32_bits"]),row["original_native_output_f32"],len(row["source_imported_libm_calls"]))
    report={
      "checkpoint":336,"original_elf_sha256":SHA,"opcode_pins":len(pins),
      "original_metric_helper_source_executed":True,
      "original_triangle_scorer_source_executed":True,
      "external_android_libm_original_executed":False,
      "imported_libm_math_stubbed":True,
      "graph_preparation_source_executed":False,
      "source_record_production_executed":False,
      "actual_camera_stitching_executed":False,
      "helper_cases":helpers,"scorer_cases":parents,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT336_ORIGINAL_NUMERIC_PASS",len(helpers),len(parents),len(pins))

if __name__=="__main__":
    main()
