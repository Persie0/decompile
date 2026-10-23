/* Original audited ELF; research only. Raw ELF address 0xfdcc0; Ghidra base 0x100000; function 001fdcc0 */

void FUN_001fdcc0(undefined8 param_1,long *param_2,long *param_3,long *param_4,long *param_5)

{
  undefined8 uVar1;
  float *pfVar2;
  float *pfVar3;
  float *pfVar4;
  float *pfVar5;
  float *pfVar6;
  long lVar7;
  ulong uVar8;
  int iVar9;
  ulong uVar10;
  float fVar11;
  float fVar12;
  float fVar13;
  float fVar14;
  float fVar15;
  float fVar16;
  undefined8 local_90;
  undefined8 uStack_88;
  undefined8 local_80;
  undefined8 uStack_78;
  undefined8 local_70;
  undefined8 uStack_68;
  undefined1 auStack_60 [16];
  
  if (param_2[1] == 3) {
    uVar10 = param_2[2];
    uVar8 = uVar10 & 0xffffffff;
    iVar9 = (int)uVar10;
    if ((int)((ulong)(param_3[1] - *param_3) >> 2) == iVar9) {
      if ((int)((ulong)(param_2[4] - param_2[3]) >> 3) == iVar9) {
        lVar7 = (long)iVar9;
        if ((param_4[1] != lVar7) || (param_4[2] != 3)) {
          FUN_001f5f00(param_4,lVar7 * 3,lVar7,3);
        }
        if (((uVar10 & 0xffffffff) != 1) || (param_5[1] != 1)) {
          FUN_001f5f00(param_5,lVar7,lVar7,1);
        }
        if (0 < iVar9) {
          pfVar2 = (float *)*param_4;
          lVar7 = param_4[1];
          pfVar5 = (float *)(param_2[3] + 4);
          pfVar3 = (float *)*param_3;
          pfVar4 = (float *)*param_5;
          pfVar6 = (float *)*param_2;
          do {
            fVar12 = *pfVar6;
            fVar11 = pfVar6[1];
            uVar8 = uVar8 - 1;
            fVar13 = pfVar5[-1];
            fVar14 = *pfVar5;
            pfVar5 = pfVar5 + 2;
            fVar16 = fVar12 * fVar14;
            fVar15 = *pfVar3;
            *pfVar2 = (fVar14 * (-1.0 - fVar11 * fVar11) + fVar11 * fVar12 * fVar13) -
                      fVar11 * fVar15;
            pfVar2[lVar7] = (fVar13 * (fVar12 * fVar12 + 1.0) - fVar11 * fVar16) - fVar12 * fVar15;
            pfVar2[lVar7 * 2] = fVar11 * fVar13 + fVar16;
            pfVar2 = pfVar2 + 1;
            *pfVar4 = -fVar15;
            pfVar3 = pfVar3 + 1;
            pfVar4 = pfVar4 + 1;
            pfVar6 = pfVar6 + 3;
          } while (uVar8 != 0);
        }
        return;
      }
      uVar1 = FUN_004b57fc((param_2[4] - param_2[3]) * 0x20000000 >> 0x20,(long)iVar9,
                           "static_cast<int>(constraints.gradients.size()) == npoints");
      FUN_001f27d8(&local_90,uVar1);
      uVar1 = 0x5a;
    }
    else {
      uVar1 = FUN_004b57fc((param_3[1] - *param_3) * 0x40000000 >> 0x20,(long)iVar9,
                           "static_cast<int>(temporal_derivatives.size()) == npoints");
      FUN_001f27d8(&local_80,uVar1);
      uVar1 = 0x59;
      local_90 = local_80;
      uStack_88 = uStack_78;
    }
  }
  else {
    uVar1 = FUN_004b57fc(param_2[1],3,"constraints.normalized_coords.rows() == 3");
    FUN_001f27d8(&local_70,uVar1);
    uVar1 = 0x57;
    local_90 = local_70;
    uStack_88 = uStack_68;
  }
  FUN_004b7378(auStack_60,"cityblock/portable/panorama/optical_flow/camera_rotation_model.cc",uVar1,
               local_90,uStack_88);
                    /* WARNING: Subroutine does not return */
  FUN_004b73e0(auStack_60);
}

