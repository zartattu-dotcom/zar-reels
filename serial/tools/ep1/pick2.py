import librosa,numpy as np,glob,json,requests,re
def stt(f): return requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':'x'},data={'model_id':'scribe_v1','timestamps_granularity':'word'},files={'file':open(f,'rb')}).json()
keys=['own','erm_ok','own2','erm_road','host','erm_nerv','guest','erm_see','aiz_who','aiz','erm_who']
C={k:glob.glob(f'k/{k}_[0-9]_raw.mp3')+glob.glob(f'm/{k}_[0-9].mp3') for k in keys}
C['aiz']+=glob.glob('m/cmp_eleven_v4_*.mp3')
res={}
for k,fs in C.items():
    best=None
    for f in fs:
        r=stt(f);ws=[x for x in r['words'] if x['type']=='word']
        j=[n for n,x in enumerate(ws) if 'оңойд' in x['text'].lower()]
        if not j or j[-1]+1>=len(ws) or not re.search('[а-яө]',r['text'].split(ws[j[-1]]['text'])[-1].lower()): continue
        j=j[-1];s0=ws[j+1]['start'];e0=ws[-1]['end']
        y,sr=librosa.load(f,sr=16000,offset=s0,duration=e0-s0)
        f0,_,_=librosa.pyin(y,fmin=70,fmax=750,sr=sr);f0=f0[~np.isnan(f0)]
        med=float(np.median(f0)) if len(f0) else 0
        print(k,f,int(med),'|',' '.join(x['text'] for x in ws[j+1:])[:70])
        if best is None or med>best[0]: best=(med,f,ws[j]['end'],s0,e0)
    res[k]=best
json.dump(res,open('pick4.json','w'))
