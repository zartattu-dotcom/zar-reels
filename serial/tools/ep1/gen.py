import sys,requests,subprocess,json,difflib,re
exec(open('tts.py').read().split("L={")[0])
ANC="Мен кичинекей айылда чоңойдум. "
def stt(f):
    return requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':'x'},data={'model_id':'scribe_v1','tag_audio_events':'true','timestamps_granularity':'word'},files={'file':open(f,'rb')}).json()
def norm(s): return re.sub(r'[^\w]','',re.sub(r'\[.*?\]','',s.lower())).replace('е','э')
L=json.load(open(sys.argv[1]))
res={}
for k,(v,t,stab) in L.items():
    best=None
    for i in range(3):
        raw=f'g/{k}_{i}_raw.mp3'
        if not tts(v,ANC+t,raw,stab=stab): continue
        r=stt(raw); ws=[w for w in r['words'] if w['type']=='word']
        idx=[j for j,w in enumerate(ws) if 'оңойд' in w['text'].lower() or 'оңойд' in w['text'].lower()]
        if not idx: print(k,i,'no anchor',r['text']);continue
        a=ws[idx[0]]; nxt=ws[idx[0]+1]['start'] if idx[0]+1<len(ws) else a['end']+0.3
        cut=a['end']+min(0.25,(nxt-a['end'])*0.5)
        out=f'g/{k}_{i}.wav'
        subprocess.run(['ffmpeg','-y','-v','0','-ss',str(cut),'-i',raw,'-af','afade=t=in:d=0.03,silenceremove=stop_periods=1:stop_duration=0.4:stop_threshold=-45dB:start_periods=0','-ar','44100','-ac','1',out])
        rest=r['text'].split(a['text'],1)[-1]
        sim=difflib.SequenceMatcher(None,norm(rest),norm(t)).ratio()
        score=sim+(0.3 if r['language_code']=='kir' else 0)
        print(k,i,r['language_code'],round(r['language_probability'],2),round(sim,2),'|',rest.strip())
        if not best or score>best[0]: best=(score,out)
    res[k]=best[1] if best else None
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
