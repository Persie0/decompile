#!/usr/bin/env python3
"""Checkpoint337 original ARM64 metric near-zero/near-pi branch oracle.

Execute original 158-instruction 0xf4b7c and full 92-instruction
0x318084 scorer using synthetic proper 3x3 rotations. This extends
checkpoint336 to both near-zero and half-turn fallback branches.
Only imported ELF PLT acosf/sinf are test stubs. Do not claim
Android bionic libm or production camera parity.

All original source opcodes and final numerical f32 words are checked
from the SHA-pinned liblightcycle.so.
"""
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint336"))
import native_original_triangle_numeric as original

SHA=original.SHA
A0=0xf4cc0  # near-zero/near-pi branch enters
A1=0xf4d24  # ordinary axis/skew branch
HALF=0xf4cd4 # half-turn diagonal extraction
AXIS=0xf4d58 # ordinary skew normalization
RET=0xf4df0

# Name, matrix type, angle, optional reference orientation, angle
# Caution: original f32 rotation construction rounds sin/cos differently
# at 180 exactly; the source fallback is tested, not assumed to be ideal.
CASE_PARAMETERS=[
    ("identity","z",0.0,"I",0.0),
    ("z_min_000001","z",0.000001,"I",0.0),
    ("z_min_0001","z",0.0001,"I",0.0),
    ("z_min_001","z",0.001,"I",0.0),
    ("z_min_01","z",0.01,"I",0.0),
    ("z_min_1","z",0.1,"I",0.0),
    ("z_min_10","z",1.0,"I",0.0),
    ("z_170","z",170.0,"I",0.0),
    ("z_179","z",179.0,"I",0.0),
    ("z_179_9","z",179.9,"I",0.0),
    ("z_179_99","z",179.99,"I",0.0),
    ("z_179_999","z",179.999,"I",0.0),
    ("z_179_9999","z",179.9999,"I",0.0),
    ("z_180","z",180.0,"I",0.0),
    ("z_180_0001","z",180.0001,"I",0.0),
    ("z_180_001","z",180.001,"I",0.0),
    ("z_180_01","z",180.01,"I",0.0),
    ("z_180_1","z",180.1,"I",0.0),
    ("z_181","z",181.0,"I",0.0),
    ("z_190","z",190.0,"I",0.0),
    ("x_179_99","x",179.99,"I",0.0),
    ("x_180","x",180.0,"I",0.0),
    ("x_180_01","x",180.01,"I",0.0),
    ("y_179_99","y",179.99,"I",0.0),
    ("y_180","y",180.0,"I",0.0),
    ("y_180_01","y",180.01,"I",0.0),
    ("x_90_to_x_270","x",270.0,"x",90.0),
    ("z_30_to_z_210","z",210.0,"z",30.0),
    ("z_150_to_z_330","z",330.0,"z",150.0),
    ("z_90_to_z_269_999","z",269.999,"z",90.0),
    ("z_90_to_z_270_001","z",270.001,"z",90.0),
    ("z_minus179_99","z",-179.99,"I",0.0),
    ("z_minus180","z",-180.0,"I",0.0),
]

def case_matrix(axis,degrees):
    return original.I if axis=="I" else original.matrix(axis,degrees)

def execute(raw,name,mode,mats):
    vm,trace=original.run_vm(raw,name,mode)
    if mode==original.HELPER:
        vm.mem_write(original.MATRIX_A,original.flat(mats[0]))
        vm.mem_write(original.MATRIX_B,original.flat(mats[1]))
        vm.reg_write(original.UC_ARM64_REG_X0,original.MATRIX_A)
        vm.reg_write(original.UC_ARM64_REG_X1,original.MATRIX_B)
    else:
        body=bytearray(128*3)
        for j,m in enumerate(mats):
            body[j*128:j*128+36]=original.flat(m)
        vm.mem_write(original.RECORDS,bytes(body))
        vm.mem_write(original.TRIANGLES,struct.pack("<iii",0,1,2))
        vm.mem_write(original.GRAPH,struct.pack("<QQ",original.RECORDS,original.RECORDS+len(body)))
        vm.mem_write(original.GRAPH+0x30,struct.pack("<QQ",original.TRIANGLES,original.TRIANGLES+12))
        vm.reg_write(original.UC_ARM64_REG_X0,original.GRAPH)
        vm.reg_write(original.UC_ARM64_REG_X1,0)
    try:
        vm.emu_start(mode,original.RETURN+4,timeout=2_000_000,count=2500)
    except Exception:
        print("CHECKPOINT337_EXECUTION_EXCEPTION",name,hex(mode),[hex(x) for x in trace["pcs"][-30:]])
        raise
    assert trace["pcs"][0]==mode and trace["pcs"][-1]==original.RETURN,(name,mode)
    assert trace["helper_entered"] and trace["helper_return"],(name,mode)
    assert len(trace["libm"])==2,(name,trace["libm"])
    output_bits=vm.reg_read(original.UC_ARM64_REG_S0)&0xffffffff
    output=original.unbits(output_bits)
    assert math.isfinite(output),(name,output_bits)
    # The half-turn and normal sine/axis branches have mutually exclusive paths.
    half=HALF in trace["pcs"]
    normal=AXIS in trace["pcs"]
    assert not (half and normal),(name,mode,"half",half,"normal",normal)
    return {
        "source_output_f32_bits":output_bits,
        "source_output_float":output,
        "source_halfturn_diagonal_branch":half,
        "source_normal_skew_branch":normal,
        "source_near_zero_path":(not half and not normal),
        "source_rare_pi_clamp_branch":0xf4c80 in trace["pcs"],
        "source_direct_return_pc":hex(trace["pcs"][-1]),
        "source_input_matrices_f32_bits":[[original.bits(x) for x in m] for m in mats],
        "source_libm_calls":trace["libm"],
        "source_instruction_count":len(trace["pcs"]),
        "source_visited_0xf4c90":0xf4c90 in trace["pcs"],
        "source_visited_0xf4d24":0xf4d24 in trace["pcs"],
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint337-original-halfturn.json"))
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    result=[]
    for name,axis,angle,reference_axis,reference_angle in CASE_PARAMETERS:
        m=case_matrix(axis,angle)
        ref=case_matrix(reference_axis,reference_angle)
        source_helper=execute(raw,name,original.HELPER,[ref,m])
        source_full=execute(raw,name,original.SCORER,[ref,ref,m])
        # Full scorer for ref/ref/m composes m*ref and compares with
        # ref, therefore for nonidentity reference axis it can produce
        # a different angle. We measure both native outputs independently.
        row={
           "name":name,"axis":axis,"degrees":angle,
           "reference_axis":reference_axis,"reference_degrees":reference_angle,
           "source_helper":source_helper,"source_full_scorer":source_full,
        }
        result.append(row)
        print("CHECKPOINT337_HALF_CASE_PASS",name,
              round(math.degrees(source_helper["source_output_float"]),7),
              source_helper["source_halfturn_diagonal_branch"],
              round(source_full["source_output_float"],7),
              source_full["source_halfturn_diagonal_branch"])
    pth=args.output
    pth.write_text(json.dumps({
        "checkpoint":337,"source_elf_sha256":SHA,
        "source_original_helper_and_triangle_scorer_executed":True,
        "imported_bionic_acosf_sinf_stubbed":True,
        "halfturn_branch_source_executed":any(x["source_helper"]["source_halfturn_diagonal_branch"] for x in result),
        "ordinary_branch_source_executed":any(x["source_helper"]["source_normal_skew_branch"] for x in result),
        "source_real_graph_preparation_executed":False,
        "source_actual_android_libm_executed":False,
        "source_original_device_pixels_executed":False,
        "cases":result,
    },indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT337_ORIGINAL_HALFTURN_PASS",len(result),
          sum(x["source_helper"]["source_halfturn_diagonal_branch"] for x in result),
          sum(x["source_full_scorer"]["source_halfturn_diagonal_branch"] for x in result))
if __name__=="__main__":
    main()
