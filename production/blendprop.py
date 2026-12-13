from pathlib import Path
import os,sys,bpy
sys.path.insert(0,os.getcwd())
from studio import *
o=obj('obs',bpy.data.meshes.new('test'))
print([k for k in dir(o.cycles) if 'motion' in k])
print([k for k in dir(scene.cycles) if ('denoise' in k or 'adaptive' in k or 'sampling' in k or 'seed' in k or 'filter' in k)])
print([k for k in dir(scene.render) if ('motion' in k or 'filter' in k)])
print(dir(scene.view_settings))
print('filter',scene.cycles.pixel_filter_type,scene.cycles.filter_width)
