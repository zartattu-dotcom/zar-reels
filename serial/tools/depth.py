import sys,numpy as np,onnxruntime as ort,cv2
s=ort.InferenceSession('/tmp/depth/da.onnx',providers=['CPUExecutionProvider'])
im=cv2.imread(sys.argv[1])[:,:,::-1].astype(np.float32)/255
H,W=im.shape[:2]
x=cv2.resize(im,(518,518*H//W//14*14))
x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
x=x.transpose(2,0,1)[None].astype(np.float32)
d=s.run(None,{s.get_inputs()[0].name:x})[0][0]
d=cv2.resize(d,(W,H)); d=(d-d.min())/(d.max()-d.min()+1e-6)
np.save(sys.argv[2],d.astype(np.float32)); cv2.imwrite(sys.argv[2]+'.png',(d*255).astype(np.uint8))
