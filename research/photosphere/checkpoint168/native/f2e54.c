/* Original audited ELF; research only. Raw ELF address 0xf2e54; Ghidra base 0x100000; function 001f2e54 */

void FUN_001f2e54(float *param_1,float *param_2)

{
  float fVar1;
  float fVar2;
  float fVar3;
  float fVar4;
  float fVar5;
  float fVar6;
  
  param_2[0] = 0.0;
  param_2[1] = 0.0;
  param_2[2] = 0.0;
  fVar3 = 0.0;
  fVar6 = *param_1;
  fVar5 = param_1[4];
  fVar4 = param_1[8];
  fVar2 = (fVar6 + fVar5 + fVar4 + -1.0) * 0.5;
  if (fVar2 <= 1.0) {
    if (-1.0 <= fVar2) {
      fVar3 = acosf(fVar2);
    }
    else {
      fVar3 = -3.1415927;
    }
  }
  fVar1 = sinf(fVar3);
  if (DAT_00161a78 <= (double)fVar1) {
    fVar3 = fVar3 / (fVar1 + fVar1);
    fVar2 = fVar3 * (param_1[3] - param_1[1]);
    *(ulong *)param_2 =
         CONCAT44((param_1[2] - (float)((ulong)*(undefined8 *)(param_1 + 5) >> 0x20)) * fVar3,
                  ((float)*(undefined8 *)(param_1 + 7) - (float)*(undefined8 *)(param_1 + 5)) *
                  fVar3);
  }
  else {
    if (0.0 < fVar2) {
      return;
    }
    fVar3 = SQRT((fVar5 + 1.0) * 0.5);
    *param_2 = SQRT((fVar6 + 1.0) * 0.5);
    param_2[1] = fVar3;
    fVar2 = SQRT((fVar4 + 1.0) * 0.5);
    param_2[2] = fVar2;
    if (param_1[1] < 0.0) {
      param_2[1] = -fVar3;
    }
    if (0.0 <= param_1[2]) {
      return;
    }
    fVar2 = -fVar2;
  }
  param_2[2] = fVar2;
  return;
}

