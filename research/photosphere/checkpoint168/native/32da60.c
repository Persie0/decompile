/* Original audited ELF; research only. Raw ELF address 0x32da60; Ghidra base 0x100000; function 0042da60 */

undefined8 * FUN_0042da60(uint param_1,long param_2,long param_3)

{
  bool bVar1;
  int iVar2;
  short *psVar3;
  short *psVar4;
  short *psVar5;
  short *psVar6;
  short *psVar7;
  short *psVar8;
  uint uVar9;
  int iVar10;
  uint uVar11;
  undefined1 auVar12 [16];
  undefined1 auVar13 [16];
  undefined1 auVar14 [16];
  undefined1 auVar15 [16];
  undefined1 auVar16 [16];
  short sVar17;
  short sVar18;
  short sVar19;
  short sVar20;
  short sVar21;
  short sVar22;
  short sVar23;
  short sVar24;
  ulong *puVar25;
  undefined8 *puVar26;
  undefined8 *puVar27;
  undefined8 uVar28;
  long lVar29;
  short *psVar30;
  ulong uVar31;
  long lVar32;
  short *psVar33;
  uint uVar34;
  uint uVar35;
  long *plVar36;
  long lVar37;
  ulong uVar38;
  long lVar39;
  long lVar40;
  long lVar41;
  ulong uVar42;
  long lVar43;
  short *psVar44;
  short *psVar45;
  undefined1 (*pauVar46) [16];
  int iVar47;
  uint uVar48;
  ulong uVar49;
  long lVar50;
  long lVar51;
  long lVar52;
  uint uVar53;
  long lVar54;
  undefined1 auVar55 [16];
  undefined1 auVar56 [16];
  undefined1 auVar57 [16];
  undefined1 auVar58 [16];
  undefined1 auVar59 [16];
  undefined1 auVar60 [16];
  undefined1 auVar61 [16];
  undefined1 auVar62 [16];
  undefined1 auVar63 [16];
  undefined1 auVar64 [16];
  undefined1 auVar65 [16];
  undefined1 auVar66 [16];
  undefined1 auVar67 [12];
  undefined1 auStack_170 [16];
  undefined8 uStack_160;
  undefined8 uStack_a0;
  undefined8 uStack_98;
  undefined1 auStack_90 [16];
  undefined *puStack_80;
  undefined8 uStack_78;
  undefined *puStack_70;
  ulong *puStack_68;
  
  if (param_3 == 0) {
    puStack_80 = &UNK_0015d2ba;
    uVar28 = 0x1f6;
    uStack_78 = 0xe;
  }
  else {
    iVar10 = *(int *)(*(long *)(param_3 + 8) + 0xc);
    lVar29 = (long)*(int *)(*(long *)(param_2 + 8) + 0xc) * 2 + -1;
    if (iVar10 == (int)lVar29) {
      puStack_70 = PTR_DAT_00514420 + 0x10;
      puStack_68 = (ulong *)0x0;
      func_0x004a32a0(param_2,&puStack_70);
      puVar25 = puStack_68;
      plVar36 = *(long **)(param_3 + 8);
      iVar10 = *(int *)((long)plVar36 + 0xc);
      puVar26 = (undefined8 *)(long)iVar10;
      auVar55._8_8_ = (long)*(int *)((long)puStack_68 + 0xc);
      auVar55._0_8_ = puVar26;
      if (iVar10 == *(int *)((long)puStack_68 + 0xc)) {
        uVar9 = *(uint *)(plVar36 + 1);
        uVar31 = (ulong)uVar9;
        puVar27 = puVar26;
        if (4 < iVar10) {
          iVar47 = 0;
          lVar52 = *plVar36;
          uVar34 = iVar10 - 5;
          puVar27 = (undefined8 *)*puStack_68;
          uVar35 = iVar10 - 3;
          lVar29 = (long)*(int *)((long)puStack_68 + 0x14);
          lVar37 = uVar31 * 2;
          lVar51 = (long)*(int *)((long)plVar36 + 0x14);
          uVar53 = iVar10 - 1;
          auVar57._8_4_ = 0xffff8001;
          auVar57._0_8_ = 0xffff8001ffff8001;
          auVar57._12_4_ = 0xffff8001;
          uVar38 = uVar31 & 0xfffffff8;
          uVar48 = iVar10 - 4;
          do {
            if (0 < (int)uVar9) {
              lVar54 = lVar51 * (ulong)uVar35;
              lVar32 = lVar51 * (ulong)uVar48;
              lVar50 = lVar29 * (ulong)uVar35;
              if (uVar9 < 8) {
                uVar49 = 0;
              }
              else {
                uVar42 = (ulong)(uint)(iVar10 + -3 + iVar47 * -2);
                psVar45 = (short *)(lVar52 + lVar32);
                uVar49 = 0;
                lVar41 = lVar51 * uVar42;
                psVar30 = (short *)(lVar52 + lVar37 + lVar32);
                lVar39 = lVar29 * (ulong)(uint)(iVar10 + -5 + iVar47 * -2);
                psVar33 = (short *)(lVar52 + lVar41);
                psVar44 = (short *)(lVar52 + lVar37 + lVar41);
                lVar43 = lVar29 * uVar42;
                lVar41 = lVar29 * (ulong)(uint)(iVar10 + -1 + iVar47 * -2);
                psVar3 = (short *)((long)puVar27 + lVar39 + lVar37);
                psVar4 = (short *)((long)puVar27 + lVar39);
                psVar5 = (short *)((long)puVar27 + lVar43 + lVar37);
                psVar6 = (short *)((long)puVar27 + lVar41 + lVar37);
                psVar7 = (short *)((long)puVar27 + lVar43);
                psVar8 = (short *)((long)puVar27 + lVar41);
                if (((((psVar44 <= psVar45 || psVar30 <= psVar33) &&
                      (psVar3 <= psVar45 || psVar30 <= psVar4)) &&
                     (psVar5 <= psVar45 || psVar30 <= psVar7)) &&
                    ((psVar6 <= psVar45 || psVar30 <= psVar8 &&
                     (psVar3 <= psVar33 || psVar44 <= psVar4)))) &&
                   ((psVar5 <= psVar33 || psVar44 <= psVar7 &&
                    (psVar6 <= psVar33 || psVar44 <= psVar8)))) {
                  psVar30 = (short *)(lVar52 + lVar54);
                  psVar33 = (short *)((long)puVar27 + lVar29 * (ulong)uVar34);
                  psVar44 = (short *)((long)puVar27 + lVar29 * (ulong)uVar53);
                  pauVar46 = (undefined1 (*) [16])((long)puVar27 + lVar50);
                  uVar49 = uVar38;
                  do {
                    sVar17 = *psVar33;
                    sVar18 = psVar33[1];
                    sVar19 = psVar33[2];
                    sVar20 = psVar33[3];
                    sVar21 = psVar33[4];
                    sVar22 = psVar33[5];
                    sVar23 = psVar33[6];
                    sVar24 = psVar33[7];
                    auVar55 = *pauVar46;
                    uVar49 = uVar49 - 8;
                    auVar61._0_4_ =
                         (((int)auVar55._8_2_ + (int)sVar21) * 0x8000 + 0x8000 >> 0x10) +
                         (int)psVar45[4];
                    auVar61._4_4_ =
                         (((int)auVar55._10_2_ + (int)sVar22) * 0x8000 + 0x8000 >> 0x10) +
                         (int)psVar45[5];
                    auVar61._8_4_ =
                         (((int)auVar55._12_2_ + (int)sVar23) * 0x8000 + 0x8000 >> 0x10) +
                         (int)psVar45[6];
                    auVar61._12_4_ =
                         (((int)auVar55._14_2_ + (int)sVar24) * 0x8000 + 0x8000 >> 0x10) +
                         (int)psVar45[7];
                    auVar62._8_4_ = 0x7fff;
                    auVar62._0_8_ = 0x7fff00007fff;
                    auVar62._12_4_ = 0x7fff;
                    auVar16._4_4_ =
                         (int)psVar45[1] +
                         (((int)auVar55._2_2_ + (int)sVar18) * 0x8000 + 0x8000 >> 0x10);
                    auVar16._0_4_ =
                         (int)*psVar45 +
                         (((int)auVar55._0_2_ + (int)sVar17) * 0x8000 + 0x8000 >> 0x10);
                    auVar16._8_4_ =
                         (int)psVar45[2] +
                         (((int)auVar55._4_2_ + (int)sVar19) * 0x8000 + 0x8000 >> 0x10);
                    auVar16._12_4_ =
                         (int)psVar45[3] +
                         (((int)auVar55._6_2_ + (int)sVar20) * 0x8000 + 0x8000 >> 0x10);
                    auVar63 = NEON_smin(auVar16,auVar62,4);
                    auVar66 = NEON_ext(auVar55,auVar55,8,1);
                    auVar64._8_4_ = 0x7fff;
                    auVar64._0_8_ = 0x7fff00007fff;
                    auVar64._12_4_ = 0x7fff;
                    auVar62 = NEON_smin(auVar61,auVar64,4);
                    auVar64 = NEON_smax(auVar63,auVar57,4);
                    auVar62 = NEON_smax(auVar62,auVar57,4);
                    psVar45[4] = auVar62._0_2_;
                    psVar45[5] = auVar62._4_2_;
                    psVar45[6] = auVar62._8_2_;
                    psVar45[7] = auVar62._12_2_;
                    *psVar45 = auVar64._0_2_;
                    psVar45[1] = auVar64._4_2_;
                    psVar45[2] = auVar64._8_2_;
                    psVar45[3] = auVar64._12_2_;
                    auVar65._0_4_ =
                         (int)*psVar30 +
                         ((((int)*psVar44 + (int)sVar17) * 0xccd + auVar55._0_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10);
                    auVar65._4_4_ =
                         (int)psVar30[1] +
                         ((((int)psVar44[1] + (int)sVar18) * 0xccd + auVar55._2_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10);
                    auVar65._8_4_ =
                         (int)psVar30[2] +
                         ((((int)psVar44[2] + (int)sVar19) * 0xccd + auVar55._4_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10);
                    auVar65._12_4_ =
                         (int)psVar30[3] +
                         ((((int)psVar44[3] + (int)sVar20) * 0xccd + auVar55._6_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10);
                    auVar59._0_4_ =
                         ((((int)psVar44[4] + (int)sVar21) * 0xccd + auVar66._0_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10) + (int)psVar30[4];
                    auVar59._4_4_ =
                         ((((int)psVar44[5] + (int)sVar22) * 0xccd + auVar66._2_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10) + (int)psVar30[5];
                    auVar59._8_4_ =
                         ((((int)psVar44[6] + (int)sVar23) * 0xccd + auVar66._4_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10) + (int)psVar30[6];
                    auVar59._12_4_ =
                         ((((int)psVar44[7] + (int)sVar24) * 0xccd + auVar66._6_2_ * 0x6666) * 2 +
                          0x8000 >> 0x10) + (int)psVar30[7];
                    auVar63._8_4_ = 0x7fff;
                    auVar63._0_8_ = 0x7fff00007fff;
                    auVar63._12_4_ = 0x7fff;
                    auVar55 = NEON_smin(auVar59,auVar63,4);
                    auVar66._8_4_ = 0x7fff;
                    auVar66._0_8_ = 0x7fff00007fff;
                    auVar66._12_4_ = 0x7fff;
                    auVar62 = NEON_smin(auVar65,auVar66,4);
                    auVar55 = NEON_smax(auVar55,auVar57,4);
                    auVar62 = NEON_smax(auVar62,auVar57,4);
                    auVar58._0_8_ =
                         CONCAT26(auVar62._12_2_,
                                  CONCAT24(auVar62._8_2_,CONCAT22(auVar62._4_2_,auVar62._0_2_)));
                    auVar58._8_2_ = auVar55._0_2_;
                    auVar58._10_2_ = auVar55._4_2_;
                    auVar58._12_2_ = auVar55._8_2_;
                    auVar58._14_2_ = auVar55._12_2_;
                    *(long *)(psVar30 + 4) = auVar58._8_8_;
                    *(undefined8 *)psVar30 = auVar58._0_8_;
                    psVar30 = psVar30 + 8;
                    psVar33 = psVar33 + 8;
                    psVar44 = psVar44 + 8;
                    pauVar46 = pauVar46 + 1;
                    psVar45 = psVar45 + 8;
                  } while (uVar49 != 0);
                  uVar49 = uVar38;
                  if (uVar38 == uVar31) goto LAB_0042db8c;
                }
              }
              lVar39 = uVar49 * 2;
              lVar41 = 0;
              lVar32 = lVar52 + lVar32 + lVar39;
              lVar50 = lVar50 + lVar39;
              lVar43 = lVar29 * (ulong)uVar34 + lVar39;
              lVar54 = lVar52 + lVar54 + lVar39;
              do {
                lVar40 = lVar41 * 2;
                lVar41 = lVar41 + 1;
                iVar2 = (int)*(short *)(lVar32 + lVar40) +
                        (((int)*(short *)((long)puVar27 + lVar40 + lVar50) +
                         (int)*(short *)((long)puVar27 + lVar40 + lVar43)) * 0x8000 + 0x8000 >> 0x10
                        );
                if (0x7ffe < iVar2) {
                  iVar2 = 0x7fff;
                }
                if (iVar2 < -0x7ffe) {
                  iVar2 = -0x7fff;
                }
                *(short *)(lVar32 + lVar40) = (short)iVar2;
                iVar2 = (int)*(short *)(lVar54 + lVar40) +
                        ((*(short *)((long)puVar27 + lVar40 + lVar50) * 0x6666 +
                         ((int)*(short *)((long)puVar27 + lVar40 + lVar29 * (ulong)uVar53 + lVar39)
                         + (int)*(short *)((long)puVar27 + lVar40 + lVar43)) * 0xccd) * 2 + 0x8000
                        >> 0x10);
                if (0x7ffe < iVar2) {
                  iVar2 = 0x7fff;
                }
                if (iVar2 < -0x7ffe) {
                  iVar2 = -0x7fff;
                }
                *(short *)(lVar54 + lVar40) = (short)iVar2;
              } while (uVar31 - uVar49 != lVar41);
            }
LAB_0042db8c:
            uVar34 = uVar34 - 2;
            uVar35 = uVar35 - 2;
            uVar53 = uVar53 - 2;
            uVar11 = uVar48 - 2;
            iVar47 = iVar47 + 1;
            bVar1 = 1 < (int)uVar48;
            uVar48 = uVar11;
          } while (uVar11 != 0 && bVar1);
        }
        if (((param_1 & 1) != 0) && (0 < (int)uVar9)) {
          lVar52 = (long)*(int *)((long)plVar36 + 0x14) * ((long)puVar26 - 2U);
          lVar29 = *plVar36;
          lVar37 = (long)*(int *)((long)puStack_68 + 0x14) * ((long)puVar26 - 3U);
          lVar51 = (long)*(int *)((long)puStack_68 + 0x14) * ((long)puVar26 - 1U);
          uVar38 = *puStack_68;
          if (uVar9 < 8) {
            uVar49 = 0;
          }
          else {
            lVar50 = uVar31 * 2;
            psVar45 = (short *)(lVar29 + lVar52);
            psVar30 = (short *)(lVar29 + lVar52 + lVar50);
            psVar33 = (short *)(uVar38 + lVar37);
            uVar49 = 0;
            puVar27 = (undefined8 *)(ulong)(psVar33 < psVar30);
            if (((short *)(uVar38 + lVar51 + lVar50) <= psVar45 ||
                 psVar30 <= (short *)(uVar38 + lVar51)) &&
               ((short *)(uVar38 + lVar37 + lVar50) <= psVar45 || psVar33 >= psVar30)) {
              uVar49 = uVar31 & 0xfffffff8;
              uVar42 = uVar49;
              psVar30 = (short *)(uVar38 + lVar51);
              do {
                uVar42 = uVar42 - 8;
                auVar60._0_4_ =
                     (int)*psVar45 + (((int)*psVar30 + (int)*psVar33) * 0x8000 + 0x8000 >> 0x10);
                auVar60._4_4_ =
                     (int)psVar45[1] +
                     (((int)psVar30[1] + (int)psVar33[1]) * 0x8000 + 0x8000 >> 0x10);
                auVar60._8_4_ =
                     (int)psVar45[2] +
                     (((int)psVar30[2] + (int)psVar33[2]) * 0x8000 + 0x8000 >> 0x10);
                auVar60._12_4_ =
                     (int)psVar45[3] +
                     (((int)psVar30[3] + (int)psVar33[3]) * 0x8000 + 0x8000 >> 0x10);
                auVar56._0_4_ =
                     (((int)psVar30[4] + (int)psVar33[4]) * 0x8000 + 0x8000 >> 0x10) +
                     (int)psVar45[4];
                auVar56._4_4_ =
                     (((int)psVar30[5] + (int)psVar33[5]) * 0x8000 + 0x8000 >> 0x10) +
                     (int)psVar45[5];
                auVar56._8_4_ =
                     (((int)psVar30[6] + (int)psVar33[6]) * 0x8000 + 0x8000 >> 0x10) +
                     (int)psVar45[6];
                auVar56._12_4_ =
                     (((int)psVar30[7] + (int)psVar33[7]) * 0x8000 + 0x8000 >> 0x10) +
                     (int)psVar45[7];
                auVar12._8_4_ = 0x7fff;
                auVar12._0_8_ = 0x7fff00007fff;
                auVar12._12_4_ = 0x7fff;
                auVar55 = NEON_smin(auVar56,auVar12,4);
                auVar13._8_4_ = 0x7fff;
                auVar13._0_8_ = 0x7fff00007fff;
                auVar13._12_4_ = 0x7fff;
                auVar57 = NEON_smin(auVar60,auVar13,4);
                auVar14._8_4_ = 0xffff8001;
                auVar14._0_8_ = 0xffff8001ffff8001;
                auVar14._12_4_ = 0xffff8001;
                auVar55 = NEON_smax(auVar55,auVar14,4);
                auVar15._8_4_ = 0xffff8001;
                auVar15._0_8_ = 0xffff8001ffff8001;
                auVar15._12_4_ = 0xffff8001;
                auVar57 = NEON_smax(auVar57,auVar15,4);
                psVar45[4] = auVar55._0_2_;
                psVar45[5] = auVar55._4_2_;
                psVar45[6] = auVar55._8_2_;
                psVar45[7] = auVar55._12_2_;
                *psVar45 = auVar57._0_2_;
                psVar45[1] = auVar57._4_2_;
                psVar45[2] = auVar57._8_2_;
                psVar45[3] = auVar57._12_2_;
                psVar45 = psVar45 + 8;
                psVar30 = psVar30 + 8;
                psVar33 = psVar33 + 8;
              } while (uVar42 != 0);
              puVar27 = (undefined8 *)0x0;
              if (uVar49 == uVar31) goto LAB_0042dfc4;
            }
          }
          lVar32 = uVar49 * 2;
          lVar50 = uVar31 - uVar49;
          psVar45 = (short *)(lVar29 + lVar52 + lVar32);
          psVar30 = (short *)(uVar38 + lVar37 + lVar32);
          psVar33 = (short *)(uVar38 + lVar51 + lVar32);
          do {
            iVar10 = (int)*psVar45 + (((int)*psVar33 + (int)*psVar30) * 0x8000 + 0x8000 >> 0x10);
            if (0x7ffe < iVar10) {
              iVar10 = 0x7fff;
            }
            if (iVar10 < -0x7ffe) {
              iVar10 = -0x7fff;
            }
            lVar50 = lVar50 + -1;
            *psVar45 = (short)iVar10;
            psVar45 = psVar45 + 1;
            psVar30 = psVar30 + 1;
            psVar33 = psVar33 + 1;
          } while (lVar50 != 0);
        }
LAB_0042dfc4:
        puStack_70 = &UNK_0050d180;
        if (puStack_68 != (ulong *)0x0) {
          func_0x004f1a98(*puStack_68);
          puVar27 = (undefined8 *)func_0x004f1a98(puVar25);
        }
        return puVar27;
      }
      goto LAB_0042e130;
    }
    uVar28 = func_0x004b57fc((long)iVar10,lVar29,&UNK_001504ec);
    func_0x001f27d8(&puStack_80,uVar28);
    uVar28 = 0x1f7;
  }
  func_0x004b7378(&puStack_70,&UNK_0015b5e9,uVar28,puStack_80,uStack_78);
  auVar55 = func_0x004b73e0(&puStack_70);
LAB_0042e130:
  uVar28 = func_0x004b57fc(auVar55._0_8_,auVar55._8_8_,&UNK_0015d2c9);
  func_0x001f27d8(&uStack_a0,uVar28);
  func_0x004b7378(auStack_90,&UNK_0015b5e9,0x1fc,uStack_a0,uStack_98);
  auVar67 = func_0x004b73e0(auStack_90);
  plVar36 = auVar67._0_8_;
  uStack_160 = 0x42e168;
  puVar26 = (undefined8 *)func_0x004f19f4(0x18);
  *(int *)(puVar26 + 2) = auVar67._8_4_;
  *puVar26 = &UNK_0050d2c0;
  puVar26[1] = plVar36;
  if (plVar36 != (long *)0x0) {
    (**(code **)(*plVar36 + 0x78))(plVar36);
    return puVar26;
  }
  func_0x004b7378(auStack_170,&UNK_00150548,100,&UNK_0014ad8e,0x1a);
  puVar26 = (undefined8 *)func_0x004b73e0(auStack_170);
  plVar36 = (long *)puVar26[1];
  *puVar26 = &UNK_0050d2c0;
  puVar26[1] = 0;
  if (plVar36 == (long *)0x0) {
    return (undefined8 *)0x0;
  }
                    /* WARNING: Could not recover jumptable at 0x0042e208. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  puVar26 = (undefined8 *)(**(code **)(*plVar36 + 8))();
  return puVar26;
}

