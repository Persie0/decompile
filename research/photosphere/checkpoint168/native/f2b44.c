/* Original audited ELF; research only. Raw ELF address 0xf2b44; Ghidra base 0x100000; function 001f2b44 */

void FUN_001f2b44(long param_1,undefined8 param_2,undefined8 *param_3,int param_4,
                 undefined8 *param_5)

{
  float fVar1;
  float fVar2;
  float fVar3;
  float fVar4;
  float fVar5;
  float fVar6;
  float fVar7;
  float fVar8;
  float fVar9;
  float fVar10;
  float fVar11;
  float fVar12;
  float fVar13;
  float fVar14;
  float fVar15;
  float fVar16;
  float fVar17;
  float local_88;
  float fStack_84;
  float local_80;
  float local_7c;
  undefined8 local_78;
  float local_70;
  undefined8 local_6c;
  float local_64;
  undefined8 local_60;
  float local_58;
  
  local_70 = 0.0;
  local_78 = 0;
  FUN_001f2e54(param_2,&local_78);
  fVar6 = local_70;
  fVar11 = *(float *)(param_1 + 0x28c);
  fVar9 = (float)local_78;
  fVar10 = local_78._4_4_;
  fVar8 = SQRT(fVar11 * fVar11 + 0.0);
  sincosf(fVar8,&local_7c,&local_80);
  fVar5 = 0.0;
  fVar3 = 0.0;
  fVar12 = 0.0;
  fVar1 = 0.0;
  fVar7 = 1.0;
  fVar2 = 1.0;
  if (fVar8 != 0.0) {
    fVar4 = (1.0 / fVar8) * 0.0;
    fVar1 = (1.0 / fVar8) * -fVar11;
    fVar2 = 1.0 - local_80;
    fVar12 = fVar2 * fVar4 * fVar4;
    fVar3 = fVar2 * fVar4 * fVar1;
    fVar7 = local_80 + fVar12;
    fVar2 = local_80 + fVar2 * fVar1 * fVar1;
    fVar5 = local_7c * fVar1 + fVar12;
    fVar12 = fVar12 - local_7c * fVar1;
    fVar1 = fVar3 - local_7c * fVar4;
    fVar3 = local_7c * fVar4 + fVar3;
  }
  fVar12 = fVar6 * fVar3 + fVar10 * fVar12 + fVar9 * fVar7;
  fVar5 = fVar9 * fVar5 + fVar10 * fVar7 + fVar6 * fVar1;
  fVar10 = fVar10 * fVar3 + fVar9 * fVar1 + fVar6 * fVar2;
  fVar9 = SQRT(fVar10 * fVar10 + fVar5 * fVar5 + fVar12 * fVar12 + 0.0);
  sincosf(fVar9,&fStack_84,&local_88);
  if (fVar9 == 0.0) {
    fVar9 = 0.0;
    fVar3 = 0.0;
    fVar2 = 0.0;
    fVar1 = 0.0;
    fVar10 = 0.0;
    fVar6 = 1.0;
    local_88 = 1.0;
    fVar7 = 0.0;
    fVar8 = 1.0;
  }
  else {
    fVar9 = 1.0 / fVar9;
    fVar3 = 1.0 - local_88;
    fVar12 = fVar12 * fVar9;
    fVar5 = fVar5 * fVar9;
    fVar10 = fVar10 * fVar9;
    fVar7 = fVar3 * fVar12 * fVar5;
    fVar9 = fVar3 * fVar12 * fVar10;
    fVar2 = fVar3 * fVar5 * fVar10;
    fVar8 = local_88 + fVar3 * fVar12 * fVar12;
    fVar6 = local_88 + fVar3 * fVar5 * fVar5;
    local_88 = local_88 + fVar3 * fVar10 * fVar10;
    fVar3 = fStack_84 * fVar10 + fVar7;
    fVar7 = fVar7 - fStack_84 * fVar10;
    fVar1 = fVar9 - fStack_84 * fVar5;
    fVar9 = fStack_84 * fVar5 + fVar9;
    fVar10 = fStack_84 * fVar12 + fVar2;
    fVar2 = fVar2 - fStack_84 * fVar12;
  }
  fVar13 = *(float *)(param_3 + 1);
  fVar14 = *(float *)((long)param_3 + 0x14);
  fVar5 = (float)*param_3;
  fVar12 = (float)((ulong)*param_3 >> 0x20);
  fVar11 = (float)*(undefined8 *)((long)param_3 + 0xc);
  fVar4 = (float)((ulong)*(undefined8 *)((long)param_3 + 0xc) >> 0x20);
  fVar17 = *(float *)(param_3 + 4);
  fVar15 = (float)param_3[3];
  fVar16 = (float)((ulong)param_3[3] >> 0x20);
  local_70 = fVar8 * fVar13 + fVar3 * fVar14 + fVar1 * fVar17;
  local_6c = CONCAT44(fVar12 * fVar7 + fVar4 * fVar6 + fVar16 * fVar10,
                      fVar5 * fVar7 + fVar11 * fVar6 + fVar15 * fVar10);
  local_78 = CONCAT44(fVar12 * fVar8 + fVar4 * fVar3 + fVar16 * fVar1,
                      fVar5 * fVar8 + fVar11 * fVar3 + fVar15 * fVar1);
  local_64 = fVar7 * fVar13 + fVar6 * fVar14 + fVar10 * fVar17;
  local_60 = CONCAT44(fVar12 * fVar9 + fVar4 * fVar2 + fVar16 * local_88,
                      fVar5 * fVar9 + fVar11 * fVar2 + fVar15 * local_88);
  local_58 = fVar9 * fVar13 + fVar2 * fVar14 + local_88 * fVar17;
  FUN_001f2e54(&local_78,param_5);
  fVar9 = 1.0 / ((float)param_4 / 1000.0);
  *param_5 = CONCAT44((float)((ulong)*param_5 >> 0x20) * fVar9,(float)*param_5 * fVar9);
  *(float *)(param_5 + 1) = fVar9 * *(float *)(param_5 + 1);
  return;
}

