import bpy, os
def gpu():
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX'; pref.refresh_devices()
 for d in pref.devices: d.use=d.type=='OPTIX'
 sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='GPU';sc.render.use_persistent_data=True
 print('Renderer •',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
def shot(sc,path):
 sc.render.filepath=os.path.abspath(path)
 bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 gpu()
 s=bpy.context.scene
 s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=99
 shot(s,'previews/test.jpg')
