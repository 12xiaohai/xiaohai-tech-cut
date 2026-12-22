"""Local editing bridge. Use the AI Cut environment and an empty project folder."""
import sys, json, subprocess as sp, shutil, argparse, os, wave, math
from pathlib import Path as P
import numpy as np
root=P(__file__).resolve().parents[1]
skills=P(os.getenv('CODEX_HOME',P.home()/'.codex'))/'skills'
a=skills/'ai-cut'; f=skills/'f-remotion/scripts'
sys.path.insert(0,str(a/'scripts'))
import runtime as rt
rt.activate()
os.environ['PATH']=rt.env_path()
def run(*args,**kw):return sp.run(list(map(str,args)),check=True,**kw)
def py(*args,**kw):return run(sys.executable,'-X','utf8','-B',*args,**kw)
def cut(*args,**kw):return py(a/'cut',*args,**kw)
def save(name,data):P(name).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def get(name):return json.loads(P(name).read_text('utf-8-sig'))
def probe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
p=argparse.ArgumentParser()
p.add_argument('mode',choices=['prepare','render']);p.add_argument('project',type=P)
p.add_argument('--screen',type=P);p.add_argument('--mic',type=P);p.add_argument('--terms',default='')
args=p.parse_args()
work=args.project.resolve()
if args.mode=='prepare':
 screen,mic=args.screen.resolve(strict=True),args.mic.resolve(strict=True)
 work.mkdir(parents=True,exist_ok=True)
 if any(work.iterdir()):sys.exit('Use an empty project folder')
 os.chdir(work);P('analysis').mkdir()
 cut('probe',screen,mic,'-o','analysis/sources.json')
 meta=probe(screen)
 lag=None
 if any(t['codec_type']=='audio' for t in meta['streams']):
  r=sp.run([sys.executable,'-X','utf8','-B',str(a/'cut'),'sync',str(screen),str(mic)],capture_output=True)
  P('analysis/sync.txt').write_bytes(r.stdout+r.stderr)
  if r.returncode==0:lag=json.loads(r.stdout)['mic_lag']
 cut('voice',mic,'--language','zh','--terms',args.terms,'-o','voice.json')
 v=get('voice.json')
 save('edit.json',dict(screen=str(screen),mic=str(mic),lag=lag,remove=[],shots=[],events=[],protect=[],lines=[{k:l[k] for k in ('id','text','start','end')} for l in v['lines']]))
 print('Inspect edit.json and confirm source timing. lag is seconds of screen time at mic start.',lag)
 sys.exit()
os.chdir(work)
ed=get('edit.json');v=get('voice.json')
if ed['lag'] is None and not ed['shots']:sys.exit('Set lag after reviewing footage or specify shots')
v['lines']=ed['lines'];save('verified.json',v)
cuts=[x for pair in ed['remove'] for x in ['--remove',*pair]]
ver=1
while P('v'+str(ver)).exists():ver+=1
out=P('v'+str(ver));out.mkdir();(out/'public').mkdir()
cut('rough','verified.json','--fps',30,'--size','1920x1080','--subs',*cuts,'-o',out/'rough.json')
scenes=get(out/'rough.json')['scenes']
if any(s.get('review_crossings') for s in scenes):sys.exit('Repair cues crossing cuts in edit.json')
mic=P(ed['mic']);screen=P(ed['screen'])
if mic.resolve()!=P(v['path']).resolve():sys.exit('Mic path changed')
rate=48000;u=rate//30
x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(mic),'-map','0:a:0','-ar',str(rate),'-ac','1','-f','f32le','-']),dtype='<f4')
t=0;subs=[];parts=[];shots=[]
for s in scenes:
 i=round(s['sound'][0]['in']*30);n=s['n'];y=x[i*u:(i+n)*u].copy()
 if len(y)!=n*u:raise ValueError('short audio')
 m=min(240,len(y)//2);fade=np.linspace(0,1,m);y[:m]*=fade;y[-m:]*=fade[::-1];parts.append(y)
 for l,r,b in s['subs']:subs.append([t+l,t+r,b])
 shots.append(dict(at=t,src=i+round((ed['lag'] or 0)*30)))
 t+=n
shots=ed['shots'] or shots
def ts(j):
 m=round(j*1000/30);return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
if not subs:sys.exit('Missing transcript')
(out/'film.srt').write_text(''.join(f'{j+1}\n{ts(l)} --> {ts(r)}\n{b}\n\n' for j,(l,r,b) in enumerate(subs)),'utf8')
py(f/'srt_to_timeline.py',out/'film.srt','--fps','30','--format','json','--output',out/'timeline.json')
print('Frames',t,'\n',subs,flush=True)
limit=math.floor(float(probe(screen)['format']['duration'])*30+0.01)
assert shots[0]['at']==0
for j,h in enumerate(shots):
 end=shots[j+1]['at'] if j+1<len(shots) else t
 assert 0<=h['at']<end<=t and h['src']>=0 and h['src']+end-h['at']<=limit,('source range',h,end,limit)
 h['n']=end-h['at']
events=ed['events'];audio=np.concatenate(parts)
for h in events:
 assert 0<=h['a']<h['b']<=t
 if h['kind']=='zoom':assert 1<=h['scale']<=2 and 0<=h['x']<=1 and 0<=h['y']<=1
 if h.get('pop'):
  l=h['a']*u;b=np.arange(min(9600,len(audio)-l))/rate
  audio[l:l+len(b)]+=.067*np.sin(2*np.pi*(420*b+750*b*b))*np.exp(-b*22)
audio*=min(2,.87/max(.001,float(abs(audio).max())))
with wave.open(str(out/'public/mic.wav'),'wb') as w:
 w.setparams((1,2,rate,0,'NONE','NONE'));w.writeframes((audio*32767).astype('<i2').tobytes())
plan=get('motion-plan.json');assert plan['video']==dict(width=1920,height=1080,fps=30,durationFrames=t)
plan['excludedRanges']=ed['protect']
assert [(s['startFrame'],s['endFrame']) for s in plan['scenes']]==[(h['a'],h['b']) for h in events if h['kind'] in ('title','number','label')]
save(out/'motion-plan.json',plan);py(f/'validate_motion_plan.py',out/'motion-plan.json')
src='screen'+screen.suffix.lower()
shutil.copyfile(screen,out/'public'/src)
data=dict(shots=shots,events=events,cues=get(out/'timeline.json')['cues'],n=t,src=src)
save(out/'data.json',data);shutil.copyfile(root/'assets/film.jsx',out/'film.jsx')
import uuid
motion=P(os.getenv('TECH_CUT_MOTION',rt.MOTION)).resolve()
td=motion/('tech-cut-'+uuid.uuid4().hex)
td.mkdir()
try:
 for name in ['data.json','film.jsx']:shutil.copyfile(out/name,P(td)/name)
 run('node',rt.cli(motion),'render',P(td)/'film.jsx','Tech',work/out/'film.mp4','--public-dir='+str(work/out/'public'),'--browser-executable='+str(rt.browser()),'--concurrency=2','--crf=17','--log=error',cwd=motion)
finally:
 shutil.rmtree(td)
cut('qc',out/'film.mp4','--srt',out/'film.srt','-o',out/'qc.json')
print(work/out/'film.mp4')


