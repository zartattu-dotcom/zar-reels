import sys,json,requests
def tts(vid,text,out,stab=0.35,model='eleven_v4',lang='ky'):
    r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128',headers={'xi-api-key':'x'},
      json={'text':text,'model_id':model,'language_code':lang,'voice_settings':{'stability':stab,'similarity_boost':0.8,'style':0.5,'use_speaker_boost':True,'speed':1.15}},timeout=120)
    if r.status_code!=200: print(out,r.status_code,r.text[:300]); return False
    open(out,'wb').write(r.content); return True
E='5nrESdnQFk8ioWUNBT67';A='F7SOMiJ3vA0KgxqVJDCG';O='1qGK8vEXT1ZbVsMVwOOW';H='EXrioWz95lYQFbkrU375'
L={
'own':(O,"[shouting] Эрмек! Ой, Эрмек! Тойго торт, тез! [laughs] Кечикпе, балам!"),
'erm_ok':(E,"[laughs] Жарайт, агай! [exhales] Уф…"),
'erm_road':(E,"[sighs] Он жыл… айылга кайтпадым. [sad] Ах… апамдан башка… эч кимим жок."),
'host':(H,"[excited] Урматтуу коноктор! Ой-ой… келин келе жатат!"),
'erm_nerv':(E,"[nervous] Уй… [breathing] эмнегедир колум титиреп жатат…"),
'erm_wh':(E,"[whispers] Айжан?.."),
'aiz':(A,"[gasps] Эрмек?.. [shaky breath] Сен… сен өлгөнсүң да!"),
'erm_oh':(E,"[gasps] Ох…"),
}
for k,(v,t) in L.items():
    for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 2):
        tts(v,t,f'v/{k}_{i}.mp3')
print('ok')
