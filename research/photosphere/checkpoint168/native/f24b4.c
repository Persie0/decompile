/* Original audited ELF; research only. Raw ELF address 0xf24b4; Ghidra base 0x100000; function 001f24b4 */

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_001f24b4(long param_1,undefined8 param_2,undefined4 param_3,undefined4 param_4,
                 ulong param_5)

{
  ulong uVar1;
  int iVar2;
  int iVar3;
  ulong uVar4;
  undefined8 local_90;
  undefined8 uStack_88;
  undefined8 uStack_80;
  undefined8 uStack_78;
  undefined4 local_70;
  undefined1 auStack_68 [56];
  
  if ((param_5 & 1) != 0) {
    FUN_004a779c(param_2,param_3,param_4,
                 *(undefined8 *)(*(long *)(param_1 + 8) + (long)*(int *)(param_1 + 0x20) * 8));
    *(undefined1 *)(param_1 + 0x2e4) = 0;
    iVar2 = *(int *)(param_1 + 0x20);
    uVar1 = (long)iVar2 + 1;
    uVar4 = *(long *)(param_1 + 0x10) - *(long *)(param_1 + 8) >> 3;
    iVar3 = 0;
    if (uVar4 != 0) {
      iVar3 = (int)(uVar1 / uVar4);
    }
    *(int *)(param_1 + 0x20) = (int)uVar1 - iVar3 * (int)uVar4;
    *(int *)(param_1 + 0x24) = iVar2;
  }
  FUN_001f27f8(auStack_68,param_2,param_3,param_4,param_3);
  if (*(char *)(param_1 + 0x28) == '\0') {
    if (*(char *)(param_1 + 0x29) != '\0') {
      FUN_001f2af8(param_1 + 0x30,auStack_68);
    }
  }
  else {
    uStack_88 = _UNK_00162248;
    local_90 = _DAT_00162240;
    uStack_78 = _UNK_00162248;
    uStack_80 = _DAT_00162240;
    local_70 = 0x3f800000;
    FUN_001f2a54(*(undefined4 *)(param_1 + 0x2c),param_1 + 0x30,auStack_68,&local_90);
    *(undefined2 *)(param_1 + 0x28) = 0x100;
  }
  return;
}

