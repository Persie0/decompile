/* Original audited ELF; research only. Raw ELF address 0xf2fac; Ghidra base 0x100000; function 001f2fac */

void FUN_001f2fac(long param_1,float *param_2,undefined4 param_3,float *param_4)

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
  float local_a8;
  float fStack_a4;
  float local_a0;
  float fStack_9c;
  float local_98;
  float fStack_94;
  float local_90;
  float fStack_8c;
  float local_88;
  float fStack_84;
  float local_80;
  float local_78;
  float fStack_74;
  float local_70;
  float fStack_6c;
  float local_68;
  float fStack_64;
  float local_60;
  float fStack_5c;
  float local_58;
  
  fVar1 = (float)(**(code **)(**(long **)(param_1 + 8) + 0x38))();
  if ((double)fVar1 <= DAT_00161b40) {
    fVar4 = *param_2;
    fVar5 = param_2[1];
    fVar6 = param_2[2];
    fVar1 = SQRT(fVar4 * fVar4 + 0.0 + fVar5 * fVar5 + fVar6 * fVar6);
    sincosf(fVar1,&fStack_a4,&local_a8);
    local_78 = 1.0;
    if (fVar1 == 0.0) {
      fStack_74 = 0.0;
      local_70 = 0.0;
      fStack_6c = 0.0;
      fStack_64 = 0.0;
      local_60 = 0.0;
      fStack_5c = 0.0;
      local_68 = 1.0;
      local_58 = 1.0;
    }
    else {
      fVar1 = 1.0 / fVar1;
      fVar2 = 1.0 - local_a8;
      fVar4 = fVar4 * fVar1;
      fVar5 = fVar5 * fVar1;
      fVar6 = fVar6 * fVar1;
      fStack_74 = fVar2 * fVar4 * fVar5;
      local_70 = fVar2 * fVar4 * fVar6;
      fStack_64 = fVar2 * fVar5 * fVar6;
      local_78 = local_a8 + fVar2 * fVar4 * fVar4;
      local_68 = local_a8 + fVar2 * fVar5 * fVar5;
      local_58 = local_a8 + fVar2 * fVar6 * fVar6;
      fStack_6c = fStack_a4 * fVar6 + fStack_74;
      fStack_74 = fStack_74 - fStack_a4 * fVar6;
      local_60 = local_70 - fStack_a4 * fVar5;
      local_70 = fStack_a4 * fVar5 + local_70;
      fStack_5c = fStack_a4 * fVar4 + fStack_64;
      fStack_64 = fStack_64 - fStack_a4 * fVar4;
    }
    fVar8 = *(float *)(param_1 + 0x220);
    fVar9 = *(float *)(param_1 + 0x224);
    fVar1 = *(float *)(param_1 + 0x268);
    fVar7 = *(float *)(param_1 + 0x26c);
    fVar4 = *(float *)(param_1 + 0x22c);
    fVar10 = *(float *)(param_1 + 0x238);
    fVar11 = *(float *)(param_1 + 0x230);
    fVar12 = *(float *)(param_1 + 0x23c);
    fVar13 = *(float *)(param_1 + 0x278);
    fVar5 = *(float *)(param_1 + 0x228);
    fVar3 = *(float *)(param_1 + 0x274);
    fVar2 = *(float *)(param_1 + 0x234);
    fVar6 = *(float *)(param_1 + 0x240);
    fVar14 = *(float *)(param_1 + 0x270);
    fVar15 = *(float *)(param_1 + 0x27c);
    local_a0 = fVar8 * fVar1 + fVar9 * fVar7 + fVar5 * fVar14;
    fStack_9c = fVar4 * fVar1 + fVar11 * fVar7 + fVar2 * fVar14;
    local_98 = fVar10 * fVar1 + fVar12 * fVar7 + fVar6 * fVar14;
    fVar1 = *(float *)(param_1 + 0x280);
    fStack_94 = fVar8 * fVar3 + fVar9 * fVar13 + fVar5 * fVar15;
    fVar14 = *(float *)(param_1 + 0x284);
    fVar7 = *(float *)(param_1 + 0x288);
    local_90 = fVar4 * fVar3 + fVar11 * fVar13 + fVar2 * fVar15;
    fStack_8c = fVar10 * fVar3 + fVar12 * fVar13 + fVar6 * fVar15;
    local_88 = fVar8 * fVar1 + fVar9 * fVar14 + fVar5 * fVar7;
    fStack_84 = fVar4 * fVar1 + fVar11 * fVar14 + fVar2 * fVar7;
    local_80 = fVar10 * fVar1 + fVar12 * fVar14 + fVar6 * fVar7;
    FUN_001f2b44(param_1,&local_a0,&local_78,param_3,param_4);
    if (0.008 <= SQRT(*param_4 * *param_4 + 0.0 + param_4[1] * param_4[1] + param_4[2] * param_4[2])
       ) {
      return;
    }
  }
  param_4[0] = 0.0;
  param_4[1] = 0.0;
  param_4[2] = 0.0;
  return;
}

