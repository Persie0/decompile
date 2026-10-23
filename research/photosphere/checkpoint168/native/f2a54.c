/* Original audited ELF; research only. Raw ELF address 0xf2a54; Ghidra base 0x100000; function 001f2a54 */

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_001f2a54(float param_1,long param_2,undefined8 param_3)

{
  undefined8 uVar1;
  double dVar2;
  undefined8 uVar3;
  undefined8 uVar4;
  undefined8 uStack_60;
  undefined8 uStack_58;
  undefined8 local_50;
  undefined8 uStack_48;
  undefined4 local_40;
  
  FUN_001f3834(param_2 + 0x10);
  uVar4 = _UNK_00162248;
  uVar3 = _DAT_00162240;
  uStack_58 = _UNK_00162248;
  uStack_60 = _DAT_00162240;
  uStack_48 = _UNK_00162248;
  local_50 = _DAT_00162240;
  local_40 = 0x3f800000;
  FUN_001f3d64(param_2 + 0x10,param_3,&uStack_60);
  dVar2 = DAT_00161ae0;
  uVar1 = DAT_00161a30;
  *(undefined8 *)(param_2 + 0x228) = uVar4;
  *(undefined8 *)(param_2 + 0x220) = uVar3;
  *(undefined8 *)(param_2 + 0x238) = uVar4;
  *(undefined8 *)(param_2 + 0x230) = uVar3;
  uVar4 = _UNK_00162558;
  uVar3 = _DAT_00162550;
  *(undefined8 *)(param_2 + 0x260) = uVar1;
  uVar1 = _DAT_00161cf0;
  *(undefined8 *)(param_2 + 0x248) = _UNK_00161cf8;
  *(undefined8 *)(param_2 + 0x240) = uVar1;
  *(undefined8 *)(param_2 + 600) = uVar4;
  *(undefined8 *)(param_2 + 0x250) = uVar3;
  *(float *)(param_2 + 0x28c) = (float)((double)param_1 * dVar2);
  return;
}

