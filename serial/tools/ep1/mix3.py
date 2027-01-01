import subprocess
# (file, start, vol_db, trim_start, dur, fadein, fadeout)
T0=[('sfx/music.mp3',0,-13,0,60,0.5,1.5),
('sfx/hit.mp3',0,-6,0,3,0,0.5),('sfx/whoosh.mp3',2.75,-10,0,1.5,0,0.3),('sfx/whoosh.mp3',4.2,-12,0,1.5,0,0.3),
('sfx/bakery.mp3',4.4,-20,0,9.8,0.3,0.5),('sfx/road.mp3',14.2,-16,0,7.6,0.3,0.5),('sfx/hall.mp3',21.8,-22,0,10,0.3,0.5),('sfx/hall.mp3',31.8,-24,0,10,0,0.5),('sfx/hall.mp3',41.8,-26,0,8,0,1.0),
('sfx/clap.mp3',26.0,-18,0,5.5,0.2,2.0),('sfx/box.mp3',51.15,-4,0,2,0,0.3),('sfx/heart.mp3',52.5,-4,0,3.6,0,0.8),('sfx/hit.mp3',52.55,-8,0,3,0,0.6),('sfx/whoosh.mp3',55.35,-12,0,1.5,0,0.3)]
T=[('sfx/music2.mp3',0,-13,0,74.5,0.5,1.5),
('sfx/hit.mp3',0,-6,0,3,0,0.5),('sfx/whoosh.mp3',2.75,-10,0,1.5,0,0.3),('sfx/whoosh.mp3',4.0,-12,0,1.5,0,0.3),
('sfx/bakery.mp3',4.2,-20,0,10,0.3,0.1),('sfx/bakery.mp3',14.2,-20,0,4.8,0,0.5),('sfx/road.mp3',19.0,-16,0,10,0.3,0.1),('sfx/road.mp3',29.0,-16,0,2,0,0.5),('sfx/hall.mp3',31.0,-22,0,10,0.3,0.5),('sfx/hall.mp3',41,-24,0,10,0,0.5),('sfx/hall.mp3',51,-26,0,10,0,0.5),('sfx/hall.mp3',61,-27,0,5.75,0,0.01),
('sfx/clap.mp3',37.9,-18,0,5.5,0.2,2.0),('sfx/box.mp3',66.1,-4,0,2,0,0.3),('sfx/heart.mp3',67.2,-4,0,3.6,0,0.8),('sfx/hit.mp3',67.25,-8,0,3,0,0.6),('sfx/whoosh.mp3',70.15,-12,0,1.5,0,0.3)]
inp=[];fl=[]
for i,(f,st,v,ts,d,fi,fo) in enumerate(T):
    inp+=['-i',f]
    fl.append((f"[{i}:a]volume='if(between(t,66.75,67.25),0,if(between(t,67.25,68.3),(t-67.25)/1.05*0.8,1))':eval=frame," if i==0 else f"[{i}:a]")+f"aresample=44100,aformat=channel_layouts=stereo,atrim={ts}:{ts+d},asetpts=PTS-STARTPTS,afade=t=in:d={max(fi,0.01)},afade=t=out:st={max(d-fo,0)}:d={max(fo,0.01)},volume={v}dB,adelay={int(st*1000)}|{int(st*1000)}[s{i}]")
n=len(T);inp+=['-i','voice3.wav']
fl.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,volume=2dB,asplit=2[v1][v2]")
fl.append("[s0][v2]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=400[mus]")
fl.append("[mus]"+"".join(f"[s{i}]" for i in range(1,n))+f"[v1]amix=inputs={n+1}:normalize=0:duration=longest,atrim=0:74.5,loudnorm=I=-14:TP=-1:LRA=11[out]")
subprocess.run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','mix3.wav'],check=True)
print('ok')
