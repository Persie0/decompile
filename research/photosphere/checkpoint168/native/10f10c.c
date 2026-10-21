/* Original audited ELF; research only. Raw ELF address 0x10f10c; Ghidra base 0x100000; function 0020f0fc */

void FUN_0020f0fc(long param_1,undefined4 param_2,ulong param_3,undefined4 param_4,
                 undefined8 param_5,undefined4 param_6,uint param_7,undefined8 param_8)

{
  undefined8 uVar1;
  undefined8 uVar2;
  undefined1 auStack_60 [16];
  
  uVar1 = (**(code **)(**(long **)(param_1 + 0x10) + 0x10))();
  switch(param_3 & 0xffffffff) {
  case 0:
    uVar2 = FUN_002109d8(0x3ecccccd,0x3ea66666,0x3ecccccd,*(undefined8 *)(param_1 + 0x10));
    break;
  case 1:
    uVar2 = FUN_00210b60(0x3f266666,*(undefined8 *)(param_1 + 0x10));
    break;
  case 2:
    uVar2 = FUN_00210c24(0x3f266666,*(undefined8 *)(param_1 + 0x10));
    break;
  case 3:
    uVar2 = FUN_00210ce8(*(undefined4 *)(param_1 + 0x18),*(undefined8 *)(param_1 + 0x10));
    break;
  case 4:
    uVar2 = FUN_00210dac(0x3ecccccd,0x3ea66666,0x3ecccccd,*(undefined8 *)(param_1 + 0x10));
    break;
  case 5:
    uVar2 = FUN_00210ab4();
    break;
  default:
    FUN_004b7370(auStack_60,"cityblock/portable/panorama/capture/session_manager.cc",0x6e);
    FUN_001ed9c8(auStack_60,"This session type is not supported.");
                    /* WARNING: Subroutine does not return */
    FUN_004b73e0(auStack_60);
  }
  FUN_0020f310(param_2,param_3,param_4,param_6,uVar1,uVar2,param_7 & 1,param_5,param_8);
  return;
}

