from PIL import Image
from pathlib import Path
import numpy as np,cv2
from scipy.spatial import Delaunay
p=Path(__file__).parent
alpha=np.array(Image.open(p/'Side-Guest.png').getchannel('A'));mask=(alpha>65).astype(np.uint8)
cc,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);outline=cv2.approxPolyDP(max(cc,key=cv2.contourArea),.75,True)[:,0,:]
inside=cv2.erode(mask,np.ones((10,10),np.uint8))
yy,xx=np.mgrid[4:alpha.shape[0]-1:10,4:alpha.shape[1]-1:10];keep=inside[yy,xx]>0;pts=np.vstack([outline,np.column_stack((xx[keep],yy[keep]))])
tri=Delaunay(pts).simplices;t=pts[tri];valid=np.ones(len(tri),bool)
for sample in [t.mean(1)]+[(t[:,k]+t[:,(k+1)%3])*.5 for k in range(3)]:
    x,y=np.rint(sample.T).astype(int);valid&=alpha[y,x]>22
np.savez_compressed(p/'side-guest.npz',uv=pts/[alpha.shape[1]-1,alpha.shape[0]-1],tri=tri[valid])
