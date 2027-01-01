import json,subprocess,requests
P=json.load(open('pick4.json'));old=json.load(open('lines2_cut.json'))
def stt(f): return requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':'x'},data={'model_id':'scribe_v1','timestamps_granularity':'word'},files={'file':open(f,'rb')}).json()
def anc(ws): return [n for n,x in enumerate(ws) if 'ойд' in x['text'].lower() or 'оңойд' in x['text'].lower()][-1]
P['own']=[0,'k/own_2_raw.mp3']
W={}
for k,p in P.items():
    f=p[1];r=stt(f);ws=[x for x in r['words'] if x['type']=='word'];j=anc(ws)
    ae,s0,e0=ws[j]['end'],ws[j+1]['start'],ws[-1]['end']
    cut=ae+min(0.15,(s0-ae)*0.5); hard=(k=='erm_who'); end=e0+(0.08 if hard else 0.35)
    L=end-cut; D=old[k][1]; tempo=min(1.3,max(1.05,L/D))
    out=f'n_{k}.wav'
    af=f'atempo={tempo:.3f},afade=t=in:d=0.03'+('' if hard else ',areverse,afade=t=in:d=0.15,areverse')
    subprocess.run(['ffmpeg','-y','-v','0','-ss',str(cut),'-to',str(end),'-i',f,'-af',af,'-ar','44100','-ac','1',out])
    d=float(subprocess.run(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout)
    W[k]=[out,round(d,2),[(x['text'],round((x['start']-cut)/tempo,2)) for x in ws[j+1:]]]
    print(k,'old',D,'new',round(d,2),'tempo',round(tempo,2))
json.dump(W,open('lines3_cut.json','w'),ensure_ascii=False)
print(W['aiz'][2])
