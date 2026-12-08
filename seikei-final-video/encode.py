import json, os, subprocess, sys
W=os.environ['WORK']; out=sys.argv[1]
for P,name in [(1,'期末直前_前編_司法.mp4'),(2,'期末直前_後編_行政・地方自治.mp4')]:
    segs=json.load(open(f'{W}/part{P}.json'))
    with open(f'{W}/list{P}.txt','w') as f:
        f.write('ffconcat version 1.0\n')
        for i,s in enumerate(segs): f.write(f"file 'f{P}/{i:04d}.png'\nduration {s['dur']:.4f}\n")
        f.write(f"file 'f{P}/{len(segs)-1:04d}.png'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{W}/list{P}.txt','-i',f'{W}/part{P}.wav',
      '-vf','scale=1280:720:flags=lanczos,fps=15,format=yuv420p','-c:v','libx264','-preset','slow','-tune','stillimage','-crf','26','-g','300',
      '-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-c:a','aac','-b:a','64k','-ac','1','-shortest','-movflags','+faststart',os.path.join(out,name)],check=True)
    print(name,'ok')
