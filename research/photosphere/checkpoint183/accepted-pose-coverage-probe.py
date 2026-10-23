import numpy as np, math
PI=math.pi; TAU=2*PI

def targets(H,V,start):
 m=3.5; h=math.radians(H-2*m); v=math.radians(V-2*m); lat0=math.radians(start)
 step=v*.6
 nN=math.ceil((PI/2-lat0)/step); nS=math.ceil((PI/2+lat0)/step)
 ebase=math.trunc((TAU/h)/.6); rbase=math.trunc((TAU/h)/.675)
 cc=max(1,math.trunc(ebase*math.cos(lat0)))
 out=[]
 def ring(lat,n):
  for i in range(n):
   yaw=TAU*i/n
   out.append((lat,yaw))
 ring(lat0,cc)
 for b in range(1,nN):
  lat=lat0+step*b; ring(lat,max(1,math.trunc(rbase*math.cos(lat))))
 if lat0<PI/2-1e-12: out.append((PI/2,PI))
 for b in range(1,nS):
  lat=lat0-step*b; ring(lat,max(1,math.trunc(rbase*math.cos(lat))))
 if lat0>-PI/2+1e-12: out.append((-PI/2,PI))
 return np.array(out)

def gaps(H,V,start,roll,step=2.):
 T=targets(H,V,start)
 th=np.arange(-90+step/2,90,step); ph=np.arange(-180+step/2,180,step)
 lat,lon=np.meshgrid(np.radians(th),np.radians(ph),indexing='ij')
 rays=np.stack((np.cos(lat)*np.sin(lon), np.sin(lat), np.cos(lat)*np.cos(lon)),axis=-1).reshape(-1,3)
 tanH=math.tan(math.radians(H)/2); tanV=math.tan(math.radians(V)/2)
 normH=math.sqrt(1+tanH*tanH); normV=math.sqrt(1+tanV*tanV); ms=math.sin(math.radians(3.5))
 cr,sr=math.cos(math.radians(roll)),math.sin(math.radians(roll))
 forwards=[]; rights=[]; ups=[]
 for pitch,yaw in T:
  sy,cy=math.sin(yaw),math.cos(yaw); sp,cp=math.sin(pitch),math.cos(pitch)
  br=np.array([cy,0,-sy]); bu=np.array([-sy*sp,cp,-cy*sp])
  rights.append(cr*br+sr*bu); ups.append(-sr*br+cr*bu); forwards.append([sy*cp,sp,cy*cp])
 rights=np.array(rights); ups=np.array(ups); forwards=np.array(forwards)
 # chunks of rays due mem
 miss=0
 for j in range(0,len(rays),2048):
  r=rays[j:j+2048]
  x=r@rights.T; y=r@ups.T; z=r@forwards.T
  cov=(z>0)&((tanH*z-x)/normH>=ms)&((tanH*z+x)/normH>=ms)&((tanV*z-y)/normV>=ms)&((tanV*z+y)/normV>=ms)
  miss+=(~cov.any(axis=1)).sum()
 return int(miss),len(T)
for H,V in [(70,55),(90,60)]:
 for start in [-90,-60,-30,30,60,90]:
  results=[]
  for roll in [0,20,45,70,90]:
   results.append((roll,*gaps(H,V,start,roll)))
  print(H,V,start,results)
print('accepted-boundary table (world dimensions track 0/90-degree FOV orientation; 2-degree raster)')
for rawH,rawV in [(70,55),(90,60)]:
 for start in [-90,-60,-30,30,60,90]:
  tests=[]
  for roll,wh,wv in [(0,rawH,rawV),(20,rawH,rawV),(160,rawH,rawV),(200,rawH,rawV),(340,rawH,rawV),(90,rawV,rawH),(110,rawV,rawH),(150,rawV,rawH),(270,rawV,rawH),(290,rawV,rawH)]:
   T=targets(wh,wv,start)
   # gaps helper takes source axis rawH/rawV, but layout and roll axis remain passed roll
   # use local generalized function by monkey patching layout target provider
   old=globals()['targets']; globals()['targets']=lambda h,v,s,T=T:T
   g,n=gaps(rawH,rawV,start,roll,step=2.)
   globals()['targets']=old
   tests.append((roll,g,n))
  print(f'{rawH}x{rawV} start={start:+} min/max gaps={min(x[1] for x in tests)}/{max(x[1] for x in tests)} cases={tests}')
# Final high-resolution run: 1-degree raster for all accepted orientation representatives.
for rawH, rawV in [(70, 55), (90, 60)]:
    print(f"{rawH}x{rawV}: 1-degree grid, 3.5-degree edge clearance")
    for start in [-90, -60, -30, 30, 60, 90]:
        results = []
        for roll, world_h, world_v in [
            (0, rawH, rawV), (20, rawH, rawV), (160, rawH, rawV),
            (180, rawH, rawV), (200, rawH, rawV), (340, rawH, rawV),
            (90, rawV, rawH), (270, rawV, rawH),
        ]:
            planned = targets(world_h, world_v, start)
            original_targets = globals()["targets"]
            globals()["targets"] = lambda h, v, s, planned=planned: planned
            missing, count = gaps(rawH, rawV, start, roll, step=1.)
            globals()["targets"] = original_targets
            results.append((roll, missing, count))
        print(f"  start={start:+}: max gaps={max(row[1] for row in results)}; {results}")
