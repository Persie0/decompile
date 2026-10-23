#!/usr/bin/env python3
"""Temporary numerical trace of engine189's analytic flow regression.

Uses a literal Python/NumPy/SciPy translation of the current Rust fixture path;
no project source or tests are edited. Run with system Python 3, NumPy, SciPy.
"""
from __future__ import annotations

import json
import math
import numpy as np
from scipy.spatial.transform import Rotation

W, H = 192, 160
HFOV, VFOV = math.radians(78), math.radians(64)
SCALE = 16.0
TOL = 0.0010000000474974513
MIN_UPDATES = 5
MAX_ITERS = 50


def bilinear(img, x, y):
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, img.shape[1] - 1), min(y0 + 1, img.shape[0] - 1)
    tx, ty = x - x0, y - y0
    p00, p10 = float(img[y0, x0]), float(img[y0, x1])
    p01, p11 = float(img[y1, x0]), float(img[y1, x1])
    top = (p10 - p00) * tx + p00
    bottom = (p11 - p01) * tx + p01
    return (bottom - top) * ty + top


def make_images():
    yy, xx = np.mgrid[:H, :W].astype(float)
    val = (126 + 34*np.sin(.071*xx+.018*yy) + 29*np.cos(.023*xx-.083*yy)
           + 22*np.sin(.049*xx+.057*yy) + 13*np.cos(.103*xx-.031*yy))
    ref = np.clip(np.floor(val + .5), 0, 255).astype(np.uint8)
    truth = Rotation.from_rotvec([0., 0., .012])
    fx, fy = W/(2*math.tan(HFOV/2)), H/(2*math.tan(VFOV/2))
    target = np.zeros_like(ref)
    for y in range(H):
        for x in range(W):
            ray = np.array([(x+.5-W*.5)/fx, -(y+.5-H*.5)/fy, 1.])
            ray /= np.linalg.norm(ray)
            src = truth.inv().apply(ray)
            if src[2] <= 1e-8:
                continue
            sx = src[0]/src[2]*fx + W*.5-.5
            sy = -src[1]/src[2]*fy + H*.5-.5
            if 0 <= sx < W and 0 <= sy < H:
                target[y,x] = int(np.clip(math.floor(bilinear(ref, sx, sy)+.5), 0,255))
    return ref, target, truth


def gradients(img):
    gx = np.zeros((H,W), dtype=np.int32); gy=np.zeros_like(gx)
    d=np.zeros_like(gx); s=np.zeros_like(gx)
    d[:,1:-1] = -img[:,:-2].astype(np.int32)+img[:,2:].astype(np.int32)
    s[:,1:-1] = 3*img[:,:-2].astype(np.int32)+10*img[:,1:-1].astype(np.int32)+3*img[:,2:].astype(np.int32)
    gx[1:-1,1:-1] = 3*d[:-2,1:-1]+10*d[1:-1,1:-1]+3*d[2:,1:-1]
    gy[1:-1,1:-1] = -s[:-2,1:-1]+s[2:,1:-1]
    return gx,gy


def ray(x,y):
    v=np.array([(x+.5-W*.5)/(W/(2*math.tan(HFOV/2))), -(y+.5-H*.5)/(H/(2*math.tan(VFOV/2))),1.])
    return v/np.linalg.norm(v)


def project(v):
    if v[2] <= 1e-8: return None
    return (v[0]/v[2]*(W/(2*math.tan(HFOV/2)))+W*.5-.5,
            -v[1]/v[2]*(H/(2*math.tan(VFOV/2)))+H*.5-.5)


def flow_row(x,y,gx,gy,it):
    return np.array([gy*(-1-y*y)+x*y*gx-y*it,
                     gx*(1+x*x)-x*y*gy-x*it,
                     y*gx+x*gy]), -it


def trace(sign=(1,-1,-1), composition='left', grad_sample='round', temporal_sign=1, residual_guard=False):
    ref,tgt,truth=make_images(); gx0,gy0=gradients(tgt)
    selected=[(x,y) for y in range(24,144,8) for x in range(24,160,8)]
    fx,fy=W/(2*math.tan(HFOV/2)),H/(2*math.tan(VFOV/2))
    q=Rotation.identity(); out=[]
    for iteration in range(MAX_ITERS):
        ata=np.zeros((3,3));atb=np.zeros(3);rows=0; err=0.;count=0
        for px,py in selected:
            pred=q.apply(ray(px,py)); uv=project(pred)
            if uv is None:continue
            u,v=uv
            if u<2 or v<2 or u>=W-2 or v>=H-2:continue
            x=pred[0]/pred[2];y=-pred[1]/pred[2]
            if grad_sample=='round': ix=min(max(round(u),1),W-2); iy=min(max(round(v),1),H-2)
            elif grad_sample=='trunc': ix=min(max(int(u),1),W-2); iy=min(max(int(v),1),H-2)
            elif grad_sample=='bilinear':
                def ginterp(g): return bilinear(g.astype(float),u,v)
                gxi,gyi=ginterp(gx0),ginterp(gy0)
            if grad_sample!='bilinear':gxi,gyi=gx0[iy,ix],gy0[iy,ix]
            gxi=gxi/SCALE*fx; gyi=gyi/SCALE*fy
            it=(bilinear(tgt,u,v)-bilinear(ref,px,py))*temporal_sign
            row,b=flow_row(x,y,gxi,gyi,it)
            ata+=np.outer(row,row);atb+=row*b;rows+=1
            err+=(bilinear(tgt,u,v)-bilinear(ref,px,py))**2;count+=1
        if rows<3: break
        delta=np.linalg.solve(ata+np.eye(3)*max(np.trace(ata),1)*1e-10,atb)
        native_delta=np.array([delta[0]*sign[0],delta[1]*sign[1],delta[2]*sign[2]])
        norm=np.linalg.norm(native_delta)
        if not math.isfinite(norm) or norm>.5:break
        step=Rotation.from_rotvec(native_delta)
        q=step*q if composition=='left' else q*step
        err_after=0.; c2=0
        for px,py in selected:
            uv=project(q.apply(ray(px,py)))
            if uv:
                u,v=uv
                if 2<=u<W-2 and 2<=v<H-2:
                    d=bilinear(tgt,u,v)-bilinear(ref,px,py);err_after+=d*d;c2+=1
        if residual_guard and err_after >= err:
            break
        out.append({'i':iteration+1,'norm':norm,'err_before':err/count if count else None,'err_after':err_after/c2 if c2 else None,'rotvec':q.as_rotvec().tolist()})
        if iteration+1>=MIN_UPDATES and norm<TOL:break
    return {'sign':sign,'composition':composition,'grad_sample':grad_sample,'temporal_sign':temporal_sign,'steps':out,'result_angle':float((q.inv()*truth).magnitude()),'truth_angle':.012}


if __name__=='__main__':
    cases=[trace(residual_guard=True),trace(),trace(sign=(-1,1,-1))]
    for result in cases:
        print(json.dumps({k:v for k,v in result.items() if k!='steps'} | {'first_steps':result['steps'][:6], 'last_step':result['steps'][-1] if result['steps'] else None, 'step_count':len(result['steps'])},separators=(',',':')))
