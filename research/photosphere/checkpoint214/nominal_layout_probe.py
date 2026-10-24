#!/usr/bin/env python3
"""Exploratory host-grid tolerance check; not original native execution."""
import math as m,json
from pathlib import Path
import numpy as np
def run(roll):
 h,v,start=90.,60.,15.;step=m.radians(v-7)*.6;pitch=m.radians(start);targets=[]
 def ring(lat,overlap):
  n=max(1,int(int(360/(h-7)/(1-overlap))*m.cos(lat)))
  targets.extend((2*m.pi*i/n,lat) for i in range(n))
 ring(pitch,.4)
 for sign in [1,-1]:
  for b in range(1,m.ceil((m.pi/2-sign*pitch)/step)):ring(pitch+sign*b*step,.325)
  targets.append((m.pi,sign*m.pi/2))
 lat,lon=np.meshgrid(np.radians(np.arange(-89.5,90,1)),np.radians(np.arange(-179.5,180,1)),indexing='ij')
 rays=np.array([np.cos(lat)*np.sin(lon),np.sin(lat),np.cos(lat)*np.cos(lon)]).reshape(3,-1)
 covered=np.zeros(rays.shape[1],bool);th=m.tan(m.radians(h/2));tv=m.tan(m.radians(v/2));sr,cr=m.sin(m.radians(roll)),m.cos(m.radians(roll));margin=m.sin(m.radians(3.5))
 for yaw,p in targets:
  sy,cy,sp,cp=m.sin(yaw),m.cos(yaw),m.sin(p),m.cos(p)
  right=np.array([cy,0,-sy]);up=np.array([-sy*sp,cp,-cy*sp]);fw=np.array([sy*cp,sp,cy*cp]);x=(cr*right+sr*up)@rays;y=(-sr*right+cr*up)@rays;z=fw@rays
  covered|=(z>0)&((th*z-np.abs(x))/m.sqrt(1+th*th)>=margin)&((tv*z-np.abs(y))/m.sqrt(1+tv*tv)>=margin)
 return dict(horizontal_fov=h,vertical_fov=v,start_pitch=start,roll=roll,target_count=len(targets),rays_without_3_5_degree_edge_margin=int((~covered).sum()))
if __name__=='__main__':
 out=dict(scope='Independent reproduction of the current host nominal planner at a one-degree sphere sample. Counts are margin violations, not proof of absent image pixels or the original user capture.',cases=[run(r) for r in [0.,20.,-20.]])
 Path(__file__).with_name('nominal-layout-results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
