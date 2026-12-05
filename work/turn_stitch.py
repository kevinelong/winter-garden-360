from pathlib import Path
import numpy as np,cv2,json
root=Path(__file__).parent
w,h,n,pad=9216,2304,8,64;span=w//n
acc=np.zeros((h,w,3),np.float32);weights=np.zeros(w,np.float32)
feather=np.ones(span+pad*2,np.float32)
ramp=np.sin((np.arange(pad*2,dtype=np.float32)+.5)*np.pi/(4*pad))**2
feather[:pad*2]=ramp;feather[-pad*2:]=ramp[::-1]
seams=[];prev=cv2.imread(str(root/'turn-sector-07.png'))[:,-2*pad:].copy()
for i in range(n):
    src=cv2.imread(str(root/('turn-sector-%02d.png'%i)))
    assert src is not None and src.shape==(h,span+2*pad,3)
    overlap=src[:,:2*pad]
    # Reject shifted or rotated tiles by comparing their common field of view.
    a=cv2.GaussianBlur(prev,(7,7),2);b=cv2.GaussianBlur(overlap,(7,7),2)
    seams.append(round(float(np.mean(cv2.absdiff(a,b)))/255,5));prev=src[:,-2*pad:].copy()
    columns=(np.arange(span+2*pad)+i*span-pad)%w
    acc[:,columns]+=src*feather[None,:,None];weights[columns]+=feather
assert np.min(weights)>.998 and np.max(weights)<1.002
assert max(seams)<.055,seams
final=np.clip(np.round(acc/weights[None,:,None]),0,255).astype(np.uint8)
assert cv2.imwrite(str(root/'turn-master.png'),final,[cv2.IMWRITE_PNG_COMPRESSION,2])
print('Sector overlap errors',json.dumps(seams),flush=True)
