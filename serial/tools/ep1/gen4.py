import json,requests,subprocess,numpy as np,soundfile as sf,re
exec(open('tts.py').read().split("L={")[0])
def stt(f): return requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':'x'},data={'model_id':'scribe_v1','tag_audio_events':'true','timestamps_granularity':'word'},files={'file':open(f,'rb')}).json()
def db(a): return 20*np.log10(np.sqrt(np.mean(a**2))+1e-9)
L=json.load(open('lines4.json'));res={}
for k,(v,anc,t) in L.items():
    best=None
    for i in range(3):
        raw=f'm/{k}_{i}.mp3'
        if not tts(v,anc+' '+t,raw,stab=0.0): continue
        r=stt(raw);ws=[x for x in r['words'] if x['type']=='word']
        j=[n for n,x in enumerate(ws) if 'оңойд' in x['text'].lower()]
        if not j or j[-1]+1>=len(ws): print(k,i,'noanc',r['text'][:80]);continue
        j=j[-1]; ev=' '.join(x['text'] for x in r['words'] if x['type']=='audio_event' and x['start']>=ws[j]['end']-0.1)
        subprocess.run(['ffmpeg','-y','-v','0','-i',raw,'-ar','22050','-ac','1','_p.wav']);a,sr=sf.read('_p.wav')
        ln=a[int(ws[j+1]['start']*sr):int(ws[-1]['end']*sr)];w=int(.4*sr)
        pk=max(db(ln[s:s+w]) for s in range(0,max(1,len(ln)-w),w//2))
        txt=r['text'].split(ws[j]['text'],1)[-1]
        sc=pk+(4 if re.search('кыйкыр|ыйла|бакыр|ыйл|солук|shout|cry|sob|scream',ev.lower()) else 0)
        print(k,i,round(pk,1),ev,'|',txt.strip()[:90])
        if best is None or sc>best[0]: best=(sc,raw,ws[j]['end'],ws[j+1]['start'],ws[-1]['end'])
    res[k]=best
json.dump(res,open('best4.json','w'),ensure_ascii=False)
