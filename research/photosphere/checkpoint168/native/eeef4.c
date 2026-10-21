/* Original audited ELF; research only. Raw ELF address 0xeeef4; Ghidra base 0x100000; function 001eeef4 */

long Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_ProcessFrame
               (long *param_1,undefined8 param_2,undefined8 param_3,undefined4 param_4,
               undefined4 param_5,char param_6)

{
  undefined *puVar1;
  byte bVar2;
  int iVar3;
  undefined8 uVar4;
  long *plVar5;
  long lVar6;
  code *pcVar7;
  undefined *puVar8;
  undefined1 auStack_78 [40];
  undefined1 local_44 [4];
  
  puVar8 = PTR_DAT_00512030;
  if (*(long *)PTR_DAT_00512030 == 0) {
    FUN_004b7378(auStack_78,"java/com/google/android/apps/lightcycle/jni/lightcycle.cc",0x1e0,
                 "g_session_builder != nullptr",0x1c);
    FUN_001ed9c8(auStack_78,"ResetForCapture must be called prior to this call.");
                    /* WARNING: Subroutine does not return */
    FUN_004b73e0(auStack_78);
  }
  local_44[0] = 0;
  uVar4 = (**(code **)(*param_1 + 0x6f0))(param_1,param_3,local_44);
  puVar1 = PTR_DAT_00512038;
  (**(code **)(**(long **)PTR_DAT_00512038 + 0x20))
            (*(long **)PTR_DAT_00512038,uVar4,param_4,param_5,1);
  (**(code **)(*param_1 + 0x6f8))(param_1,param_3,uVar4,2);
  (**(code **)(**(long **)puVar1 + 0x38))(auStack_78);
  plVar5 = *(long **)puVar8;
  pcVar7 = *(code **)(*plVar5 + 0x48);
  *PTR_DAT_00512058 = 0;
  bVar2 = (*pcVar7)(plVar5,auStack_78);
  puVar1 = PTR_DAT_00512068;
  *PTR_DAT_00512060 = bVar2 & 1;
  *puVar1 = 0;
  if ((param_6 != '\0') && ((bVar2 & 1) != 0)) {
    if ((*PTR_DAT_00512070 != '\0') ||
       (plVar5 = *(long **)puVar8, iVar3 = (**(code **)(*plVar5 + 0x78))(plVar5,auStack_78),
       puVar8 = PTR_DAT_00512068, iVar3 != 0)) {
      puVar8 = PTR_DAT_00512058;
    }
    *puVar8 = 1;
  }
  lVar6 = (**(code **)(*param_1 + 0x5a8))(param_1,9);
  if (lVar6 != 0) {
    (**(code **)(*param_1 + 0x6a8))(param_1,lVar6,0,9,auStack_78);
  }
  return lVar6;
}

