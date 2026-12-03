import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from script import PARTS
DIC='/var/lib/mecab/dic/open-jtalk/naist-jdic'
VOICE=os.environ.get('VOICE',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','voices','tohoku-f01-happy.htsvoice'))
work=os.environ.get('WORK','/tmp/tts_wav_'+str(os.getpid())); os.makedirs(work,exist_ok=True)
out=sys.argv[1]
def sil(path,sec):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',str(sec),'-c:a','pcm_s16le',path],check=True)
sil(f'{work}/s_short.wav',0.35); sil(f'{work}/s_long.wav',0.9)
finals=[]
for name,text in PARTS.items():
    files=[]; i=0
    for para in [p.strip() for p in text.strip().split('\n\n') if p.strip()]:
        for sent in [s for s in re.split(r'(?<=。)',para) if s.strip()]:
            i+=1; t=f'{work}/{name}_{i:03d}.txt'; w=f'{work}/{name}_{i:03d}.wav'
            open(t,'w').write(sent.strip()+'\n')
            subprocess.run(['open_jtalk','-x',DIC,'-m',VOICE,'-r','1.05','-fm','1.5','-a','0.55','-ow',w,'-ot',w+'.trc',t],check=True)
            files+= [w,f'{work}/s_short.wav']
        files.append(f'{work}/s_long.wav')
    lst=f'{work}/{name}.list'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
    mp3=f'{out}/{name}.mp3'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-af','aresample=44100,loudnorm=I=-16:TP=-1.5','-ac','1','-c:a','libmp3lame','-b:a','64k',mp3],check=True)
    finals.append(mp3); print(name,'done')
import sys as _s
if 0: pass

for f in sorted(os.listdir(out)):
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{out}/{f}'],capture_output=True,text=True).stdout.strip()
    print(f, round(float(d)/60,1),'min')
lst=f'{work}/all.list'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in finals))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-c','copy',f'{out}/lecture_full.mp3'],check=True)
