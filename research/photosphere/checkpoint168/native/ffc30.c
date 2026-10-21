/* Original audited ELF; research only. Raw ELF address 0xffc30; Ghidra base 0x100000; function 001ffc30 */

bool FUN_001ffc30(long *param_1,undefined8 param_2,long *param_3,undefined8 param_4,
                 undefined8 param_5,long *param_6)

{
  long *plVar1;
  undefined8 *puVar2;
  long lVar3;
  ulong uVar4;
  undefined8 *puVar5;
  int iVar6;
  undefined8 *puVar7;
  undefined4 *puVar8;
  ulong uVar9;
  ulong uVar10;
  undefined4 *puVar11;
  long lVar12;
  undefined8 *puVar13;
  ulong uVar14;
  undefined8 *puVar15;
  ulong uVar16;
  int iVar17;
  long lVar18;
  float fVar19;
  float fVar20;
  undefined8 uVar21;
  undefined8 uVar22;
  undefined8 uVar23;
  long *local_80;
  long *plStack_78;
  undefined1 auStack_68 [8];
  
  if (*param_1 == 0) {
    FUN_004b7378(&local_80,"cityblock/portable/panorama/optical_flow/global_flow_solver.cc",0x7b,
                 "motion_model_ != nullptr",0x18);
                    /* WARNING: Subroutine does not return */
    FUN_004b73e0(&local_80);
  }
  puVar2 = (undefined8 *)*param_3;
  lVar12 = param_3[1];
  lVar18 = param_3[2];
  if ((param_6[1] != lVar12) || (param_6[2] != lVar18)) {
    if ((lVar12 != 0) && (lVar18 != 0)) {
      lVar3 = 0;
      if (lVar18 != 0) {
        lVar3 = 0x7fffffffffffffff / lVar18;
      }
      if (lVar3 < lVar12) {
                    /* WARNING: Subroutine does not return */
        FUN_004f19f4(0xffffffffffffffff);
      }
    }
    FUN_001f5f00(param_6,lVar18 * lVar12,lVar12,lVar18);
    lVar12 = param_6[1];
    lVar18 = param_6[2];
  }
  uVar9 = lVar12 * lVar18;
  uVar10 = uVar9 + 3;
  if (-1 < (long)uVar9) {
    uVar10 = uVar9;
  }
  puVar7 = (undefined8 *)*param_6;
  uVar10 = uVar10 & 0xfffffffffffffffc;
  if (3 < (long)uVar9) {
    lVar12 = 0;
    puVar13 = puVar7;
    puVar15 = puVar2;
    do {
      uVar21 = *puVar15;
      lVar12 = lVar12 + 4;
      puVar13[1] = puVar15[1];
      *puVar13 = uVar21;
      puVar13 = puVar13 + 2;
      puVar15 = puVar15 + 2;
    } while (lVar12 < (long)uVar10);
  }
  uVar4 = (long)uVar9 % 4;
  if (uVar4 != 0 && (long)uVar4 < 0 == SBORROW8(uVar9,uVar10)) {
    if (7 < uVar4) {
      lVar12 = uVar10 * 4;
      if (((long)puVar2 + uVar9 * 4 <= (ulong)((long)puVar7 + lVar12)) ||
         ((long)puVar7 + uVar9 * 4 <= (ulong)((long)puVar2 + lVar12))) {
        uVar14 = uVar4 & 0xfffffffffffffff8;
        uVar10 = uVar10 + uVar14;
        puVar15 = (undefined8 *)((long)puVar7 + lVar12 + 0x10);
        puVar13 = (undefined8 *)((long)puVar2 + lVar12 + 0x10);
        uVar16 = uVar14;
        do {
          puVar5 = puVar13 + -1;
          uVar21 = puVar13[-2];
          uVar23 = puVar13[1];
          uVar22 = *puVar13;
          uVar16 = uVar16 - 8;
          puVar13 = puVar13 + 4;
          puVar15[-1] = *puVar5;
          puVar15[-2] = uVar21;
          puVar15[1] = uVar23;
          *puVar15 = uVar22;
          puVar15 = puVar15 + 4;
        } while (uVar16 != 0);
        if (uVar4 == uVar14) goto LAB_001ffd90;
      }
    }
    lVar12 = uVar9 - uVar10;
    puVar8 = (undefined4 *)((long)puVar7 + uVar10 * 4);
    puVar11 = (undefined4 *)((long)puVar2 + uVar10 * 4);
    do {
      lVar12 = lVar12 + -1;
      *puVar8 = *puVar11;
      puVar8 = puVar8 + 1;
      puVar11 = puVar11 + 1;
    } while (lVar12 != 0);
  }
LAB_001ffd90:
  iVar6 = *(int *)((long)param_1 + 0xc);
  if (iVar6 < 1) {
    iVar17 = 0;
  }
  else {
    iVar17 = 0;
    plVar1 = param_1 + 0x1e;
    do {
      (**(code **)(*(long *)*param_1 + 0x10))((long *)*param_1,param_6,param_2,param_1 + 3);
      uVar10 = FUN_001ffab0(param_1,param_4,param_1 + 3,param_5,param_2,param_1 + 0xc,param_1 + 6);
      if ((uVar10 & 1) == 0) {
        return false;
      }
      (**(code **)(*(long *)*param_1 + 0x18))
                ((long *)*param_1,param_1 + 0xc,param_1 + 6,param_1 + 0x18,param_1 + 0x1b);
      FUN_001fff14(param_1,param_1 + 0x18,param_1 + 0x1b,plVar1);
      (**(code **)(*(long *)*param_1 + 0x20))((long *)*param_1,plVar1,param_1 + 0x21);
      local_80 = param_1 + 0x21;
      plStack_78 = param_6;
      FUN_001fdf50(param_6,&local_80,auStack_68,0);
      fVar19 = (float)(**(code **)(*(long *)*param_1 + 0x28))((long *)*param_1,plVar1);
      fVar20 = (float)(**(code **)(*(long *)*param_1 + 0x30))();
      if ((fVar19 < fVar20) && ((int)param_1[2] < iVar17)) {
        iVar6 = *(int *)((long)param_1 + 0xc);
        break;
      }
      iVar6 = *(int *)((long)param_1 + 0xc);
      iVar17 = iVar17 + 1;
    } while (iVar17 < iVar6);
  }
  return iVar17 < iVar6;
}

