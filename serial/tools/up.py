# Real-ESRGAN x4 по плиткам 64px с перекрытием: python3 up.py in out [scale_out_width]
import sys,numpy as np,onnxruntime as ort,cv2
s=ort.InferenceSession('/tmp/up/esr.onnx',providers=['CPUExecutionProvider'])
im=cv2.imread(sys.argv[1])[:,:,::-1].astype(np.float32)/255
H,W=im.shape[:2];T=64;O=8
pad=cv2.copyMakeBorder(im,O,O+T,O,O+T,cv2.BORDER_REFLECT)
out=np.zeros(((H+T)*4,(W+T)*4,3),np.float32)
step=T-2*O
for y in range(0,H,step):
    for x in range(0,W,step):
        t=pad[y:y+T,x:x+T].transpose(2,0,1)[None]
        r=s.run(None,{'input.1':t})[0][0].transpose(1,2,0)
        out[y*4:(y+step)*4,x*4:(x+step)*4]=r[O*4:(O+step)*4,O*4:(O+step)*4]
out=np.clip(out[:H*4,:W*4],0,1)
if len(sys.argv)>3:
    w=int(sys.argv[3]); out=cv2.resize(out,(w,int(H*4*w/(W*4))),interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[2],(out[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
