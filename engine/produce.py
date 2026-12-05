import argparse, json, shutil, subprocess, pathlib, sys
def run(args):
    subprocess.run([str(x) for x in args], check=True)
def doctor():
    return {x:shutil.which(x) for x in ('blender','ffmpeg','ffprobe','piper','rhubarb','node')}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('project',nargs='?'); p.add_argument('--doctor',action='store_true'); p.add_argument('--preview',action='store_true')
    a=p.parse_args(); d=doctor()
    if a.doctor: print(json.dumps(d,indent=2)); return
    if not a.project: p.error('project required')
    src=pathlib.Path(a.project).resolve(); j=json.loads(src.read_text())
    fps=j['fps']; w=j['width']; h=j['height']; seconds=j['durationSeconds']
    if not isinstance(fps,int) or not 12<=fps<=30 or min(w,h,seconds)<=0 or w%2 or h%2: raise ValueError('invalid project')
    for x in ('blender','ffmpeg','ffprobe'):
        if not d[x]: raise RuntimeError('Missing '+x)
    out=src.parent/('preview' if a.preview else 'render'); out.mkdir(exist_ok=True)
    frames=round(min(seconds,5)*fps if a.preview else seconds*fps)
    if not a.preview and not j.get('approvedPreview'): raise RuntimeError('Approve inspected preview first')
    scene=(src.parent/j['blend']).resolve()
    if not scene.is_file(): raise FileNotFoundError(scene)
    run([d['blender'],'-b',scene,'--python',pathlib.Path(__file__).with_name('render.py'),'--',src,out,frames])
    args=[d['ffmpeg'],'-y','-framerate',fps,'-start_number',1,'-i',out/'frame_%06d.png']
    audio=j.get('audio')
    if audio: args+=['-i',src.parent/audio,'-map','0:v','-map','1:a','-af','apad','-c:a','aac','-ar','48000']
    elif not a.preview: raise RuntimeError('Final audio required')
    args+=['-t',frames/fps,'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out/'video.mp4']
    run(args)
    with (out/'probe.json').open('w') as f: subprocess.run([d['ffprobe'],'-v','error','-show_streams','-show_format','-of','json',str(out/'video.mp4')],stdout=f,check=True)
if __name__=='__main__': main()
