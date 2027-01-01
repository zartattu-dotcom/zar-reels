import sys,json,mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
o=vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/tmp/anim/face_landmarker.task'),num_faces=2)
det=vision.FaceLandmarker.create_from_options(o)
img=mp.Image.create_from_file(sys.argv[1]);r=det.detect(img)
W,H=img.width,img.height
out=[]
for f in r.face_landmarks:
    P=lambda i:[f[i].x*W,f[i].y*H]
    out.append({'mouthL':P(61),'mouthR':P(291),'lipTop':P(13),'lipBot':P(14),'upperLipOut':P(0),'lowerLipOut':P(17),'chin':P(152),
     'eyeL':{'top':P(159),'bot':P(145),'l':P(33),'r':P(133)},'eyeR':{'top':P(386),'bot':P(374),'l':P(362),'r':P(263)},'nose':P(1)})
print(json.dumps(out))
