/* Original audited ELF; research only. Raw ELF address 0x10f6c8; Ghidra base 0x100000; function 0020f6c8 */

/* WARNING: Possible PIC construction at 0x0020f804: Changing call to branch */
/* WARNING: Possible PIC construction at 0x0020f8ec: Changing call to branch */
/* WARNING: Removing unreachable block (ram,0x0020f808) */
/* WARNING: Removing unreachable block (ram,0x0020f8f0) */
/* WARNING: Removing unreachable block (ram,0x004ba974) */
/* WARNING: Removing unreachable block (ram,0x004ba998) */
/* WARNING: Removing unreachable block (ram,0x004ba50c) */
/* WARNING: Removing unreachable block (ram,0x004ba518) */
/* WARNING: Removing unreachable block (ram,0x004bac8c) */
/* WARNING: Removing unreachable block (ram,0x004baac8) */
/* WARNING: Removing unreachable block (ram,0x004bab30) */
/* WARNING: Removing unreachable block (ram,0x004bad58) */
/* WARNING: Removing unreachable block (ram,0x004bab4c) */

void FUN_0020f6c8(ulong param_1,long param_2,undefined8 *param_3)

{
  long *plVar1;
  long *plVar2;
  undefined1 *puVar3;
  int iVar4;
  uint uVar5;
  undefined4 uVar6;
  long *plVar7;
  ulong *puVar8;
  long lVar9;
  ulong uVar10;
  long *plVar11;
  long lVar12;
  ulong *puVar13;
  ulong uVar14;
  undefined *puVar15;
  long lVar16;
  undefined8 *puVar17;
  long lVar18;
  long lVar19;
  ulong *unaff_x19;
  long *plVar20;
  ulong *unaff_x20;
  ulong uVar21;
  undefined8 *unaff_x21;
  long lVar22;
  ulong unaff_x22;
  undefined8 uVar23;
  undefined8 unaff_x23;
  long *plVar24;
  undefined8 unaff_x24;
  undefined8 unaff_x25;
  undefined8 unaff_x26;
  long *plVar25;
  bool bVar26;
  undefined8 unaff_x27;
  undefined8 *puVar27;
  undefined8 unaff_x28;
  undefined8 unaff_x29;
  undefined8 unaff_x30;
  undefined1 auStack_b0 [16];
  undefined8 uStack_a0;
  ulong uStack_90;
  undefined8 *puStack_88;
  ulong *puStack_80;
  ulong *puStack_78;
  undefined1 auStack_70 [16];
  undefined8 uStack_60;
  long lStack_50;
  ulong *puStack_48;
  undefined1 auStack_40 [16];
  
  puVar13 = (ulong *)(param_2 + 0x30);
  func_0x004b9e60(puVar13);
  if (*(long **)(param_2 + 0x38) == (long *)0x0) {
    func_0x004b7378(auStack_40,&UNK_001508f7,0x38,&UNK_00158528,0x13);
    unaff_x19 = (ulong *)func_0x004b73e0(auStack_40);
    puVar3 = auStack_70;
    uStack_60 = 0x20f7dc;
    unaff_x20 = unaff_x19 + 6;
    lStack_50 = param_2;
    puStack_48 = puVar13;
    func_0x004b9e60(unaff_x20);
    if (unaff_x19[7] == 0) {
      func_0x004b7378(auStack_70,&UNK_001508f7,0x4c,&UNK_00158528,0x13);
      puVar8 = (ulong *)func_0x004b73e0(auStack_70);
      puVar3 = auStack_b0;
      uStack_a0 = 0x20f84c;
      puVar13 = puVar8 + 6;
      uStack_90 = param_1;
      puStack_88 = param_3;
      puStack_80 = unaff_x20;
      puStack_78 = unaff_x19;
      func_0x004b9e60(puVar13);
      if ((long *)puVar8[7] == (long *)0x0) {
        func_0x004b7378(auStack_b0,&UNK_001508f7,0x53,&UNK_00158528,0x13);
        lVar9 = func_0x004b73e0(auStack_b0);
                    /* WARNING: Could not recover jumptable at 0x0020f964. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        (**(code **)(**(long **)(lVar9 + 0x38) + 0x60))();
        return;
      }
      uVar5 = (**(code **)(*(long *)puVar8[7] + 0x50))();
      param_1 = (ulong)uVar5;
      uVar21 = (**(code **)(*(long *)puVar8[7] + 0x20))();
      param_3 = (undefined8 *)(uVar21 & 0xffffffff);
      unaff_x20 = puVar8;
      if ((uVar21 & 1) != 0) {
        if (((uVar5 == 1) && (iVar4 = (**(code **)(*(long *)puVar8[7] + 0x70))(), iVar4 != 0)) &&
           (iVar4 = (**(code **)(*(long *)puVar8[7] + 0x70))(), iVar4 != 4)) {
          (**(code **)(*(long *)puVar8[8] + 0x10))();
          unaff_x20 = puVar8 + 10;
          func_0x001f1728(puVar8 + 9,*unaff_x20);
          puVar8[9] = (ulong)unaff_x20;
          puVar8[10] = 0;
          puVar8[0xb] = 0;
        }
        else {
          (**(code **)(*(long *)puVar8[8] + 0x50))();
          func_0x00210310(puVar8);
        }
      }
      unaff_x30 = 0x20f8f0;
      unaff_x19 = puVar13;
    }
    else {
      unaff_x30 = 0x20f808;
      puVar13 = unaff_x20;
    }
  }
  else {
    iVar4 = (**(code **)(**(long **)(param_2 + 0x38) + 0x50))();
    plVar7 = (long *)(**(code **)(**(long **)(param_2 + 0x38) + 0x80))();
    (**(code **)(*plVar7 + 0x40))(param_1,plVar7,iVar4);
    (**(code **)(**(long **)(param_2 + 0x38) + 0x10))(*(long **)(param_2 + 0x38),param_1,param_3);
    if (iVar4 == 0) {
      *(byte *)(param_2 + 8) =
           -(ABS((float)((ulong)*param_3 >> 0x20) * 0.0 +
                 (float)((ulong)*(undefined8 *)((long)param_3 + 0xc) >> 0x20) +
                 (float)((ulong)param_3[3] >> 0x20) * 0.0) <
            ABS((float)*param_3 * 0.0 + (float)*(undefined8 *)((long)param_3 + 0xc) +
                (float)param_3[3] * 0.0)) & 1;
    }
    (**(code **)(**(long **)(param_2 + 0x40) + 0x48))(*(long **)(param_2 + 0x40),param_3);
    func_0x00210310(param_2);
    puVar3 = (undefined1 *)register0x00000008;
    param_3 = unaff_x21;
    param_1 = unaff_x22;
  }
  *(undefined8 *)(puVar3 + -0x20) = unaff_x30;
  *(ulong **)(puVar3 + -0x10) = unaff_x20;
  *(ulong **)(puVar3 + -8) = unaff_x19;
  uVar21 = *puVar13;
  if ((((uVar21 ^ 0xc) & 0x18) < ((uVar21 ^ 0xc) & 6)) &&
     (uVar14 = func_0x004f7800(uVar21,uVar21 & 0xffffffffffffffd7,puVar13), uVar14 == uVar21)) {
    return;
  }
  *(undefined8 *)(puVar3 + -0x60) = unaff_x29;
  *(undefined8 *)(puVar3 + -0x58) = *(undefined8 *)(puVar3 + -0x20);
  *(undefined8 *)(puVar3 + -0x50) = unaff_x28;
  *(undefined8 *)(puVar3 + -0x48) = unaff_x27;
  *(undefined8 *)(puVar3 + -0x40) = unaff_x26;
  *(undefined8 *)(puVar3 + -0x38) = unaff_x25;
  *(undefined8 *)(puVar3 + -0x30) = unaff_x24;
  *(undefined8 *)(puVar3 + -0x28) = unaff_x23;
  *(ulong *)(puVar3 + -0x20) = param_1;
  *(undefined8 **)(puVar3 + -0x18) = param_3;
  *(undefined8 *)(puVar3 + -0x10) = *(undefined8 *)(puVar3 + -0x10);
  *(undefined8 *)(puVar3 + -8) = *(undefined8 *)(puVar3 + -8);
  lVar22 = 0;
  lVar9 = func_0x004cde48();
  if (lVar9 != 0) {
    *(int *)(lVar9 + 0x4c) = *(int *)(lVar9 + 0x4c) + 1;
  }
  uVar21 = *puVar13;
  func_0x004ba434(puVar13);
  func_0x004bb514(uVar21,&UNK_0014dc23);
  if (((uint)uVar21 >> 4 & 1) != 0) {
    uVar6 = 8;
    if ((uVar21 & 8) == 0) {
      uVar6 = 9;
    }
    func_0x004bb2e0(puVar13,uVar6);
  }
  *(undefined8 *)(puVar3 + -0x68) = 1;
  uVar23 = 0;
  plVar25 = (long *)0x0;
  uVar6 = 0;
  *(undefined8 *)(puVar3 + -0x70) = 0;
  *(undefined8 *)(puVar3 + -0x80) = 0;
  plVar7 = (long *)0x0;
LAB_004ba544:
  *(undefined8 *)(puVar3 + -0x88) = uVar23;
  do {
    uVar21 = *puVar13;
    uVar5 = (uint)uVar21;
    if (((uVar5 >> 3 & 1) == 0) || ((uVar21 & 6) == 4)) {
      if ((uVar21 & 5) == 1) {
        lVar18 = -0x101;
        if (0x1ff < uVar21) {
          lVar18 = -0x100;
        }
        uVar14 = lVar18 + uVar21;
        goto LAB_004ba584;
      }
      if (((uVar5 >> 6 & 1) == 0) &&
         (uVar14 = func_0x004f77c0(uVar21,uVar21 | 0x40,puVar13), uVar14 == uVar21)) break;
    }
    else {
      uVar14 = uVar21 & 0xffffffffffffffd7;
LAB_004ba584:
      uVar14 = func_0x004f7800(uVar21,uVar14,puVar13);
      if (uVar14 == uVar21) goto LAB_004bac58;
    }
    uVar6 = func_0x004b9608(uVar6,0);
  } while( true );
  *(long *)(puVar3 + -0x90) = lVar9;
  if ((uVar5 >> 2 & 1) == 0) {
    func_0x004ce118(3,&UNK_0014cf9e,0x8d0,&UNK_0014f09a,&UNK_00161584,&UNK_0015a4bf);
    bVar26 = true;
    do {
      lVar9 = lRam0000000000000028;
      uVar14 = *puVar13;
      uVar21 = uVar14 - 0x100;
      if ((long)uVar14 < 0x100) {
        uVar21 = uVar14;
      }
      if (!bVar26) {
        uVar10 = 0;
      }
      else {
        uVar10 = func_0x004bb5ac(0,0,uVar21,2);
      }
      bVar26 = bVar26 && lVar9 == 0;
      uVar5 = 0xffffffde;
      if ((uVar14 & 0xfffffffffffffe08) != 0) {
        uVar5 = 0xffffffd7;
      }
      uVar21 = uVar21 & 0xffffffffffffff00;
      if (uVar10 != 0) {
        uVar21 = uVar10 | 4;
      }
      uVar21 = func_0x004f7800(uVar14,uVar21 | (ulong)((uint)uVar14 & uVar5) & 0x9f,puVar13);
    } while (uVar21 != uVar14);
    lVar22 = 0;
    goto LAB_004bab78;
  }
  plVar24 = (long *)(uVar21 & 0xffffffffffffff00);
  *(long **)(puVar3 + -0x78) = plVar25;
  if (((uVar21 & 1) != 0) && (0x100 < (long)(plVar24[5] & 0xffffffffffffff00U))) {
    plVar24[5] = plVar24[5] - 0x100;
    goto LAB_004bab74;
  }
  plVar25 = *(long **)(puVar3 + -0x80);
  if (plVar25 != (long *)0x0) {
    if (*(char *)((long)plVar24 + 0x13) == '\0') {
      func_0x004ce118(3,&UNK_0014cf9e,0x909,&UNK_0014f09a,&UNK_0014fd11,&UNK_0014cfac);
    }
    if ((char)plVar25[2] == '\0') {
      *(undefined1 *)(plVar25 + 2) = 1;
      if (plVar25[1] != 0) {
        func_0x004ce118(3,&UNK_0014cf9e,0x90f,&UNK_0014f09a,&UNK_00161595,&UNK_0015fc62);
      }
      if (plVar25 != plVar24) {
        lVar9 = *plVar25;
        if ((*(long *)plVar25[4] == **(long **)(lVar9 + 0x20)) &&
           ((int)plVar25[3] == *(int *)(lVar9 + 0x18))) {
          plVar11 = (long *)((long *)plVar25[4])[1];
          plVar20 = (long *)(*(long **)(lVar9 + 0x20))[1];
          if ((plVar11 == (long *)0x0) || (plVar11[2] == 0)) {
            if ((plVar20 == (long *)0x0) || (plVar20[2] == 0)) goto LAB_004ba838;
          }
          else if ((plVar20 != (long *)0x0) &&
                  ((((plVar20[2] != 0 && (plVar11[2] == plVar20[2])) && (plVar11[3] == plVar20[3]))
                   && (*plVar11 == *plVar20 && plVar11[1] == plVar20[1])))) {
LAB_004ba838:
            plVar25[1] = lVar9;
          }
        }
      }
    }
  }
  lVar9 = *plVar24;
  puVar17 = *(undefined8 **)(lVar9 + 0x20);
  plVar20 = plVar24;
  if (((undefined *)*puVar17 == &UNK_00190860) &&
     ((lVar18 = puVar17[1], lVar18 == 0 || (*(long *)(lVar18 + 0x10) == 0)))) {
    *(undefined8 *)(puVar3 + -0x88) = 0x20;
    *(undefined1 *)(lVar9 + 0x11) = 1;
LAB_004ba9d8:
    bVar26 = false;
    plVar7 = (long *)(puVar3 + -0x68);
    goto LAB_004ba9f0;
  }
  if ((plVar7 != (long *)0x0) &&
     ((*(undefined **)plVar7[4] == &UNK_00190860 || (plVar25 == plVar24)))) {
    if (*(long **)(puVar3 + -0x78) != (long *)0x0) {
      plVar20 = *(long **)(puVar3 + -0x78);
    }
    if ((long *)*plVar20 != plVar7) {
      func_0x004ce118(3,&UNK_0014cf9e,0x98c,&UNK_0014f09a,&UNK_0015b01f,&UNK_001579f2);
    }
    goto LAB_004ba9d8;
  }
  if (plVar25 != plVar24) {
    if (plVar25 != (long *)0x0) {
      plVar20 = plVar25;
    }
    *(undefined1 *)(plVar24 + 2) = 0;
    plVar20 = (long *)*plVar20;
    if (plVar24[1] != 0) {
      func_0x004ce118(3,&UNK_0014cf9e,0x94f,&UNK_0014f09a,&UNK_001615ac,&UNK_0015fc62);
    }
    *(undefined1 *)((long)plVar24 + 0x13) = 1;
    *puVar13 = uVar21;
    uVar23 = *(undefined8 *)(puVar3 + -0x88);
    plVar11 = plVar7;
    do {
      plVar7 = plVar20;
      *(undefined1 *)((long)plVar7 + 0x11) = 0;
      lVar9 = *(long *)(plVar7[4] + 8);
      if (lVar9 == 0) {
LAB_004ba6b4:
        if (plVar11 == (long *)0x0) {
          puVar15 = *(undefined **)plVar7[4];
          *(undefined1 *)((long)plVar7 + 0x11) = 1;
          if (puVar15 == &UNK_00190860) {
            lVar9 = *(long *)(puVar3 + -0x90);
            uVar23 = 0x20;
            *(long **)(puVar3 + -0x80) = plVar24;
            goto LAB_004ba544;
          }
          *(long **)(puVar3 + -0x78) = plVar25;
          plVar11 = plVar7;
        }
        else {
          if (*(undefined **)plVar7[4] != &UNK_00190888) {
            uVar23 = 0x20;
            goto LAB_004ba71c;
          }
          *(undefined1 *)((long)plVar7 + 0x11) = 1;
        }
      }
      else {
        if (lVar9 != *(long *)(puVar3 + -0x70)) {
          if ((*(code **)(lVar9 + 0x10) == (code *)0x0) ||
             (uVar21 = (**(code **)(lVar9 + 0x10))(), (uVar21 & 1) != 0)) goto LAB_004ba6b4;
          *(undefined8 *)(puVar3 + -0x70) = *(undefined8 *)(plVar7[4] + 8);
        }
LAB_004ba71c:
        if ((*(char *)((long)plVar7 + 0x11) == '\0') &&
           (plVar25 = (long *)plVar7[1], plVar25 != (long *)0x0)) {
          plVar1 = plVar7;
          for (plVar20 = (long *)plVar25[1]; plVar2 = plVar25, plVar20 != (long *)0x0;
              plVar20 = (long *)plVar20[1]) {
            plVar1[1] = (long)plVar20;
            plVar25 = plVar20;
            plVar1 = plVar2;
          }
          plVar7[1] = (long)plVar2;
          plVar7 = plVar2;
        }
      }
      if (plVar7 == plVar24) goto LAB_004ba770;
      plVar20 = (long *)*plVar7;
      plVar25 = plVar7;
    } while( true );
  }
  plVar25[5] = 0;
  *(undefined1 *)((long)plVar25 + 0x13) = 0;
  uVar21 = uVar21 & 0xffffffffffffffd6;
  goto LAB_004bab74;
LAB_004ba770:
  lVar9 = *(long *)(puVar3 + -0x90);
  *(long **)(puVar3 + -0x80) = plVar24;
  plVar25 = *(long **)(puVar3 + -0x78);
  plVar7 = plVar11;
  goto LAB_004ba544;
  while ((plVar20 = plVar25, plVar25 != plVar24 || (plVar11 = plVar24, !bVar26))) {
LAB_004ba9f0:
    plVar25 = (long *)*plVar20;
    if (*(char *)((long)plVar25 + 0x11) == '\0') {
      plVar20 = (long *)plVar25[1];
      if (plVar20 == (long *)0x0) {
        bVar26 = true;
      }
      else {
        plVar11 = plVar25;
        for (plVar1 = (long *)plVar20[1]; plVar1 != (long *)0x0; plVar1 = (long *)plVar1[1]) {
          plVar11[1] = (long)plVar1;
          plVar11 = plVar20;
          plVar20 = plVar1;
        }
        bVar26 = true;
        plVar25[1] = (long)plVar20;
        plVar25 = plVar20;
      }
    }
    else {
      if (plVar20[1] != 0) {
        func_0x004ce118(3,&UNK_0014cf9e,0x46b,&UNK_0014f09a,&UNK_0014f24d,&UNK_00157a4c);
      }
      plVar11 = (long *)func_0x004b9ca8(plVar24,plVar20);
      *plVar25 = *plVar7;
      *plVar7 = (long)plVar25;
      if ((plVar11 != plVar24) ||
         (plVar1 = plVar25 + 4, plVar7 = plVar25, plVar25 = plVar20,
         *(undefined **)*plVar1 == &UNK_00190860)) break;
    }
  }
  if (*(long *)(puVar3 + -0x68) == 1) {
    func_0x004ce118(3,&UNK_0014cf9e,0x9a3,&UNK_0014f09a,&UNK_00155971,&UNK_00157a09);
  }
  if (plVar11 == (long *)0x0) {
    lVar22 = 0;
    uVar21 = uVar21 & 0x10 | 2;
  }
  else {
    uVar14 = *(ulong *)(puVar3 + -0x88);
    plVar11[5] = 0;
    *(undefined1 *)((long)plVar11 + 0x13) = 0;
    uVar21 = uVar21 & 0x10 | uVar14 | (ulong)plVar11 | 6;
    lVar22 = func_0x004cde48();
    if (lVar22 == 0) {
      lVar22 = func_0x004b9000();
    }
    *(undefined1 *)(lVar22 + 0x58) = 1;
  }
LAB_004bab74:
  *puVar13 = uVar21;
LAB_004bab78:
  puVar17 = *(undefined8 **)(puVar3 + -0x68);
  if (puVar17 != (undefined8 *)0x1) {
    lVar12 = func_0x004cd854();
    iVar4 = 0;
    lVar9 = 0;
    lVar18 = 0;
    do {
      lVar19 = lVar18;
      if (*(char *)((long)puVar17 + 0x12) == '\0') {
        lVar16 = puVar17[4];
        iVar4 = iVar4 + 1;
        lVar19 = *(long *)(lVar16 + 0x30);
        *(long *)(lVar16 + 0x30) = lVar12;
        *(undefined1 *)(lVar16 + 0x38) = 1;
        lVar19 = lVar12 - lVar19;
        lVar9 = lVar19 + lVar9;
        if (lVar18 != 0) {
          lVar19 = lVar18;
        }
      }
      puVar27 = (undefined8 *)*puVar17;
      *puVar17 = 0;
      *(undefined4 *)((long)puVar17 + 0x1c) = 0;
      func_0x004acf4c(puVar17);
      *(undefined8 **)(puVar3 + -0x68) = puVar27;
      lVar18 = lVar19;
      puVar17 = puVar27;
    } while (puVar27 != (undefined8 *)0x1);
    if (0 < lVar9) {
      (*pcRam0000000000516f00)(&UNK_00152b23,puVar13,lVar9);
      (*pcRam0000000000516ef0)(lVar9);
      (*pcRam0000000000516ee0)(puVar13,lVar9,lVar19,(long)iVar4);
    }
  }
  lVar9 = *(long *)(puVar3 + -0x90);
  if (lVar22 != 0) {
    *(undefined1 *)(lVar22 + 0x58) = 0;
  }
LAB_004bac58:
  if (lVar9 != 0) {
    lVar9 = func_0x004cde48();
    *(int *)(lVar9 + 0x4c) = *(int *)(lVar9 + 0x4c) + -1;
  }
  return;
}

