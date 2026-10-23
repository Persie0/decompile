/* Original audited ELF; research only. Raw ELF address 0x10fc60; Ghidra base 0x100000; function 0020fc60 */

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

ulong FUN_0020fc60(long param_1,undefined8 *param_2)

{
  char cVar1;
  double dVar2;
  bool bVar3;
  int iVar4;
  float fVar5;
  float fVar6;
  undefined8 uStack_60;
  undefined8 uStack_58;
  undefined8 uStack_50;
  undefined8 uStack_48;
  undefined4 uStack_40;
  
  fVar5 = (float)func_0x004fbc20((*(float *)((long)param_2 + 0xc) * 0.0 +
                                 *(float *)(param_2 + 2) * 0.0) - *(float *)((long)param_2 + 0x14));
  dVar2 = _UNK_001618d0;
  if (40.0 < ABS((float)((double)fVar5 * _UNK_001618d0))) {
    return 0;
  }
  uStack_58 = param_2[1];
  uStack_60 = *param_2;
  uStack_48 = param_2[3];
  uStack_50 = param_2[2];
  uStack_40 = *(undefined4 *)(param_2 + 4);
  func_0x002107d4(&uStack_60);
  fVar6 = (float)func_0x004fbc30(((float)uStack_50 * 0.0 - uStack_58._4_4_) + uStack_50._4_4_ * 0.0,
                                 (uStack_60._4_4_ * 0.0 - (float)uStack_60) + (float)uStack_58 * 0.0
                                );
  cVar1 = *(char *)(param_1 + 8);
  fVar5 = (float)((double)fVar6 + _UNK_00161b48);
  if (0.0 <= fVar6) {
    fVar5 = fVar6;
  }
  fVar5 = (float)((double)fVar5 * dVar2);
  iVar4 = (**(code **)(**(long **)(param_1 + 0x38) + 0x50))();
  if (iVar4 == 0) {
    fVar6 = fVar5 + 360.0;
    if (0.0 <= fVar5) {
      fVar6 = fVar5;
    }
    if (ABS((float)*param_2 * 0.0 + (float)*(undefined8 *)((long)param_2 + 0xc) +
            (float)param_2[3] * 0.0) <=
        ABS((float)((ulong)*param_2 >> 0x20) * 0.0 +
            (float)((ulong)*(undefined8 *)((long)param_2 + 0xc) >> 0x20) +
            (float)((ulong)param_2[3] >> 0x20) * 0.0)) goto LAB_0020fddc;
  }
  else {
    fVar6 = fVar5 + 360.0;
    if (0.0 <= fVar5) {
      fVar6 = fVar5;
    }
    if (cVar1 == '\0') goto LAB_0020fddc;
  }
  fVar6 = fVar6 + 90.0;
  if (360.0 < fVar6) {
    fVar6 = fVar6 + -360.0;
  }
LAB_0020fddc:
  bVar3 = false;
  if ((20.0 < fVar6) && (bVar3 = false, !NAN(fVar6))) {
    bVar3 = fVar6 < 90.0;
  }
  if (!bVar3) {
    bVar3 = false;
    if ((200.0 < fVar6) && (bVar3 = false, !NAN(fVar6))) {
      bVar3 = fVar6 < 270.0;
    }
    if (!bVar3) {
      bVar3 = false;
      if ((90.0 < fVar6) && (bVar3 = false, !NAN(fVar6))) {
        bVar3 = fVar6 < 160.0;
      }
      if (!bVar3) {
        return (ulong)(270.0 < fVar6 && fVar6 < 340.0);
      }
      return 1;
    }
  }
  return 0xffffffff;
}

