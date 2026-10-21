"""Execute CameraRotationModel's original +0x20 Rodrigues matrix routine."""
import hashlib, math, os, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_LR, UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X30, UC_ARM64_REG_S0

ELF=Path(os.environ.get("LIGHTCYCLE_ELF","research/native/liblightcycle.so"))
EXPECTED="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
BASE=0x10000000; DATA=0x60000000; STACK=0x70000000; RET=0x80000000
def f32(x): return struct.unpack("<f",struct.pack("<f",x))[0]
def put(u,a,fmt,*v): u.mem_write(a,struct.pack(fmt,*v))
digest=hashlib.sha256(ELF.read_bytes()).hexdigest()
assert digest==EXPECTED,digest
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM); u.mem_map(BASE,0x500000);u.mem_map(DATA,0x10000);u.mem_map(STACK,0x10000)
with ELF.open("rb") as f:
 for s in ELFFile(f).iter_segments():
  if s["p_type"]=="PT_LOAD" and s["p_filesz"]: u.mem_write(BASE+s["p_vaddr"],s.data())
# delta vector, output descriptor: {data,rows,cols}; column-major-independent exp matrix output in native row order.
delta=DATA+0x100; out=DATA+0x200; din=DATA+0x300; dout=DATA+0x320
put(u,delta,"3f",0.23,-0.17,0.31)
put(u,din,"QQQ",delta,3,1); put(u,dout,"QQQ",out,3,3)
u.reg_write(UC_ARM64_REG_SP,STACK+0xf000)
u.reg_write(UC_ARM64_REG_X0,DATA+0x500) # this/model
u.reg_write(UC_ARM64_REG_X1,din);u.reg_write(UC_ARM64_REG_X2,dout)
u.reg_write(UC_ARM64_REG_X30,RET);u.reg_write(UC_ARM64_REG_PC,BASE+0xfd9ac)
calls=[]
def hook(uc,addr,size,data):
 if addr==BASE+0x3fbbc0:
  calls.append((struct.unpack("<f",struct.pack("<I",uc.reg_read(UC_ARM64_REG_S0)&0xffffffff))[0], hex(uc.reg_read(UC_ARM64_REG_X0)), hex(uc.reg_read(UC_ARM64_REG_X1))))
  theta=struct.unpack("<f",struct.pack("<I",uc.reg_read(UC_ARM64_REG_S0)&0xffffffff))[0] # sincosf(float)
  x0=uc.reg_read(UC_ARM64_REG_X0);x1=uc.reg_read(UC_ARM64_REG_X1)
  put(uc,x0,"f",f32(math.sin(theta))); put(uc,x1,"f",f32(math.cos(theta)))
  uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_X30))
u.hook_add(UC_HOOK_CODE,hook)
u.emu_start(BASE+0xfd9ac,RET,count=10000)
vals=struct.unpack("<9f",u.mem_read(out,36))
assert len(calls)==1, f"expected one sincosf call, got {len(calls)}"
assert struct.unpack("<3f",u.mem_read(delta,12)) == (f32(0.23),f32(-0.17),f32(0.31)), "fd9ac modified input delta"
print("sha256",digest)
print("sincos_calls",calls)
print("delta",struct.unpack("<3f",u.mem_read(delta,12)))
print("matrix_storage_row_major_view",vals)
# Verify output against the Rodrigues formula using float32-rounded intermediate inputs.
v=struct.unpack("<3f",u.mem_read(delta,12)); v=(v[0],-v[1],-v[2]); theta=math.sqrt(sum(x*x for x in v)); a=[x/theta for x in v]
c=f32(math.cos(f32(theta))); s=f32(math.sin(f32(theta))); q=f32(1-c)
x,y,z=a
expected=(c+q*x*x,q*x*y+s*z,q*x*z-s*y,
          q*x*y-s*z,c+q*y*y,q*y*z+s*x,
          q*x*z+s*y,q*y*z-s*x,c+q*z*z)
error=max(abs(a-b) for a,b in zip(vals,expected))
print("storage_formula_abs_max",error)
assert error <= 1e-6, f"fd9ac Rodrigues mismatch: {error}"
