/* Original audited ELF; research only. Raw ELF address 0x1158fc; Ghidra base 0x100000; function 002158fc */

void FUN_002158fc(undefined8 param_1,undefined1 param_2 [16],float param_3,long param_4,
                 undefined8 *param_5)

{
  int iVar1;
  int iVar2;
  float fVar3;
  float fVar4;
  float fVar5;
  
  iVar1 = (**(code **)(**(long **)(param_4 + 8) + 0x18))();
  iVar2 = (**(code **)(**(long **)(param_4 + 8) + 0x20))();
  fVar3 = (float)(**(code **)(**(long **)(param_4 + 8) + 0x28))();
  if (iVar1 < 0) {
    iVar1 = iVar1 + 1;
  }
  fVar3 = atanf((float)(iVar1 >> 1) / fVar3);
  if (iVar2 < 0) {
    iVar2 = iVar2 + 1;
  }
  fVar3 = fVar3 + fVar3;
  fVar4 = atanf((float)(iVar2 >> 1) / param_3);
  fVar5 = fVar4 + fVar4;
  if (ABS((float)((ulong)*param_5 >> 0x20) * 0.0 +
          (float)((ulong)*(undefined8 *)((long)param_5 + 0xc) >> 0x20) +
          (float)((ulong)param_5[3] >> 0x20) * 0.0) <
      ABS((float)*param_5 * 0.0 + (float)*(undefined8 *)((long)param_5 + 0xc) +
          (float)param_5[3] * 0.0)) {
    fVar5 = fVar3;
    fVar3 = fVar4 + fVar4;
  }
  FUN_002159fc(param_1,fVar5,fVar3,param_4,param_5);
  return;
}

