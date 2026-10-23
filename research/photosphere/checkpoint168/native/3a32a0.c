/* Original audited ELF; research only. Raw ELF address 0x3a32a0; Ghidra base 0x100000; function 004a32a0 */

/* WARNING: Possible PIC construction at 0x004a3788: Changing call to branch */
/* WARNING: Removing unreachable block (ram,0x004a378c) */
/* WARNING: Removing unreachable block (ram,0x004a37a4) */
/* WARNING: Removing unreachable block (ram,0x004a37c8) */
/* WARNING: Removing unreachable block (ram,0x004a37d4) */
/* WARNING: Removing unreachable block (ram,0x004a37e4) */
/* WARNING: Removing unreachable block (ram,0x004a3804) */
/* WARNING: Removing unreachable block (ram,0x004a37ec) */
/* WARNING: Removing unreachable block (ram,0x004a37f4) */
/* WARNING: Removing unreachable block (ram,0x004a3808) */
/* WARNING: Removing unreachable block (ram,0x004a381c) */
/* WARNING: Removing unreachable block (ram,0x004a382c) */
/* WARNING: Removing unreachable block (ram,0x004a3844) */
/* WARNING: Removing unreachable block (ram,0x004a384c) */
/* WARNING: Removing unreachable block (ram,0x004a3794) */
/* WARNING: Removing unreachable block (ram,0x004a385c) */
/* WARNING: Removing unreachable block (ram,0x004a3888) */
/* WARNING: Removing unreachable block (ram,0x004a38a0) */
/* WARNING: Removing unreachable block (ram,0x004a3894) */
/* WARNING: Removing unreachable block (ram,0x004a38a4) */
/* WARNING: Removing unreachable block (ram,0x004a3868) */
/* WARNING: Removing unreachable block (ram,0x004a3978) */
/* WARNING: Removing unreachable block (ram,0x004a3994) */
/* WARNING: Removing unreachable block (ram,0x004a392c) */
/* WARNING: Removing unreachable block (ram,0x004a3938) */
/* WARNING: Removing unreachable block (ram,0x004a3958) */

void FUN_004a32a0(ulong param_1,long param_2)

{
  undefined1 (*pauVar1) [12];
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  undefined1 auVar6 [16];
  undefined1 auVar7 [16];
  undefined1 *puVar8;
  bool bVar9;
  int iVar10;
  ulong uVar11;
  long lVar12;
  int *piVar13;
  undefined8 *puVar14;
  uint uVar15;
  long extraout_x1;
  int iVar16;
  undefined8 uVar17;
  undefined *puVar18;
  int iVar19;
  ulong uVar20;
  long lVar21;
  long *extraout_x8;
  short *psVar22;
  long lVar23;
  long lVar24;
  long lVar25;
  undefined8 *puVar26;
  long lVar27;
  ulong uVar28;
  ulong uVar29;
  long *plVar30;
  ulong uVar31;
  ulong uVar32;
  unkbyte10 *pVar33;
  long lVar34;
  short *psVar35;
  unkbyte10 *pVar36;
  ulong uVar37;
  ulong unaff_x26;
  undefined2 *puVar38;
  long lVar39;
  short *psVar40;
  undefined8 unaff_x27;
  undefined8 unaff_x28;
  long *unaff_x29;
  long lVar41;
  undefined8 uVar42;
  undefined8 uVar43;
  undefined8 uVar44;
  undefined4 uVar45;
  undefined1 auVar46 [16];
  short sVar47;
  short sVar48;
  short sVar49;
  short sVar50;
  short sVar51;
  short sVar52;
  undefined1 auVar53 [16];
  undefined1 auVar54 [16];
  undefined1 auVar55 [16];
  undefined1 auVar56 [12];
  undefined1 auStack_a0 [8];
  long *plStack_98;
  uint uStack_8c;
  uint uStack_88;
  uint uStack_84;
  ulong uStack_80;
  long lStack_78;
  undefined1 auStack_70 [16];
  
  plVar30 = (long *)(param_2 + 8);
  iVar10 = *(int *)(*(long *)(param_1 + 8) + 8);
  uVar15 = *(uint *)(*(long *)(param_1 + 8) + 0xc);
  uVar31 = (ulong)iVar10;
  uVar29 = uVar31 * 2;
  uVar4 = (int)uVar29 - 1;
  uVar32 = (ulong)uVar4;
  uVar5 = uVar15 * 2 - 1;
  uVar28 = (ulong)uVar5;
  uVar11 = func_0x001f0b28(uVar32,uVar28,1,0x80000010,plVar30);
  if ((uVar11 & 1) == 0) {
    puVar18 = &UNK_0014dcd7;
    uVar11 = 0x43f;
    uVar20 = 0x42;
  }
  else {
    plStack_98 = (long *)*plVar30;
    lVar21 = *plStack_98;
    if (lVar21 != 0) {
      if (0 < (int)uVar15) {
        iVar16 = (int)uVar29 + -3;
        lVar25 = (long)iVar16;
        lVar24 = **(long **)(param_1 + 8);
        lVar27 = (long)*(int *)((long)*(long **)(param_1 + 8) + 0x14);
        if (iVar16 < 4) {
          iVar16 = 3;
        }
        uVar2 = uVar5;
        if ((int)uVar5 < 3) {
          uVar2 = 2;
        }
        uVar28 = (ulong)((iVar16 - 2U >> 1) + 1);
        uVar32 = uVar28 & 0x7ffffff8;
        uStack_80 = (uVar32 >> 3) << 4 | 1;
        lVar12 = (long)*(int *)((long)plStack_98 + 0x14);
        lStack_78 = (uVar28 - 1) * 4 + 6;
        lVar23 = 0;
        uVar11 = 0;
        pVar33 = (unkbyte10 *)(lVar24 + 2);
        psVar22 = (short *)(lVar21 + 2);
        lVar41 = lVar21;
        do {
          lVar34 = uVar11 * lVar27;
          psVar35 = (short *)(lVar24 + lVar34);
          puVar38 = (undefined2 *)(lVar21 + lVar23 * lVar12);
          *puVar38 = (short)(psVar35[1] * 0xccd + *psVar35 * 0x7333 + 0x4000U >> 0xf);
          puVar38[uVar29 - 2] =
               (short)(psVar35[uVar31 - 2] * 0xccd + psVar35[uVar31 - 1] * 0x7333 + 0x4000U >> 0xf);
          if (1 < iVar10) {
            puVar38[lVar25] = (short)((int)psVar35[uVar31 - 2] + (int)psVar35[uVar31 - 1] + 1U >> 1)
            ;
          }
          if (2 < iVar10) {
            if ((iVar16 - 2U < 0xe) ||
               ((lVar39 = lVar12 * 2 * uVar11, uVar20 = uVar32, pVar36 = pVar33, psVar40 = psVar22,
                lVar39 + lVar21 + 2U < lVar24 + (uVar28 - 1) * 2 + 6 + lVar34 &&
                (psVar35 < (short *)(lVar21 + lStack_78 + lVar39))))) {
              uVar20 = 1;
              uVar37 = 0;
            }
            else {
              do {
                pauVar1 = (undefined1 (*) [12])((long)pVar36 + 2);
                uVar45 = (undefined4)((ulong)*(undefined8 *)((long)pVar36 + 10) >> 0x20);
                uVar42 = *(undefined8 *)*pauVar1;
                uVar20 = uVar20 - 8;
                auVar55 = *(undefined1 (*) [16])((long)pVar36 + -2);
                uVar17 = *(undefined8 *)((long)pVar36 + 8);
                sVar50 = (short)((ulong)uVar17 >> 0x10);
                sVar51 = (short)((ulong)uVar17 >> 0x20);
                sVar52 = (short)((ulong)uVar17 >> 0x30);
                uVar43 = *(undefined8 *)pVar36;
                sVar47 = (short)((ulong)uVar43 >> 0x10);
                sVar48 = (short)((ulong)uVar43 >> 0x20);
                sVar49 = (short)((ulong)uVar43 >> 0x30);
                auVar46._12_4_ = uVar45;
                auVar46._0_12_ = *pauVar1;
                auVar53._12_4_ = uVar45;
                auVar53._0_12_ = *pauVar1;
                auVar46 = NEON_ext(auVar46,auVar53,8,1);
                auVar53 = NEON_ext(auVar55,auVar55,8,1);
                auVar54._10_2_ = sVar50;
                auVar54._0_10_ = *pVar36;
                auVar54._12_2_ = sVar51;
                auVar54._14_2_ = sVar52;
                auVar6._10_2_ = sVar50;
                auVar6._0_10_ = *pVar36;
                auVar6._12_2_ = sVar51;
                auVar6._14_2_ = sVar52;
                auVar54 = NEON_ext(auVar54,auVar6,8,1);
                auVar7._10_2_ = sVar50;
                auVar7._0_10_ = *pVar36;
                auVar7._12_2_ = sVar51;
                auVar7._14_2_ = sVar52;
                NEON_srhadd(auVar55,auVar7,2);
                *psVar40 = (short)uVar43;
                psVar40[1] = (short)((short)uVar42 * 0xccd + auVar55._0_2_ * 0xccd +
                                     (short)uVar43 * 0x6666 + 0x4000U >> 0xf);
                psVar40[2] = sVar47;
                psVar40[3] = (short)((short)((ulong)uVar42 >> 0x10) * 0xccd + auVar55._2_2_ * 0xccd
                                     + sVar47 * 0x6666 + 0x4000U >> 0xf);
                psVar40[4] = sVar48;
                psVar40[5] = (short)((short)((ulong)uVar42 >> 0x20) * 0xccd + auVar55._4_2_ * 0xccd
                                     + sVar48 * 0x6666 + 0x4000U >> 0xf);
                psVar40[6] = sVar49;
                psVar40[7] = (short)((short)((ulong)uVar42 >> 0x30) * 0xccd + auVar55._6_2_ * 0xccd
                                     + sVar49 * 0x6666 + 0x4000U >> 0xf);
                psVar40[8] = (short)uVar17;
                psVar40[9] = (short)(auVar46._0_2_ * 0xccd + auVar53._0_2_ * 0xccd +
                                     auVar54._0_2_ * 0x6666 + 0x4000U >> 0xf);
                psVar40[10] = sVar50;
                psVar40[0xb] = (short)(auVar46._2_2_ * 0xccd + auVar53._2_2_ * 0xccd +
                                       auVar54._2_2_ * 0x6666 + 0x4000U >> 0xf);
                psVar40[0xc] = sVar51;
                psVar40[0xd] = (short)(auVar46._4_2_ * 0xccd + auVar53._4_2_ * 0xccd +
                                       auVar54._4_2_ * 0x6666 + 0x4000U >> 0xf);
                psVar40[0xe] = sVar52;
                psVar40[0xf] = (short)(auVar46._6_2_ * 0xccd + auVar53._6_2_ * 0xccd +
                                       auVar54._6_2_ * 0x6666 + 0x4000U >> 0xf);
                pVar36 = pVar36 + 1;
                psVar40 = psVar40 + 0x10;
              } while (uVar20 != 0);
              uVar20 = uStack_80;
              uVar37 = uVar32;
              if (uVar32 == uVar28) goto LAB_004a33d4;
            }
            puVar38 = (undefined2 *)(lVar41 + uVar20 * 2);
            psVar35 = (short *)((long)pVar33 + uVar37 * 2);
            lVar34 = uVar37 - uVar28;
            do {
              bVar9 = lVar34 != -1;
              lVar34 = lVar34 + 1;
              *puVar38 = (short)((int)psVar35[-1] + (int)*psVar35 + 1U >> 1);
              psVar40 = psVar35 + -1;
              sVar47 = *psVar35;
              psVar35 = psVar35 + 1;
              puVar38[1] = (short)(((int)*psVar35 + (int)*psVar40) * 0xccd + sVar47 * 0x6666 +
                                   0x4000U >> 0xf);
              puVar38 = puVar38 + 2;
            } while (bVar9);
          }
LAB_004a33d4:
          uVar11 = uVar11 + 1;
          lVar23 = lVar23 + 2;
          pVar33 = (unkbyte10 *)((long)pVar33 + lVar27);
          psVar22 = psVar22 + lVar12;
          lVar41 = lVar41 + lVar12 * 2;
        } while (uVar11 != (uVar2 - 1 >> 1) + 1);
        if (1 < (int)uVar15) {
          uVar2 = uVar4;
          if ((int)uVar4 < 2) {
            uVar2 = 1;
          }
          iVar16 = *(int *)((long)plStack_98 + 0x14);
          uVar3 = uVar5;
          if ((int)uVar5 < 4) {
            uVar3 = 3;
          }
          uVar11 = (ulong)((uVar3 - 2 >> 1) + 1);
          lVar21 = lVar21 + iVar16;
          uStack_8c = uVar15;
          uStack_88 = uVar4;
          uStack_84 = uVar5;
          do {
            if (0 < iVar10) {
              func_0x004fbba0(lVar21,0,uVar2 << 1);
            }
            lVar21 = lVar21 + (long)iVar16 * 2;
            uVar11 = uVar11 - 1;
          } while (uVar11 != 0);
        }
      }
      return;
    }
    puVar18 = &UNK_0014dd1a;
    uVar11 = 0x440;
    uVar20 = 0x17;
  }
  func_0x004b7378(auStack_70,&UNK_00157a9b);
  uVar42 = 0x4a363c;
  auVar55 = func_0x004b73e0(auStack_70);
  puVar8 = auStack_a0;
  uVar37 = (ulong)uVar15;
  while( true ) {
    piVar13 = auVar55._0_8_;
    *(undefined8 *)(puVar8 + -0x10) = uVar42;
    iVar10 = auVar55._8_4_ << 1;
    *piVar13 = auVar55._8_4_;
    piVar13[1] = (int)uVar11;
    iVar16 = (int)puVar18;
    iVar19 = (int)uVar20;
    piVar13[2] = iVar16;
    piVar13[3] = iVar19;
    if (iVar10 == iVar16) {
      iVar10 = (int)uVar11 * 2 + -1;
      if (iVar10 == iVar19) {
        return;
      }
      uVar42 = func_0x004b57fc((long)iVar10,(long)iVar19,&UNK_0015c7e7);
      func_0x001f27d8(puVar8 + -0x40,uVar42);
      uVar42 = *(undefined8 *)(puVar8 + -0x40);
      uVar43 = *(undefined8 *)(puVar8 + -0x38);
      uVar17 = 0x134;
    }
    else {
      uVar42 = func_0x004b57fc((long)iVar10,(long)iVar16,&UNK_001609c6);
      func_0x001f27d8(puVar8 + -0x30,uVar42);
      uVar42 = *(undefined8 *)(puVar8 + -0x30);
      uVar43 = *(undefined8 *)(puVar8 + -0x28);
      uVar17 = 0x133;
    }
    func_0x004b7378(puVar8 + -0x20,&UNK_0015b5e9,uVar17,uVar42,uVar43);
    auVar56 = func_0x004b73e0(puVar8 + -0x20);
    uVar15 = auVar56._8_4_;
    *(long **)(puVar8 + -0xa0) = unaff_x29;
    *(undefined8 *)(puVar8 + -0x98) = 0x4a36ec;
    *(undefined8 *)(puVar8 + -0x90) = unaff_x28;
    *(undefined8 *)(puVar8 + -0x88) = unaff_x27;
    *(ulong *)(puVar8 + -0x80) = unaff_x26;
    *(ulong *)(puVar8 + -0x78) = uVar37;
    *(ulong *)(puVar8 + -0x70) = uVar32;
    *(ulong *)(puVar8 + -0x68) = uVar31;
    *(long **)(puVar8 + -0x60) = plVar30;
    *(ulong *)(puVar8 + -0x58) = param_1;
    *(ulong *)(puVar8 + -0x50) = uVar29;
    *(ulong *)(puVar8 + -0x48) = uVar28;
    iVar10 = uVar15 * 2;
    iVar16 = (int)uVar17;
    if (iVar10 <= iVar16) break;
    if (iVar16 < iVar10 + -2) {
      uVar42 = func_0x004b57fc((long)iVar16,(long)(iVar10 + -2),&UNK_00156d10);
      func_0x001f27d8(puVar8 + -0xd0,uVar42);
      uVar42 = *(undefined8 *)(puVar8 + -0xd0);
      uVar43 = *(undefined8 *)(puVar8 + -200);
      uVar17 = 0xc4;
      goto LAB_004a3a68;
    }
    param_1 = auVar56._0_8_ & 0xffffffff;
    iVar10 = auVar56._0_4_;
    if (iVar10 < 3) {
      uVar42 = func_0x004b57fc((long)iVar10,3,&UNK_00154043);
      func_0x001f27d8(puVar8 + -0xe0,uVar42);
      uVar42 = *(undefined8 *)(puVar8 + -0xe0);
      uVar43 = *(undefined8 *)(puVar8 + -0xd8);
      uVar17 = 200;
      goto LAB_004a3a68;
    }
    plVar30 = (long *)(ulong)uVar15;
    *extraout_x8 = 0;
    extraout_x8[1] = 0;
    extraout_x8[2] = 0;
    if ((int)uVar15 <= iVar10) {
      uVar15 = iVar16 - 1U;
      if ((iVar16 - 1U & 1) != 0) {
        uVar15 = iVar16 - 2;
      }
      uVar4 = uVar15;
      if ((int)uVar15 < 0) {
        uVar4 = uVar15 + 1;
      }
      if (0 < (int)uVar4 >> 1) {
        func_0x004a363c(puVar8 + -0xb0,0,((int)uVar4 >> 1) + 1,0,uVar15 + 1);
        if (extraout_x8[2] == 0) {
          puVar14 = (undefined8 *)func_0x004f19f4(0x10);
          uVar42 = *(undefined8 *)(puVar8 + -0xb0);
          puVar14[1] = *(undefined8 *)(puVar8 + -0xa8);
          *puVar14 = uVar42;
          *extraout_x8 = (long)puVar14;
          extraout_x8[1] = (long)(puVar14 + 2);
          extraout_x8[2] = (long)(puVar14 + 2);
        }
        else {
          uRam0000000000000008 = *(undefined8 *)(puVar8 + -0xa8);
          uRam0000000000000000 = *(undefined8 *)(puVar8 + -0xb0);
          extraout_x8[1] = 0x10;
        }
      }
      return;
    }
    iVar16 = iVar10 * 2;
    uVar28 = 0;
    uVar32 = 0;
    unaff_x28 = 0;
    unaff_x27 = 0;
    uVar20 = (ulong)(iVar16 - 1);
    uVar29 = (ulong)(iVar10 - 2);
    uVar31 = (ulong)(iVar16 - 2U);
    unaff_x26 = (ulong)(iVar16 - 4U);
    *(undefined8 *)(puVar8 + -0xf8) = uVar17;
    *(ulong *)(puVar8 + -0xe8) = param_1;
    *(uint *)(puVar8 + -0xf0) = iVar16 - 4U;
    *(uint *)(puVar8 + -0xec) = iVar16 - 2U;
    auVar55._8_8_ = 0;
    auVar55._0_8_ = puVar8 + -0xb0;
    uVar11 = auVar56._0_8_ & 0xffffffff;
    puVar18 = (undefined *)0x0;
    uVar42 = 0x4a378c;
    puVar8 = puVar8 + -0x100;
    uVar37 = uVar20;
    unaff_x29 = extraout_x8;
  }
  uVar42 = func_0x004b57fc((long)iVar16,(long)(iVar10 + -1),&UNK_00161438);
  func_0x001f27d8(puVar8 + -0xc0,uVar42);
  uVar42 = *(undefined8 *)(puVar8 + -0xc0);
  uVar43 = *(undefined8 *)(puVar8 + -0xb8);
  uVar17 = 0xc3;
LAB_004a3a68:
  func_0x004b7378(puVar8 + -0xb0,&UNK_00150744,uVar17,uVar42,uVar43);
  func_0x004b73e0(puVar8 + -0xb0);
  func_0x004f40fc(uVar31);
  func_0x004fbbb0();
  func_0x004f40fc(extraout_x8);
  func_0x004fbbb0();
  *(undefined8 *)(puVar8 + -0x110) = 0x4a3a8c;
  *(ulong *)(puVar8 + -0x108) = uVar28;
  func_0x004a3d48();
  plVar30 = *(long **)(extraout_x1 + 8);
  uVar15 = *(uint *)((long)plVar30 + 0xc);
  if (0 < (int)uVar15) {
    lVar21 = *plVar30;
    uVar11 = 0;
    uVar4 = *(uint *)(plVar30 + 1);
    uVar28 = (ulong)uVar4;
    iVar10 = *(int *)((long)plVar30 + 0x14);
    puVar14 = (undefined8 *)(lVar21 + 0x10);
    uVar29 = uVar28 & 0xfffffff0;
    do {
      if (0 < (int)uVar4) {
        uVar31 = uVar29;
        puVar26 = puVar14;
        if (uVar4 < 0x10) {
          uVar31 = 0;
        }
        else {
          do {
            uVar43 = puVar26[-1];
            uVar42 = puVar26[-2];
            uVar44 = puVar26[1];
            uVar17 = *puVar26;
            uVar31 = uVar31 - 0x10;
            puVar26[-1] = CONCAT26((short)((ulong)uVar43 >> 0x30) << 7,
                                   CONCAT24((short)((ulong)uVar43 >> 0x20) << 7,
                                            CONCAT22((short)((ulong)uVar43 >> 0x10) << 7,
                                                     (short)uVar43 << 7)));
            puVar26[-2] = CONCAT26((short)((ulong)uVar42 >> 0x30) << 7,
                                   CONCAT24((short)((ulong)uVar42 >> 0x20) << 7,
                                            CONCAT22((short)((ulong)uVar42 >> 0x10) << 7,
                                                     (short)uVar42 << 7)));
            puVar26[1] = CONCAT26((short)((ulong)uVar44 >> 0x30) << 7,
                                  CONCAT24((short)((ulong)uVar44 >> 0x20) << 7,
                                           CONCAT22((short)((ulong)uVar44 >> 0x10) << 7,
                                                    (short)uVar44 << 7)));
            *puVar26 = CONCAT26((short)((ulong)uVar17 >> 0x30) << 7,
                                CONCAT24((short)((ulong)uVar17 >> 0x20) << 7,
                                         CONCAT22((short)((ulong)uVar17 >> 0x10) << 7,
                                                  (short)uVar17 << 7)));
            puVar26 = puVar26 + 4;
          } while (uVar31 != 0);
          uVar31 = uVar29;
          if (uVar29 == uVar28) goto LAB_004a3ac4;
        }
        lVar24 = uVar28 - uVar31;
        psVar22 = (short *)(lVar21 + uVar31 * 2);
        do {
          lVar24 = lVar24 + -1;
          *psVar22 = *psVar22 << 7;
          psVar22 = psVar22 + 1;
        } while (lVar24 != 0);
      }
LAB_004a3ac4:
      uVar11 = uVar11 + 1;
      puVar14 = (undefined8 *)((long)puVar14 + (long)iVar10);
      lVar21 = lVar21 + iVar10;
    } while (uVar11 != uVar15);
  }
  return;
}

