import bpy, sys, json, pathlib
src,out,frames=sys.argv[sys.argv.index('--')+1:]
j=json.loads(pathlib.Path(src).read_text()); s=bpy.context.scene
s.render.resolution_x=j['width']; s.render.resolution_y=j['height']; s.render.resolution_percentage=100
s.render.fps=j['fps']; s.frame_start=1; s.frame_end=int(frames)
s.render.image_settings.file_format='PNG'
if not s.camera: raise RuntimeError('Scene requires camera')
for frame in range(1,int(frames)+1):
    s.frame_set(frame); s.render.filepath=str(pathlib.Path(out)/f'frame_{frame:06d}.png')
    bpy.ops.render.render(write_still=True)
