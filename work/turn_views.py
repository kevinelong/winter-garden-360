from pathlib import Path
import cv2,numpy as np,math,sys
from PIL import Image,ImageDraw
from turn_motion import pitch_at
root=Path(__file__).parent
def uv_for_camera(width,height,source_width,source_height,low=-90,high=90,pitch=.31):
    xs=(np.arange(width,dtype=np.float32)+.5-width/2)/width*(960/770)
    ys=(height/2-np.arange(height,dtype=np.float32)-.5)/width*(960/770)
    xx,zz=np.meshgrid(xs,ys)
    forward=np.cos(pitch)-zz*np.sin(pitch);up=np.sin(pitch)+zz*np.cos(pitch)
    longitude=np.arctan2(xx,forward);latitude=np.arctan2(up,np.sqrt(xx*xx+forward*forward))
    uu=source_width*(.5+longitude/(2*np.pi))-.5
    vv=source_height*(high-latitude*180/np.pi)/(high-low)-.5
    return uu.astype('float32'),vv.astype('float32')
if __name__=='__main__':
    tag=sys.argv[1];im=cv2.imread(str(root/('turn-'+tag+'.png')))
    lo,hi=(-25,65) if tag=='master' else (-90,90);uu,vv=uv_for_camera(390,390,im.shape[1],im.shape[0],lo,hi)
    tiles=Image.new('RGB',(390*4,414*2),(25,23,22));dr=ImageDraw.Draw(tiles)
    for i in range(8):
        uu,vv=uv_for_camera(390,390,im.shape[1],im.shape[0],lo,hi,pitch_at(i*1080/8) if tag!='survey' else .31)
        tile=cv2.remap(im,uu+i*im.shape[1]/8,vv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        xx=(i%4)*390;yy=(i//4)*414
        tiles.paste(Image.fromarray(cv2.cvtColor(tile,cv2.COLOR_BGR2RGB)),(xx,yy));dr.text((xx+5,yy+391),str(i*45)+' degrees',fill='white')
    tiles.save(root/('turn-views-'+tag+'.jpg'),quality=91)
