# Оживление портрета: рот по громкости голоса, моргание, лёгкое покачивание, наезд камеры.
# python3 panim.py spec.json   spec: {image, lm (json из lm.py, индекс лица), audio, out, dur, fps, zoom:[z0,z1], pan:[[x0,y0],[x1,y1]], talk:[[t0,t1],...], face:0}
import json,sys,subprocess,numpy as np,cv2,wave
S=json.load(open(sys.argv[1]))
img=cv2.imread(S['image']).astype(np.float32)
H0,W0=img.shape[:2]
L=json.load(open(S['lm']))[S.get('face',0)] if S.get('lm') else None
fps=S.get('fps',30);dur=S['dur'];N=int(dur*fps)
OW,OH=S.get('size',[1080,1920])
# --- огибающая голоса
env=np.zeros(N)
if S.get('audio'):
    w=wave.open(S['audio']);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
    if w.getnchannels()==2:a=a[::2]
    hop=sr//fps
    for i in range(N):
        seg=a[i*hop:(i+1)*hop]
        env[i]=np.sqrt(np.mean(seg**2)) if len(seg) else 0
    env/=max(np.percentile(env,95),1)
    env=np.clip((env-0.12)/0.88,0,1)
    talk=S.get('talk')
    if talk:
        m=np.zeros(N)
        for t0,t1 in talk:m[int(t0*fps):int(t1*fps)]=1
        env*=m
    # сглаживание и «слоги»
    k=np.array([.25,.5,.25]);env=np.convolve(env,k,'same')
if L:
  mw=np.hypot(*(np.array(L['mouthR'])-L['mouthL']))
else:
  mw=1
mc=((np.array(L['mouthL'])+L['mouthR'])/2) if L else np.array([0.,0.]);
if L: mc[1]=L['lipTop'][1]
maxOpen=mw*0.32
yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32); yy=yy.astype(np.float32); xx=xx.astype(np.float32)
# веса для смещения нижней челюсти
dx=(xx-mc[0])/(mw*0.95); dyb=(yy-mc[1])
chin=L['chin'][1] if L else 0
wjaw=np.exp(-dx**2*1.6)*np.clip(dyb/(mw*0.08),0,1)*np.clip(1-(yy-chin)/(mw*0.9),0,1)
wup=np.exp(-dx**2*2.2)*np.exp(-np.clip(-dyb,0,None)/(mw*0.18))*(dyb<0)
# моргание
rng=np.random.default_rng(S.get('seed',1))
blinks=[];t=rng.uniform(0.6,1.6)
while t<dur: blinks.append(t);t+=rng.uniform(2.2,4.5)
def blinkamt(t):
    v=0
    for b in blinks:
        d=t-b
        if 0<=d<0.18: v=max(v,np.sin(d/0.18*np.pi))
    return v
def eyelid(fr,E,amt):
    if amt<=0.02:return
    l=np.array(E['l']);r=np.array(E['r']);top=np.array(E['top']);bot=np.array(E['bot'])
    c=(l+r)/2; ew=np.hypot(*(r-l))/2*1.25; eh=max(abs(bot[1]-top[1]),ew*0.35)*0.85
    ang=np.degrees(np.arctan2(r[1]-l[1],r[0]-l[0]))
    sx,sy=int(c[0]),int(top[1]-eh*0.75)
    col=np.median(fr[max(sy-2,0):sy+3,max(sx-int(ew*0.4),0):sx+int(ew*0.4)].reshape(-1,3),0)
    mask=np.zeros(fr.shape[:2],np.float32)
    cy=c[1]-eh*(1-amt)*0.9
    cv2.ellipse(mask,(int(c[0]),int(cy)),(int(ew),int(max(eh*amt,1))),ang,0,360,1,-1)
    mask=cv2.GaussianBlur(mask,(0,0),max(ew*0.12,1.5))[...,None]
    shade=col*0.97
    fr[:]=fr*(1-mask)+shade*mask
    # ресничная линия
    if amt>0.7:
        cv2.ellipse(fr,(int(c[0]),int(c[1]+eh*0.15)),(int(ew*0.95),int(eh*0.25)),ang,10,170,(35,30,30),2,cv2.LINE_AA)
DP=np.load(S['depth']).astype(np.float32) if S.get('depth') else None
PAR=S.get('parallax',[14,4])
z0,z1=S.get('zoom',[1.0,1.06]);pan=S.get('pan',[[0.5,0.45],[0.5,0.45]])
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(fps),'-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',S['out']],stdin=subprocess.PIPE)
op=0
for i in range(N):
    t=i/fps
    target=env[i];op+= (target-op)*0.6
    o=op*maxOpen if L else 0
    mx=xx; my=(yy-(wjaw*o)+(wup*o*0.18)).astype(np.float32) if (L and o>0.3) else yy
    if DP is not None:
        pp=i/max(N-1,1); ee=pp*pp*(3-2*pp)-0.5
        mx=(xx-PAR[0]*ee*2*(DP-0.5)).astype(np.float32); my=(my-PAR[1]*ee*2*(DP-0.5)).astype(np.float32)
    fr=cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) if ((L and o>0.3) or DP is not None) else img.copy()
    if o>1.0:
        # тёмная полость рта
        mask=np.zeros((H0,W0),np.float32)
        cx,cy=int(mc[0]),int(mc[1]+o*0.45)
        cv2.ellipse(mask,(cx,cy),(int(mw*0.36),int(o*0.5)),0,0,360,1,-1)
        mask=cv2.GaussianBlur(mask,(0,0),max(o*0.12,1.2))[...,None]
        inner=np.zeros_like(fr);inner[:]=(40,34,78)
        # зубы сверху
        tm=np.zeros((H0,W0),np.float32)
        cv2.ellipse(tm,(cx,int(mc[1]+o*0.12)),(int(mw*0.24),int(max(o*0.12,1))),0,0,360,1,-1)
        tm=cv2.GaussianBlur(tm,(0,0),1.2)[...,None]
        inner=inner*(1-tm)+np.array([175,185,200],np.float32)*tm
        fr=fr*(1-mask)+inner*mask
    b=blinkamt(t)
    if L: eyelid(fr,L['eyeL'],b);eyelid(fr,L['eyeR'],b)
    # камера: наезд + покачивание головы (всего кадра) + дыхание
    p=i/max(N-1,1); e=p*p*(3-2*p)
    z=z0+(z1-z0)*e
    px=pan[0][0]+(pan[1][0]-pan[0][0])*e; py=pan[0][1]+(pan[1][1]-pan[0][1])*e
    rot=(0.35*np.sin(t*1.1)+0.25*np.sin(t*2.3+1))*(1 if L else 0.3)*S.get('sway',1)
    sc=max(OW/W0,OH/H0)*z
    # перенос так, чтобы точка (px,py) была в центре
    cxs,cys=px*W0,py*H0
    M=cv2.getRotationMatrix2D((cxs,cys),rot,sc); M[0,2]+=OW/2-cxs; M[1,2]+=OH/2-cys+1.5*np.sin(t*1.6)
    out=cv2.warpAffine(np.clip(fr,0,255).astype(np.uint8),M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    ff.stdin.write(out.tobytes())
ff.stdin.close();ff.wait()
