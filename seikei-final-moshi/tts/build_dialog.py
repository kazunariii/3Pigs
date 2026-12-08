import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dialog import INTRO, D, OUTRO, READ
DIC='/var/lib/mecab/dic/open-jtalk/naist-jdic'
HERE=os.path.dirname(os.path.abspath(__file__))
V={'H':(os.path.join(HERE,'..','..','voices','tohoku-f01-happy.htsvoice'),['-r','1.05','-fm','1.5','-a','0.55']),
   'S':('/usr/share/hts-voice/nitech-jp-atr503-m001/nitech_jp_atr503_m001.htsvoice',['-r','1.08','-fm','7','-a','0.5'])}
work=os.environ.get('WORK','/tmp/dlg'); os.makedirs(work,exist_ok=True)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
def run(*a): subprocess.run(a,check=True)
def sil(p,s): run('ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',str(s),'-c:a','pcm_s16le',p)
sil(f'{work}/g.wav',0.35); sil(f'{work}/e.wav',0.6)
run('ffmpeg','-y','-loglevel','error','-f','lavfi','-i','sine=f=1318:d=0.12,afade=t=out:st=0.02:d=0.1','-f','lavfi','-i','sine=f=1760:d=0.22,afade=t=out:st=0.05:d=0.17',
    '-filter_complex','[0][1]concat=n=2:v=0:a=1,volume=0.25,aresample=48000','-ac','1','-c:a','pcm_s16le',f'{work}/chime.wav')
keys=sorted(READ,key=len,reverse=True)
def tts(t):
    for k in keys: t=t.replace(k,READ[k])
    return t
def build(name,lines):
    files=[]
    for i,(sp,t) in enumerate(lines):
        tx=f'{work}/{name}_{i}.txt'; w=f'{work}/{name}_{i}.wav'
        open(tx,'w').write(tts(t)+'\n')
        run('open_jtalk','-x',DIC,'-m',V[sp][0],*V[sp][1],'-ow',w,tx)
        files+=[w,f'{work}/g.wav']
    files.append(f'{work}/e.wav')
    lst=f'{work}/{name}.list'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
    wav=f'{work}/{name}_all.wav'
    run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-ac','1','-c:a','pcm_s16le',wav)
    run('ffmpeg','-y','-loglevel','error','-i',wav,'-ac','1','-c:a','libmp3lame','-b:a','48k',f'{out}/{name}.mp3')
    return wav
build('intro',INTRO); build('outro',OUTRO)
for k,lines in D.items(): build('q'+k,lines); print(k,end=' ',flush=True)
json.dump({'intro':INTRO,'outro':OUTRO,'q':D},open(os.path.join(HERE,'..','dialog.json'),'w'),ensure_ascii=False)
print('\nok')
