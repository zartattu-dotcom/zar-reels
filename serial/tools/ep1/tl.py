import numpy as np,soundfile as sf,json,subprocess
SR=44100;D=60.0
def load(f):
    subprocess.run(['ffmpeg','-y','-v','0','-i',f,'-ar',str(SR),'-ac','1','/tmp/e1/_t.wav']);a,_=sf.read('/tmp/e1/_t.wav');return a
V=[('aiz','flash.wav',0.3),('own','f/own_0.wav',4.6),('erm','f/erm_ok_0.wav',10.5),('erm','f/erm_road_1.wav',14.4),('host','f/host_0.wav',22.3),('erm','f/erm_nerv_2.wav',26.7),('erm','f/erm_wh_0.wav',38.8),('aiz','f/aiz_0.wav',43.8)]
tr={k:np.zeros(int(SR*D)) for k in ['erm','aiz','own','host']}
for k,f,t in V:
    a=load(f);i=int(t*SR);tr[k][i:i+len(a)]+=a[:len(tr[k])-i]
voice=sum(tr.values());sf.write('voice.wav',voice,SR)
env={}
for k,a in tr.items():
    n=int(D*30);hop=SR//30;e=np.array([np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)) for j in range(n)])
    e=e/(np.percentile(e[e>0.005],90) if (e>0.005).any() else 1);e=np.clip(e,0,1.2)
    e=np.where(e<0.08,0,e);e=np.convolve(e,[0.25,0.5,0.25],'same')
    env[k]=[round(float(x),2) for x in e]
open('/mnt/project-files/zar-agent/serial/ep1/env.js','w').write('window.ENV='+json.dumps(env)+';')
print({k:len(v) for k,v in env.items()})
