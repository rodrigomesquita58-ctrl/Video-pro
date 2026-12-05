import argparse, pathlib, subprocess, shutil
p=argparse.ArgumentParser(); p.add_argument('text'); p.add_argument('model'); p.add_argument('output'); a=p.parse_args()
if not shutil.which('piper'): raise RuntimeError('Install Piper and a licensed PT-BR model')
if not pathlib.Path(a.model).is_file(): raise FileNotFoundError(a.model)
subprocess.run(['piper','--model',a.model,'--output_file',a.output],input=pathlib.Path(a.text).read_bytes(),check=True)
