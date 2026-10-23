/* Original audited ELF; research only. Raw ELF address 0x1159fc; Ghidra base 0x100000; function 002159fc */

void FUN_002159fc(undefined8 *param_1,float param_2,undefined4 param_3,long param_4,long param_5)

{
  ulong uVar1;
  int *piVar2;
  undefined8 uVar3;
  int iVar4;
  ulong uVar5;
  ulong uVar6;
  undefined8 *puVar7;
  void *pvVar8;
  size_t sVar9;
  long lVar10;
  int iVar11;
  float fVar12;
  double dVar13;
  float fVar14;
  float fVar15;
  float fVar16;
  float fVar17;
  float fVar18;
  float fVar19;
  float fVar20;
  float local_108;
  float fStack_104;
  undefined8 local_100;
  undefined8 uStack_f8;
  undefined8 uStack_f0;
  undefined8 uStack_e8;
  undefined4 local_e0;
  void *local_d8;
  void *local_d0;
  undefined8 local_c8;
  undefined4 local_c0;
  undefined8 local_b0;
  undefined8 uStack_a8;
  
  fVar12 = *(float *)(param_5 + 0x14);
  *param_1 = 0;
  param_1[1] = 0;
  param_1[2] = 0;
  fVar12 = asinf(fVar12);
  if (*(int *)(param_4 + 0x14) == 1) {
    iVar4 = (int)(DAT_00161b48 / (double)((1.0 - *(float *)(param_4 + 0x10)) * param_2));
    if (iVar4 < 1) {
      uVar3 = FUN_004b57fc((long)iVar4,0,"num_targets > 0");
      FUN_001f27d8(&local_b0,uVar3);
      FUN_004b7378(&local_100,"cityblock/portable/panorama/capture/target_generator.cc",0xf8,
                   local_b0,uStack_a8);
      FUN_001ed9c8(&local_100,"There must be more than one target in a column.");
                    /* WARNING: Subroutine does not return */
      FUN_004b73e0(&local_100);
    }
    iVar11 = 0;
    dVar13 = DAT_00161b48 / (double)iVar4;
    do {
      fVar18 = fVar12 + (float)dVar13 * (float)iVar11;
      fVar17 = SQRT(fVar18 * fVar18 + 0.0);
      sincosf(fVar17,&fStack_104,&local_108);
      fVar14 = 1.0;
      if (fVar17 == 0.0) {
        fVar19 = 0.0;
        fVar15 = 0.0;
        fVar16 = 0.0;
        fVar17 = 0.0;
        fVar20 = 1.0;
      }
      else {
        fVar14 = 1.0 - local_108;
        fVar18 = fVar18 * (1.0 / fVar17);
        fVar17 = (1.0 / fVar17) * 0.0;
        fVar16 = fVar14 * fVar17 * fVar17;
        fVar15 = fVar14 * fVar18 * fVar17;
        fVar14 = local_108 + fVar14 * fVar18 * fVar18;
        fVar20 = local_108 + fVar16;
        fVar19 = fStack_104 * fVar17 + fVar15;
        fVar15 = fVar15 - fStack_104 * fVar17;
        fVar17 = fStack_104 * fVar18 + fVar16;
        fVar16 = fVar16 - fStack_104 * fVar18;
      }
      puVar7 = (undefined8 *)param_1[1];
      local_e0 = 0;
      local_d0 = (void *)0x0;
      local_c8 = 0;
      local_d8 = (void *)0x0;
      local_c0 = 0;
      uStack_f8 = 0;
      local_100 = 0;
      uStack_e8 = 0;
      uStack_f0 = 0;
      if (puVar7 < (undefined8 *)param_1[2]) {
        *(undefined4 *)(puVar7 + 4) = 0;
        puVar7[1] = 0;
        *puVar7 = 0;
        puVar7[3] = 0;
        puVar7[2] = 0;
        puVar7[6] = 0;
        puVar7[7] = 0;
        puVar7[5] = 0;
        puVar7[5] = 0;
        puVar7[6] = 0;
        puVar7[7] = 0;
        *(undefined4 *)(puVar7 + 8) = 0;
        param_1[1] = puVar7 + 9;
      }
      else {
        FUN_0021105c(param_1,&local_100);
        if (local_d8 != (void *)0x0) {
          local_d0 = local_d8;
          free(local_d8);
        }
      }
      lVar10 = param_1[1];
      puVar7 = (undefined8 *)(lVar10 + -0x20);
      *(float *)(lVar10 + -0x48) = fVar14;
      *(float *)(lVar10 + -0x44) = fVar15;
      *(float *)(lVar10 + -0x40) = fVar19;
      *(float *)(lVar10 + -0x3c) = fVar19;
      *(float *)(lVar10 + -0x38) = fVar20;
      *(float *)(lVar10 + -0x34) = fVar16;
      *(float *)(lVar10 + -0x30) = fVar15;
      *(float *)(lVar10 + -0x2c) = fVar17;
      *(float *)(lVar10 + -0x28) = fVar20;
      if (iVar11 == 0) {
        piVar2 = *(int **)(lVar10 + -0x18);
        if (*(int **)(lVar10 + -0x10) <= piVar2) {
          pvVar8 = (void *)*puVar7;
          sVar9 = (long)piVar2 - (long)pvVar8;
          uVar1 = ((long)sVar9 >> 2) + 1;
          if (uVar1 >> 0x3e != 0) goto LAB_00215f54;
          uVar5 = (long)*(int **)(lVar10 + -0x10) - (long)pvVar8;
          uVar6 = (long)uVar5 >> 1;
          if (uVar1 <= uVar6) {
            uVar1 = uVar6;
          }
          if (0x7ffffffffffffffb < uVar5) {
            uVar1 = 0x3fffffffffffffff;
          }
          if (uVar1 != 0) {
            if (uVar1 >> 0x3e == 0) {
                    /* WARNING: Subroutine does not return */
              FUN_004f19f4(uVar1 << 2);
            }
                    /* WARNING: Subroutine does not return */
            abort();
          }
          piVar2 = (int *)(((long)sVar9 >> 2) << 2);
          *piVar2 = iVar4 + -1;
          if (0 < (long)sVar9) {
            memcpy((void *)0x0,pvVar8,sVar9);
          }
          goto LAB_00215dac;
        }
        *piVar2 = iVar4 + -1;
        *(int **)(lVar10 + -0x18) = piVar2 + 1;
      }
      else {
        piVar2 = *(int **)(lVar10 + -0x18);
        if (piVar2 < *(int **)(lVar10 + -0x10)) {
          *piVar2 = iVar11 + -1;
          *(int **)(lVar10 + -0x18) = piVar2 + 1;
        }
        else {
          pvVar8 = (void *)*puVar7;
          sVar9 = (long)piVar2 - (long)pvVar8;
          uVar1 = ((long)sVar9 >> 2) + 1;
          if (uVar1 >> 0x3e != 0) {
                    /* WARNING: Subroutine does not return */
            FUN_004f40fc(puVar7);
          }
          uVar5 = (long)*(int **)(lVar10 + -0x10) - (long)pvVar8;
          uVar6 = (long)uVar5 >> 1;
          if (uVar1 <= uVar6) {
            uVar1 = uVar6;
          }
          if (0x7ffffffffffffffb < uVar5) {
            uVar1 = 0x3fffffffffffffff;
          }
          if (uVar1 != 0) {
            if (uVar1 >> 0x3e == 0) {
                    /* WARNING: Subroutine does not return */
              FUN_004f19f4(uVar1 << 2);
            }
                    /* WARNING: Subroutine does not return */
            abort();
          }
          piVar2 = (int *)(((long)sVar9 >> 2) << 2);
          *piVar2 = iVar11 + -1;
          if (0 < (long)sVar9) {
            memcpy((void *)0x0,pvVar8,sVar9);
          }
LAB_00215dac:
          *(undefined8 *)(lVar10 + -0x20) = 0;
          *(int **)(lVar10 + -0x18) = piVar2 + 1;
          *(undefined8 *)(lVar10 + -0x10) = 0;
          if (pvVar8 != (void *)0x0) {
            free(pvVar8);
          }
        }
      }
      if (iVar11 - iVar4 == -1) {
        piVar2 = *(int **)(lVar10 + -0x18);
        if (piVar2 < *(int **)(lVar10 + -0x10)) {
          *piVar2 = 0;
          goto LAB_00215b00;
        }
        pvVar8 = (void *)*puVar7;
        sVar9 = (long)piVar2 - (long)pvVar8;
        uVar1 = ((long)sVar9 >> 2) + 1;
        if (uVar1 >> 0x3e != 0) goto LAB_00215f54;
        uVar5 = (long)*(int **)(lVar10 + -0x10) - (long)pvVar8;
        uVar6 = (long)uVar5 >> 1;
        if (uVar1 <= uVar6) {
          uVar1 = uVar6;
        }
        if (0x7ffffffffffffffb < uVar5) {
          uVar1 = 0x3fffffffffffffff;
        }
        if (uVar1 != 0) {
          if (uVar1 >> 0x3e == 0) {
                    /* WARNING: Subroutine does not return */
            FUN_004f19f4(uVar1 << 2);
          }
                    /* WARNING: Subroutine does not return */
          abort();
        }
        piVar2 = (int *)(((long)sVar9 >> 2) << 2);
        *piVar2 = 0;
        if (0 < (long)sVar9) {
          memcpy((void *)0x0,pvVar8,sVar9);
        }
LAB_00215eec:
        *(undefined8 *)(lVar10 + -0x20) = 0;
        *(int **)(lVar10 + -0x18) = piVar2 + 1;
        *(undefined8 *)(lVar10 + -0x10) = 0;
        if (pvVar8 != (void *)0x0) {
          free(pvVar8);
        }
      }
      else {
        piVar2 = *(int **)(lVar10 + -0x18);
        if (*(int **)(lVar10 + -0x10) <= piVar2) {
          pvVar8 = (void *)*puVar7;
          sVar9 = (long)piVar2 - (long)pvVar8;
          uVar1 = ((long)sVar9 >> 2) + 1;
          if (uVar1 >> 0x3e != 0) {
LAB_00215f54:
                    /* WARNING: Subroutine does not return */
            FUN_004f40fc(puVar7);
          }
          uVar5 = (long)*(int **)(lVar10 + -0x10) - (long)pvVar8;
          uVar6 = (long)uVar5 >> 1;
          if (uVar1 <= uVar6) {
            uVar1 = uVar6;
          }
          if (0x7ffffffffffffffb < uVar5) {
            uVar1 = 0x3fffffffffffffff;
          }
          if (uVar1 != 0) {
            if (uVar1 >> 0x3e == 0) {
                    /* WARNING: Subroutine does not return */
              FUN_004f19f4(uVar1 << 2);
            }
                    /* WARNING: Subroutine does not return */
            abort();
          }
          piVar2 = (int *)(((long)sVar9 >> 2) << 2);
          *piVar2 = iVar11 + 1;
          if (0 < (long)sVar9) {
            memcpy((void *)0x0,pvVar8,sVar9);
          }
          goto LAB_00215eec;
        }
        *piVar2 = iVar11 + 1;
LAB_00215b00:
        *(int **)(lVar10 + -0x18) = piVar2 + 1;
      }
      iVar11 = iVar11 + 1;
    } while (iVar11 != iVar4);
  }
  else if (*(int *)(param_4 + 0x14) == 0) {
    FUN_002147c4(fVar12,param_2,param_3,*(undefined4 *)(param_4 + 0x10),param_1);
  }
  return;
}

