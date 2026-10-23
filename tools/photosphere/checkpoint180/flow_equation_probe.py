#!/usr/bin/env python3
"""Small independent float64 fixture for the fdcc0 row algebra.

This is an equation-level probe, not an execution of the AArch64 routine.
"""
import numpy as np

# Normalized camera-plane x/y and source-frozen, focal-scaled gradients.
# Residual convention is target_sample - source_sample, matching ffab0.
pts = np.array([[-0.41, -0.27], [0.33, -0.38], [-0.18, 0.44], [0.47, 0.21]], dtype=float)
grad = np.array([[0.8, -0.3], [-0.5, 0.9], [0.4, 0.7], [-0.6, -0.2]], dtype=float)
e = np.array([0.07, -0.11, 0.05, 0.09], dtype=float)

def rows(include_residual_terms):
    A=[]
    for (x,y),(gx,gy),it in zip(pts,grad,e):
        a0=gy*(-1-y*y)+x*y*gx
        a1=gx*(1+x*x)-x*y*gy
        if include_residual_terms:
            a0 -= y*it
            a1 -= x*it
        a2=y*gx+x*gy
        A.append([a0,a1,a2])
    return np.asarray(A)

b=-e
for label, A in [('native fdcc0 row',rows(True)),('gradient-only comparison',rows(False))]:
    H=A.T@A
    g=A.T@b
    delta=np.linalg.solve(H,g)
    cost=np.sum((A@delta-b)**2)
    print(label)
    print('A =',np.array2string(A,precision=9))
    print('H =',np.array2string(H,precision=9))
    print('g =',np.array2string(g,precision=9))
    print('delta =',np.array2string(delta,precision=12))
    print('linearized residual SSE = %.12g' % cost)
    print()
