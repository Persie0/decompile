#!/usr/bin/env python3
"""Compile pinned AOSP Android 13/14 e_fmodf.c and emit bitwise oracle.

AOSP source is downloaded separately by the PUBLIC Playground workflow.
The pristine AOSP Git blob must equal:
  1b6bf36f9cba5eeb45bb61943c288310b21248e8
at the identical FreeBSD-derived file path in both branches.

The host-only source build changes *include directives and shims*
but never changes the AOSP integer shift/subtract arithmetic.
It is NOT a physical Android binary nor Android device observation.

For the original GCam numerical helper the imported float32 divisor
is exactly 0x40c90fdb; all input dividends are finite nonnegative.
"""
import argparse
import ctypes
import hashlib
import json
import math
import random
import struct
import subprocess
from pathlib import Path

AOSP_BLOB_SHA="1b6bf36f9cba5eeb45bb61943c288310b21248e8"
ORIGINAL_MODULUS_BITS=0x40C90FDB
ORIGINAL_MODULUS=struct.unpack("<f",struct.pack("<I",ORIGINAL_MODULUS_BITS))[0]


def bits(value):
    return struct.unpack("<I",struct.pack("<f",value))[0]


def number(word):
    return struct.unpack("<f",struct.pack("<I",word))[0]


def load_aosp_reference(source_file,build_dir):
    contents=source_file.read_bytes()
    git_blob=hashlib.sha1(b"blob "+str(len(contents)).encode()+b"\x00"+contents).hexdigest()
    assert git_blob==AOSP_BLOB_SHA,(source_file,git_blob)
    text=contents.decode("utf-8")
    assert "float\n__ieee754_fmodf(float x, float y)" in text
    assert text.count("GET_FLOAT_WORD")>=2
    assert text.count("SET_FLOAT_WORD")>=2
    assert text.count("hx-hy")>=2
    assert text.count("while(n--)")==1

    build_dir.mkdir(parents=True,exist_ok=True)
    # The ONLY source changes are replacement of the platform-specific
    # FreeBSD headers/identifier macro with equivalent portable shims.
    # The original AOSP arithmetic algorithm is not rewritten.
    compatible=text.replace("#include <sys/cdefs.h>",
                             "#include <stdint.h>\n#include <sys/types.h>\n#define __FBSDID(text)")
    compatible=compatible.replace('#include "math_private.h"',
                                  '#include "checkpoint313_math_private_shim.h"')
    assert compatible!=text and '#include "math_private.h"' not in compatible
    (build_dir/"e_fmodf_original_compatible.c").write_text(compatible)
    (build_dir/"checkpoint313_math_private_shim.h").write_text("""#include <stdint.h>
#include <string.h>
#define GET_FLOAT_WORD(out, value) do { \\
  float _fmodf_temp = (value); \\
  uint32_t _fmodf_bits; memcpy(&_fmodf_bits, &_fmodf_temp, 4); \\
  (out) = (int32_t)_fmodf_bits; \\
} while (0)
#define SET_FLOAT_WORD(value, inword) do { \\
  uint32_t _fmodf_bits = (uint32_t)(inword); \\
  memcpy(&(value), &_fmodf_bits, 4); \\
} while (0)
#define nan_mix_op(x,y,op) ((x) op (y))
""")
    library=build_dir/"libaosp_original_fmodf_reference.so"
    subprocess.run([
        "cc","-O2","-fPIC","-shared","-std=gnu11",
        "-fno-fast-math","-fno-builtin-fmodf",
        "-I",str(build_dir),
        str(build_dir/"e_fmodf_original_compatible.c"),
        "-lm","-o",str(library),
    ],check=True)
    fn=ctypes.CDLL(str(library.resolve())).__ieee754_fmodf
    fn.argtypes=[ctypes.c_float,ctypes.c_float]
    fn.restype=ctypes.c_float
    def run(x,y=ORIGINAL_MODULUS):
        return bits(fn(ctypes.c_float(x),ctypes.c_float(y)))
    assert run(0.0)==0
    assert run(ORIGINAL_MODULUS)==0
    assert run(1.0)==bits(1.0)
    return run,git_blob


def sample_inputs():
    data={
        0,1,2,3,0x007fffff,0x00800000,0x00800001,
        0x3f800000,0x40000000,0x40490fdb,
        ORIGINAL_MODULUS_BITS-2,ORIGINAL_MODULUS_BITS-1,
        ORIGINAL_MODULUS_BITS,ORIGINAL_MODULUS_BITS+1,
        ORIGINAL_MODULUS_BITS+2,0x7f7fffff,
    }
    # Bin sizes around integer multiples of the exact original divisor.
    for i in range(1,3000):
        value=number(bits(float(i)*float(ORIGINAL_MODULUS)))
        u=bits(value)
        for delta in [-3,-2,-1,0,1,2,3]:
            if 0<=u+delta<0x7f800000:
                data.add(u+delta)
    # Reproducible coverage of normal and subnormal positive finite
    # bit patterns (including high exponent/long integer division).
    rand=random.Random(313)
    for _ in range(16384):
        word=rand.getrandbits(31)
        if word<0x7f800000:
            data.add(word)
    # Dense neighborhood of the critical original angle modulus.
    for delta in range(-2048,2049):
        data.add(ORIGINAL_MODULUS_BITS+delta)
    return sorted(data)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--aosp-source",type=Path,required=True)
    ap.add_argument("--build-dir",type=Path,required=True)
    ap.add_argument("--oracle",type=Path,required=True)
    ap.add_argument("--metadata",type=Path,required=True)
    args=ap.parse_args()
    runner,sha=load_aosp_reference(args.aosp_source,args.build_dir)
    inputs=sample_inputs()
    with args.oracle.open("w") as out:
        for word in inputs:
            result=runner(number(word))
            assert result<ORIGINAL_MODULUS_BITS,(word,result)
            out.write(f"{word:08x} {result:08x}\n")
    metadata={
        "checkpoint":313,
        "aosp_android13_android14_same_blob_sha":sha,
        "original_gcam_fmodf_modulus_f32_bits":ORIGINAL_MODULUS_BITS,
        "aosp_c_compiled_on_linux_runner":True,
        "device_android_arm64_bionic_binary_executed":False,
        "source_math_arithmetic_preserved":True,
        "checked_positive_finite_float32_inputs":len(inputs),
        "oracle_first":f"{inputs[0]:08x}",
        "oracle_last":f"{inputs[-1]:08x}",
    }
    args.metadata.write_text(json.dumps(metadata,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT313_AOSP_FMODF_ORIGINAL_C_COMPILED",sha)
    print("CHECKPOINT313_AOSP_FMODF_ORACLE_BUILT",len(inputs),f"{inputs[0]:08x}",f"{inputs[-1]:08x}")


if __name__=="__main__":main()
