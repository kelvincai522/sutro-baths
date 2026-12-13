from pathlib import Path
base=Path(__file__).resolve().parent
src=base.parent/'impact'
# The contour packer operates in world seconds. Keep one version for both
# the southern arm of the plunge and the second entry by the west glass.
def build():
 s=(src/'jet.py').read_text().split("if __name__==")[0]
 s=s.replace('430.,425.','BASE+14.,BASE+9.').replace('(473-f)*.128','(END+1-f)*.128')
 (base/'jets.py').write_text(s)
 s=(src/'threads.py').read_text().split("if __name__==")[0]
 (base/'threads.py').write_text(s.replace('from jet import','from jets import'))
 s=(src/'returns.py').read_text().replace('from jet import','from jets import')
 s=s.replace('f<470.','f<END-2.').replace('import json,OpenEXR','import json,OpenEXR\nEND=85')
 s=s.replace("assert a.shape==(h*8,w*8,3)","assert a.shape==(h*((c['end']-c['start'])//8+1),w*8,3)")
 s=s.replace('range(418,472)',"range(c['start']+4,c['end'])").replace('472.,461.',"c['end'],c['end']-11.")
 (base/'reverse.py').write_text(s)
 s=(src/'effervescence.py').read_text().replace('from jet import','from jets import')
 s=s.replace('target=min(10900,int(len(raw)*1.47))','target=min(15100,int(len(raw)*1.929))')
 s=s.replace('(.00136*','(.00159*').replace('p[:,2]>-1.043','p[:,2]>-1.538').replace('age+=dt','age+=dt')
 (base/'whitecaps.py').write_text(s)
if __name__=='__main__':build()
