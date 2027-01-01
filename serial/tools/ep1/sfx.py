import requests,sys
def sg(text,out,d):
    r=requests.post('https://api.elevenlabs.io/v1/sound-generation',headers={'xi-api-key':'x'},json={'text':text,'duration_seconds':d,'prompt_influence':0.5})
    print(out,r.status_code,r.text[:200] if r.status_code!=200 else '');
    if r.status_code==200: open(out,'wb').write(r.content)
sg('heartbeat, slow heavy single heartbeats, cinematic, dramatic, low thump','sfx/heart.mp3',8)
sg('cinematic impact hit with reverse whoosh swell, dramatic trailer','sfx/hit.mp3',3)
sg('car driving on mountain road, interior of small van, soft engine hum, calm','sfx/road.mp3',10)
sg('wedding banquet hall crowd applause and cheering, festive','sfx/clap.mp3',6)
sg('cardboard cake box falling on wooden floor, soft thud','sfx/box.mp3',2)
sg('soft whoosh transition','sfx/whoosh.mp3',1.5)
sg('cozy bakery kitchen ambience, oven humming, soft clatter of trays','sfx/bakery.mp3',10)
sg('busy banquet hall ambience, people chatting softly, glasses clinking','sfx/hall.mp3',10)
r=requests.post('https://api.elevenlabs.io/v1/music',headers={'xi-api-key':'x'},json={'prompt':'Emotional cinematic drama score for a short animated film, instrumental, no vocals. Starts tender and warm: soft solo piano with light strings, nostalgic, gentle. Slowly builds tension with pulsing low strings. Around 40 seconds rises to an intense emotional climax with full strings and deep drums. Ends abruptly into quiet suspense with a single sustained low note. Smooth, continuous, no sudden genre changes.','music_length_ms':62000},timeout=600)
print('music',r.status_code,r.text[:200] if r.status_code!=200 else '')
if r.status_code==200: open('sfx/music.mp3','wb').write(r.content)
