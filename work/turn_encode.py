from pathlib import Path
import os, subprocess, json, math
import cv2, numpy as np, imageio_ffmpeg
from turn_views import uv_for_camera
from turn_motion import pitch_at
root=Path(__file__).parent;out=root.parent/'outputs'/'Winter-Garden-360.mp4'
fps=30;count=1080;size=1440;cv2.setNumThreads(7)
im=cv2.imread(str(root/'turn-master.png'),cv2.IMREAD_COLOR)
assert im.shape==(2304,9216,3)
render_check=cv2.imread(str(root/'turn-design.png'))
ua,va=uv_for_camera(280,280,im.shape[1],im.shape[0],-25,65);ub,vb=uv_for_camera(280,280,render_check.shape[1],render_check.shape[0])
scores=[]
for k in range(8):
    ua,va=uv_for_camera(280,280,im.shape[1],im.shape[0],-25,65,pitch_at(k*count/8));ub,vb=uv_for_camera(280,280,render_check.shape[1],render_check.shape[0],pitch=pitch_at(k*count/8))
    a=cv2.remap(im,ua+im.shape[1]*k/8,va,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    b=cv2.remap(render_check,ub+render_check.shape[1]*k/8,vb,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    a=cv2.GaussianBlur(a,(7,7),2.4);b=cv2.GaussianBlur(b,(7,7),2.4)
    scores.append(round(float(np.mean(np.abs(a.astype(float)-b)))/255,4))
print('Eight-angle master comparison',scores,flush=True)
assert max(scores)<.075, 'Master panorama disagrees with the approved eight-angle survey'
# A 0.35-frame exposure integrates the static panorama along the yaw axis.
h,w=im.shape[:2];padded=cv2.copyMakeBorder(im,0,0,3,3,cv2.BORDER_WRAP)
im=cv2.blur(padded,(3,1))[:,3:-3];strip=np.concatenate((im,im),axis=1);del padded,im
def frame(n):
    n=n%count;uu,vv=uv_for_camera(size,size,w,h,-25,65,pitch_at(n));dx,rem=divmod(n*w,count)
    left=int(uu.min())-6;right=int(uu.max())+8
    m1,m2=cv2.convertMaps(uu-left+rem/count,vv,cv2.CV_16SC2)
    return cv2.remap(strip[:,left+dx:right+dx],m1,m2,cv2.INTER_CUBIC)
assert np.array_equal(frame(0),frame(count))
ff=imageio_ffmpeg.get_ffmpeg_exe();tmp=out.with_name('Winter-Garden-360.encoding.mp4')
args=[ff,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{size}x{size}','-framerate',str(fps),'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=limited,format=yuv420p','-c:v','libx264','-threads','8','-preset','medium','-crf','16.5','-g','90','-keyint_min','90','-sc_threshold','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=Winter Garden | A 360-degree turn','-metadata','comment=One full rotation in 1080 unique frames at 30 fps',str(tmp)]
with (root/'turn-x264.log').open('wb') as log:
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=log)
    try:
        for n in range(count):
            proc.stdin.write(frame(n).data)
            if n%180==0:print('Encoded frame',n,'of',count,flush=True)
        proc.stdin.close();assert proc.wait()==0
    except BaseException:
        if proc.poll() is None:proc.kill()
        raise
cap=cv2.VideoCapture(str(tmp));assert cap.isOpened()
assert (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))==(size,size)
assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==count and abs(cap.get(cv2.CAP_PROP_FPS)-fps)<1e-6
def get(i):
    cap.set(cv2.CAP_PROP_POS_FRAMES,i);ok,a=cap.read();assert ok;return a
seam=[]
for j in [count-3,count-2,count-1,0,1]:
    a=get(j);b=get((j+1)%count)
    seam.append(round(float(np.mean(cv2.absdiff(a,b))),3))
    mse=np.mean((a.astype(np.float32)-frame(j))**2)
    assert mse<150, 'Decoded frame diverges from camera view'
cap.release()
assert .60*np.median(seam)<seam[2]<1.55*np.median(seam)
os.replace(tmp,out)
print('VERIFIED VIDEO',json.dumps({'size':size,'frames':count,'fps':fps,'seconds':count/fps,'adjacent_frame_differences_at_wrap':seam,'bytes':out.stat().st_size}),flush=True)
