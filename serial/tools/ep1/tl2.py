import numpy as np,soundfile as sf,json,subprocess,re
SR=44100;D=74.5
W=json.load(open('lines2_cut.json'));S=json.load(open('starts2.json'))
SPK={'own':'own','erm_ok':'erm','own2':'own','erm_road':'erm','host':'host','erm_nerv':'erm','guest':'guest','erm_see':'erm','aiz_who':'aiz','aiz':'aiz','erm_who':'erm'}
def load(f):
    subprocess.run(['ffmpeg','-y','-v','0','-i',f,'-ar',str(SR),'-ac','1','/tmp/e1/_t.wav']);a,_=sf.read('/tmp/e1/_t.wav');return a
tr={k:np.zeros(int(SR*D)) for k in set(SPK.values())}
def put(k,f,t):
    a=load(f);i=int(t*SR);tr[k][i:i+len(a)]+=a[:len(tr[k])-i]
put('aiz','flash2.wav',0.3)
for k,t in S.items(): put(SPK[k],W[k][0],t)
sf.write('voice2.wav',sum(tr.values()),SR)
env={}
for k,a in tr.items():
    n=int(D*30);hop=SR//30;e=np.array([np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)) for j in range(n)])
    e=e/np.percentile(e[e>0.005],90);e=np.clip(e,0,1.2);e=np.where(e<0.08,0,e);e=np.convolve(e,[0.25,0.5,0.25],'same')
    env[k]=[round(float(x),2) for x in e]
open('/mnt/project-files/zar-agent/serial/ep1/env.js','w').write('window.ENV='+json.dumps(env)+';')
KEY=['кайдасың','торт','балам','даяр','кулпунай','жеткирем','абайла','бай','тыйын','апамдан','кайра','он','коноктор','бактылуу','келин','жүрөгүм','сезилди','сулуу','турмушка','мүмкүн','айжан','чакырды','тирүүсүңбү','өлдү','өлгөнсүң','ким','эрмек','кудалар','эч']
TXT=json.load(open('lines2.json'))
subs=[]
def chunks(k,t0,words,endt):
    # words: [(text,start)] ; use original text tokens for proper spelling
    orig=TXT[k][1].split()
    toks=[w for w,_ in words]; st=[x for _,x in words]
    if len(orig)==len(toks): toks=orig
    i=0
    while i<len(toks):
        j=i;L=0
        while j<len(toks) and (j-i<6) and L+len(toks[j])<34:
            L+=len(toks[j])+1;j+=1
            if re.search(r'[.!?…]$',toks[j-1]) and j-i>=2: break
        a=t0+st[i]; b=t0+(st[j] if j<len(toks) else endt)-0.02
        ch=toks[i:j]; hi=-1
        for kw in KEY:
            for m,w in enumerate(ch):
                if re.sub(r'[^\w]','',w.lower())==kw: hi=m;break
            if hi>=0:break
        p1=' '.join(ch[:hi])+' ' if hi>0 else ''; kw=ch[hi] if hi>=0 else ''; p2=(' '+' '.join(ch[hi+1:])) if hi>=0 and hi<len(ch)-1 else ('' if hi>=0 else ' '.join(ch))
        m=re.match(r'^(\w+)(.*)$',kw)
        if m: kw,p2=m.group(1),m.group(2)+p2
        if len(ch)==1 and subs and not hi>=0 and subs[-1][4].strip() and subs[-1][0]>=t0-0.01:
            subs[-1][1]=round(b,2); subs[-1][4]+=' '+ch[0]
        else: subs.append([round(a,2),round(b,2),p1,kw,p2])
        i=j
subs.append([0.3,2.7,'Сен… сен ','өлгөнсүң',' да!'])
for k,t in S.items(): chunks(k,t,W[k][2],W[k][1]-0.2)
subs.sort(key=lambda x:x[0])
for i,x in enumerate(subs):
    nx=subs[i+1][0] if i+1<len(subs) else 999
    x[1]=round(max(x[1],min(x[0]+1.0,nx-0.05)),2)
js='const SUBS='+json.dumps(subs,ensure_ascii=False)+';'
h=open('/mnt/project-files/zar-agent/serial/ep1/ep1.html').read()
a=h.index('const SUBS=');b=h.index('function wrap')
h=h[:a]+js+'\n'+h[b:]
open('/mnt/project-files/zar-agent/serial/ep1/ep1.html','w').write(h)
for x in subs: print(x)
