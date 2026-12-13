import bpy
from pathlib import Path
s=bpy.context.scene
r=s.render
i=r.image_settings
c=s.cycles
print('FILM',s.name,r.engine,s.frame_current,s.frame_start,s.frame_end,r.fps,r.fps_base,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,i.file_format,i.color_depth,i.color_mode,r.use_sequencer,r.use_persistent_data,r.use_motion_blur,r.motion_blur_shutter)
print('CAMERA',c.samples,c.device,c.adaptive_min_samples,c.adaptive_threshold,c.denoiser,c.use_denoising,c.denoising_use_gpu)
print('CAMERAS',[(x.name,x.render.filepath) for x in bpy.data.scenes])
print('REMOTE',[(im.name,im.filepath) for im in bpy.data.images if im.source=='FILE' and im.users and not im.packed_file])
print('AUDIO',[(x.name,x.filepath,bool(x.packed_file)) for x in bpy.data.sounds])
for t in bpy.data.texts:
 if t.name.startswith('READ ME'): Path('atelier/blender-info.txt').write_text(t.as_string())
