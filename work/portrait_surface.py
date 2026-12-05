from PIL import Image
import cv2,numpy as np
from scipy.spatial import Delaunay
from pathlib import Path
root=Path(__file__).resolve().parent
al=np.array(Image.open(root/'portrait-gen.png').getchannel('A'))
mask=(al>65).astype('uint8')
contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
outline=cv2.approxPolyDP(max(contours,key=cv2.contourArea),.70,True)[:,0,:]
interior=cv2.erode(mask,np.ones((8,8),np.uint8))
yy,xx=np.mgrid[4:al.shape[0]-1:8,4:al.shape[1]-1:8];sel=interior[yy,xx]>0
pts=np.vstack([outline,np.column_stack([xx[sel],yy[sel]])])
tri=Delaunay(pts).simplices
tri_pts=pts[tri];samples=[tri_pts.mean(1)]+[(tri_pts[:,i]+tri_pts[:,(i+1)%3])*.5 for i in range(3)]
keep=np.ones(len(tri),bool)
for k,p in enumerate(samples):
    ix=np.round(p[:,0]).astype(int);iy=np.round(p[:,1]).astype(int);keep&=al[iy,ix]>(34 if k==0 else 15)
np.savez_compressed(root/'portrait-surface.npz',points=pts/np.array([al.shape[1]-1,al.shape[0]-1])*450,triangles=tri[keep])
