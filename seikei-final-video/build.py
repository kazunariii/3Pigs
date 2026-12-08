import os, sys, json, subprocess, wave, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from script import CH, READ
DIC='/var/lib/mecab/dic/open-jtalk/naist-jdic'
V={'H':(os.path.join(HERE,'..','voices','tohoku-f01-happy.htsvoice'),['-r','1.05','-fm','1.5','-a','0.55']),
   'S':('/usr/share/hts-voice/nitech-jp-atr503-m001/nitech_jp_atr503_m001.htsvoice',['-r','1.08','-fm','7','-a','0.5'])}
W=os.environ['WORK']; os.makedirs(W,exist_ok=True); SR=48000
keys=sorted(READ,key=len,reverse=True)
def tts(sp,t,name):
    for k in keys: t=t.replace(k,READ[k])
    tx=f'{W}/{name}.txt'; w=f'{W}/{name}.wav'; open(tx,'w').write(t+'\n')
    subprocess.run(['open_jtalk','-x',DIC,'-m',V[sp][0],*V[sp][1],'-ow',w,tx],check=True)
    r=wave.open(w); a=np.frombuffer(r.readframes(r.getnframes()),np.int16).astype(np.float32); assert r.getframerate()==SR
    return a/ (np.abs(a).max()+1)*0.8
def sil(s): return np.zeros(int(SR*s),np.float32)
def chime():
    t=np.arange(int(SR*.5))/SR; e=np.exp(-t*7)
    return 0.25*(np.sin(2*np.pi*1046*t)*e+np.where(t>.12,np.sin(2*np.pi*1568*(t-.12))*np.exp(-(t-.12)*7),0))
parts=sorted(set(c['part'] for c in CH))
for P in parts:
    chs=[c for c in CH if c['part']==P]; segs=[]; audio=[]; n=0
    for ci,c in enumerate(chs):
        base=dict(no=('はじめに' if ci==0 else f'第{ci}章'),title=c['title'],tag=c['tag'],board=c['board'],key=f'{P}_{ci}')
        if ci>0:
            a=np.concatenate([chime(),sil(1.0)]); audio.append(a); segs.append(dict(base,sp='N',text=c['title'],dur=len(a)/SR))
        last=''
        for li,ln in enumerate(c['lines']):
            if ln[0]=='P':
                for k in range(ln[1],0,-1):
                    a=sil(1.0); audio.append(a); segs.append(dict(base,sp='P',text=last,cnt=str(k),dur=1.0))
                continue
            a=np.concatenate([tts(ln[0],ln[1],f'p{P}_{ci}_{li}'),sil(0.4)]); audio.append(a)
            segs.append(dict(base,sp=ln[0],text=ln[1],dur=len(a)/SR)); last=ln[1]
    a=np.concatenate(audio); a=(np.clip(a,-1,1)*32767).astype(np.int16)
    w=wave.open(f'{W}/part{P}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes()); w.close()
    json.dump(segs,open(f'{W}/part{P}.json','w'),ensure_ascii=False)
    print('part',P,len(segs),'segs',round(len(a)/SR/60,1),'min')
