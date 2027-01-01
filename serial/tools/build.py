# Сборка серии из кадров: python3 build.py
import json,subprocess,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
W='/tmp/s1c/'; A='/tmp/anim/'
def sh(c): subprocess.run(c,shell=True,check=True)
def dur(f): return float(subprocess.check_output(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {f}",shell=True))
LOGO=Image.open('/mnt/project-files/zar-agent/assets/logo_brown.png').convert('RGBA')
def logo(color=None,w=100):
    l=LOGO.copy()
    if color:
        a=l.split()[3]; s=Image.new('RGBA',l.size,color); s.putalpha(a); l=s
    return l.resize((w,int(w*l.height/l.width)),Image.LANCZOS)
def prep(name,overlays=()):
    """webp -> jpg + наложения (логотип/надпись), возвращает путь"""
    src=W+name+'.webp'; im=Image.open(src).convert('RGB')
    if im.width<900:
        up=W+name+'_up.jpg'
        if not os.path.exists(up):
            im.save(W+name+'_src.png'); sh(f"python3 -I /tmp/up/up.py {W}{name}_src.png {up} 1080")
        im=Image.open(up).convert('RGB')
    elif im.width!=1080:
        im=im.resize((1080,int(im.height*1080/im.width)),Image.LANCZOS)
    im=im.convert('RGBA')
    for ov in overlays:
        im.alpha_composite(ov[0],ov[1])
    p=W+name+'.jpg'; im.convert('RGB').save(p,quality=95); return p
def lm(img):
    out=img[:-4]+'_lm.json'
    sh(f"python3 -I {A}lm.py {img} 2>/dev/null > {out}")
    d=json.load(open(out)); return out if d else None
CFG=json.load(open(W+'shots.json'))
clips=[];t=0;voices=[];subs=[];sfx=[]
for i,s in enumerate(CFG['shots']):
    img=prep(s['img'],[(eval(o['make']),tuple(o['at'])) for o in s.get('over',[])])
    d=s['dur']
    sh(f"python3 -I /tmp/depth/depth.py {img} {img[:-4]}_d.npy")
    spec={"image":img,"out":f"{W}out/c{i:02d}.mp4","dur":d,"zoom":s.get('zoom',[1.0,1.08]),"pan":s.get('pan',[[0.5,0.45],[0.5,0.45]]),"seed":i,"sway":s.get('sway',1),"depth":img[:-4]+'_d.npy',"parallax":s.get('par',[16,5])}
    if s.get('voice'):
        v=W+s['voice']+'.wav'; off=s.get('voff',0.25)
        sh(f"ffmpeg -v error -y -i {v} -af adelay={int(off*1000)} -ar 48000 -ac 1 {W}out/v{i:02d}.wav")
        spec['audio']=f"{W}out/v{i:02d}.wav"
        if s.get('face',True):
            L=lm(img)
            if L: spec['lm']=L
        voices.append((t+off,v,s.get('vgain',1.0)))
        if s.get('sub'): subs.append((t+off-0.05,t+off+dur(v)+0.15,s['sub']))
    elif s.get('face') and s.get('blink',True):
        L=lm(img)
        if L: spec['lm']=L
    for f in s.get('sfx',[]): sfx.append((t+f[1],W+'sfx_'+f[0]+'.mp3',f[2]))
    json.dump(spec,open(f"{W}out/s{i:02d}.json",'w'))
    sh(f"python3 -I {A}panim.py {W}out/s{i:02d}.json")
    clips.append(spec['out']); t+=d
total=t
# финальная карточка
last=clips[-1]
sh(f"ffmpeg -v error -y -sseof -0.1 -i {last} -frames:v 1 {W}out/last.png")
bg=Image.open(W+'out/last.png').convert('RGB').filter(ImageFilter.GaussianBlur(18))
bg=Image.blend(bg,Image.new('RGB',bg.size,(10,8,6)),0.55)
dr=ImageDraw.Draw(bg); F=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',84)
txt=CFG['end']; tw=dr.textlength(txt,font=F); dr.text(((1080-tw)/2,880),txt,font=F,fill=(255,255,255))
lg=logo((255,255,255),220); bg.paste(lg,((1080-lg.width)//2,1040),lg)
bg.save(W+'out/end.png')
ED=3.0
sh(f"ffmpeg -v error -y -loop 1 -i {W}out/end.png -t {ED} -vf \"scale=1080:1920,format=yuv420p\" -r 30 -c:v libx264 -crf 17 {W}out/end.mp4")
clips.append(W+'out/end.mp4'); total+=ED
open(W+'out/list.txt','w').write(''.join(f"file '{c}'\n" for c in clips))
sh(f"ffmpeg -v error -y -f concat -safe 0 -i {W}out/list.txt -c copy {W}out/video.mp4")
# субтитры
def ts(x): h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h}:{m:02d}:{s:05.2f}"
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Liberation Sans,62,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,1,0,0,0,100,100,0,0,1,3,3,2,90,90,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for a,b,x in subs: ass+=f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{{\\blur2\\fad(80,80)}}{x}\n"
open(W+'out/subs.ass','w').write(ass)
# звук: голоса + эффекты + музыка с приглушением под голосом
inp=[];flt=[];k=0
for st,f,g in voices:
    inp.append(f"-i {f}"); flt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,volume={g},adelay={int(st*1000)}:all=1[v{k}]"); k+=1
nv=k
for st,f,g in sfx:
    inp.append(f"-i {f}"); flt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,volume={g},adelay={int(st*1000)}:all=1[v{k}]"); k+=1
inp.append(f"-i {CFG['music']}"); mi=k
vo=''.join(f"[v{j}]" for j in range(nv)); fx=''.join(f"[v{j}]" for j in range(nv,k))
flt.append(f"{vo}amix=inputs={nv}:normalize=0,apad,atrim=0:{total},asplit=2[vox][key]")
flt.append(f"{fx}amix=inputs={k-nv}:normalize=0,apad,atrim=0:{total}[fx]")
flt.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:{total},volume={CFG.get('mvol',0.5)},afade=t=in:d=0.6,afade=t=out:st={total-2.2}:d=2.2[mus0]")
flt.append("[mus0][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[mus]")
flt.append("[vox][fx][mus]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aformat=channel_layouts=stereo[a]")
open(W+'out/af.txt','w').write(';'.join(flt))
sh(f"ffmpeg -v error -y {' '.join(inp)} -filter_complex_script {W}out/af.txt -map \"[a]\" -ar 48000 {W}out/audio.wav")
sh(f"ffmpeg -v error -y -i {W}out/video.mp4 -i {W}out/audio.wav -vf \"ass={W}out/subs.ass,fade=in:0:9\" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart {W}out/episode.mp4")
print('total',total)
