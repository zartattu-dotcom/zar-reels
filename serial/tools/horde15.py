import json,sys,time,urllib.request
H={'apikey':'0000000000','Content-Type':'application/json','Client-Agent':'zar-test:1:anon'}
def req(u,d=None,m='GET'):
    r=urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers=H,method=m)
    return json.load(urllib.request.urlopen(r,timeout=60))
prompt,model,out=sys.argv[1],sys.argv[2],sys.argv[3]
p={"prompt":prompt,"params":{"width":448,"height":704,"steps":25,"cfg_scale":7,"sampler_name":"k_dpmpp_2m","karras":True,"n":1,**({"seed":sys.argv[4]} if len(sys.argv)>4 else {})},"models":[model],"r2":True,"slow_workers":True}
j=req('https://stablehorde.net/api/v2/generate/async',p,'POST');i=j['id'];print(j,flush=True)
t=time.time()
while True:
    s=req('https://stablehorde.net/api/v2/generate/check/'+i)
    if s['done']:break
    if s.get('faulted') or time.time()-t>2400: print('fail',s);sys.exit(1)
    time.sleep(10)
s=req('https://stablehorde.net/api/v2/generate/status/'+i)
g=s['generations'][0];print(g['model'],g.get('seed'),int(time.time()-t),flush=True)
urllib.request.urlretrieve(g['img'],out)
