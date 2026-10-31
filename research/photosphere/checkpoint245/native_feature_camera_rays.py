#!/usr/bin/env python3
"""Checkpoint245: join original converter feature pixels to original camera rays.

This executes real GCam 8.8 ARM64 null-correction LinearCamera constructor
0x331344, reconstructing clones 0x3315f8, resize 0x3317bc, width normalize
0x331690, and unproject 0x331c38. The feature coordinates are sourced from
checkpoint244's ORIGINAL 0x3a2020 converted records, and the 1/2/4 scaling
from its original 0x3a2730-0x3a2750 scaler.

The camera is synthesized with explicit FOV; this is NOT a run of complete
original AddImage, not a physical device and not a proven feature-camera link.
Imported tanf is host math.tan with float32 rounding; other camera operations
are original ELF instructions.
"""
import json,math,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM,SHA
from unicorn.arm64_const import UC_ARM64_REG_S0

F244=ROOT/'research/photosphere/checkpoint244'

def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def val(v):return struct.unpack('<f',struct.pack('<I',v))[0]

def case(name,degrees,source_width,source_height,points):
    vm=VM()
    calls=[]
    stub=vm.ns['RET']+0x480
    vm.uc.mem_write(0x415188,struct.pack('<Q',stub))
    def tangent(v):
        arg=v.uc.reg_read(UC_ARM64_REG_S0)
        result=bits(math.tan(val(arg)))
        calls.append([arg,result])
        v.uc.reg_write(UC_ARM64_REG_S0,result)
        v.ret()
    vm.overrides[stub]=tangent
    cam=vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0,bits(degrees))
    vm.call(0x331344,cam,1600,1200)
    def state(label):
        words=list(struct.unpack('<9I',bytes(vm.uc.mem_read(cam+8,36))))
        correction=vm.u64(cam+0x30)
        assert correction==0,(label,hex(correction))
        assert vm.u64(cam)==0x40d540
        return {'stage':label,'camera_words':words,'null_correction':True}
    states=[state('fresh_1600x1200')]
    for label in ('builder_clone','factory_clone'):
        cam=vm.call(0x3315f8,cam)
        states.append(state(label))
    vm.call(0x3317bc,cam,source_width,source_height)
    states.append(state('decoded_source_resize'))
    # Pixel->ray is called on the decoded image-sized camera, not a guessed
    # real device crop/distortion model.
    feature_rays=[]
    for level,index,xy in points:
        p=vm.alloc(8);out=vm.alloc(12)
        vm.uc.mem_write(p,struct.pack('<2f',*xy))
        assert vm.call(0x331c38,cam,p,out)&1
        feature_rays.append({
            'level':level,'index':index,
            'pixel_bits':list(struct.unpack('<2I',bytes(vm.uc.mem_read(p,8)))),
            'ray_bits':list(struct.unpack('<3I',bytes(vm.uc.mem_read(out,12))))
        })
    cam=vm.call(0x3315f8,cam)
    states.append(state('estimator_clone'))
    if source_width!=1600:
        vm.call(0x331690,cam,1600)
        states.append(state('matcher_width_normalize_1600'))
    return {
        'name':name,'fov_degrees_bits':bits(degrees),
        'decoded_source_dimensions':[source_width,source_height],
        'feature_source':'checkpoint244 original ARM64 converter and scale output',
        'states':states,'tanf_calls':calls,'feature_rays':feature_rays
    }

def sources():
    injected=json.loads((F244/'native-scaled-converter-oracle.json').read_text())
    assert injected['elf_sha256']==SHA
    image256=[]
    for level,entry in enumerate(injected['native_scaled']):
        assert entry['scale']==1<<level
        for index,xy in enumerate(entry['scaled_xy']):
            image256.append((level,index,xy))
    assert len(image256)==9

    original=json.loads((F244/'native-full-converter-oracle.json').read_text())
    assert original['elf_sha256']==SHA
    source192=next(c for c in original['cases'] if c['name']=='noise_192x144')
    image192=[]
    for level,entry in enumerate(source192['converter_outputs']):
        scale=1<<level
        # A bounded spread across actual original converted features,
        # including the nine naturally detected level1 features.
        features=entry['features']
        selected=list(range(min(8,len(features))))+[
            i for i in [len(features)//2,len(features)-1]
            if i>=8 and i<len(features)
        ]
        for index in sorted(set(selected)):
            x,y=features[index]['xy']
            image192.append((level,index,[x*scale,y*scale]))
    assert len(image192)>=19 and sum(x[0]==1 for x in image192)==9
    return image256,image192

if __name__=='__main__':
    assert SHA=='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
    image256,image192=sources()
    cases=[
        case('injected_features_256_fov62',62.,256,256,image256),
        case('original_detected_192_fov68_25',68.25,192,144,image192),
    ]
    assert [len(c['feature_rays']) for c in cases]==[9,len(image192)]
    assert all(s['null_correction'] for c in cases for s in c['states'])
    out={
        'elf_sha256':SHA,
        'scope':'Original null-correction camera operations on checkpoint244 original converted coordinates; synthetic FOV, VM imports, no real AddImage or rosette camera association',
        'camera_word_fields':['fov_radians','fx','fy','inv_fx','inv_fy','cx','cy','width','height'],
        'cases':cases,
    }
    print('CHECKPOINT245_NATIVE_CAMERA_FEATURE_RAYS_BEGIN')
    print(json.dumps(out,separators=(',',':')))
    print('CHECKPOINT245_NATIVE_CAMERA_FEATURE_RAYS_END')
    print('CHECKPOINT245_SUMMARY',[(c['name'],len(c['feature_rays']),len(c['states']),len(c['tanf_calls'])) for c in cases])
