/* Original audited ELF; research only. Raw ELF address 0xef848; Ghidra base 0x100000; function 001ef848 */

void Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_SetFilteredRotation
               (long *param_1,undefined8 param_2,undefined8 param_3)

{
  undefined8 *puVar1;
  undefined8 local_48;
  undefined4 local_40;
  undefined8 local_3c;
  undefined4 local_34;
  undefined8 local_30;
  undefined4 local_28;
  undefined1 local_24 [4];
  
  local_24[0] = 0;
  puVar1 = (undefined8 *)(**(code **)(*param_1 + 0x6f0))(param_1,param_3,local_24);
  local_48 = *puVar1;
  local_40 = *(undefined4 *)(puVar1 + 1);
  local_3c = puVar1[2];
  local_34 = *(undefined4 *)(puVar1 + 3);
  local_30 = puVar1[4];
  local_28 = *(undefined4 *)(puVar1 + 5);
  (**(code **)(**(long **)PTR_DAT_00512038 + 0x30))(*(long **)PTR_DAT_00512038,&local_48);
  (**(code **)(*param_1 + 0x6f8))(param_1,param_3,puVar1,2);
  return;
}

