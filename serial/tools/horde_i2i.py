import json,sys,time,urllib.request,base64,io
from PIL import Image
H={'apikey':'0000000000','Content-Type':'application/json','Client-Agent':'zar-test:1:anon'}
def req(u,d=None,m='GET'):
    r=urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers=H,method=m)
    return json.load(urllib.request.urlopen(r,timeout=90))
src,prompt,model,out,den=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],float(sys.argv[5])
im=Image.open(src).convert('RGB'); W,Hh=im.size; tw=int(Hh*448/704)
im=im.crop(((W-tw)//2,0,(W-tw)//2+tw,Hh)).resize((448,704),Image.LANCZOS)
b=io.BytesIO(); im.save(b,'WEBP',quality=95)
p={"prompt":prompt,"params":{"width":448,"height":704,"steps":30,"cfg_scale":7,"sampler_name":"k_dpmpp_2m","karras":True,"denoising_strength":den,"n":1},"models":[model],"source_image":base64.b64encode(b.getvalue()).decode(),"source_processing":"img2img","r2":True,"slow_workers":True}
for k in range(20):
    try: j=req('https://stablehorde.net/api/v2/generate/async',p,'POST');break
    except urllib.error.HTTPError as e: print(e.read()[:200],flush=True);time.sleep(20)
i=j['id'];print(j,flush=True);t=time.time()
while True:
    s=req('https://stablehorde.net/api/v2/generate/check/'+i)
    if s['done']:break
    if s.get('faulted') or time.time()-t>2400: print('fail',s);sys.exit(1)
    time.sleep(10)
g=req('https://stablehorde.net/api/v2/generate/status/'+i)['generations'][0];print(g['model'],int(time.time()-t),flush=True)
urllib.request.urlretrieve(g['img'],out)
