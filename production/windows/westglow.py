from pathlib import Path
def update(name,changes):
 path=Path(__file__).parent/(name+'.py')
 old=path.with_name(name+'-Tides.py')
 if not old.exists():old.write_text(path.read_text())
 src=old.read_text()
 for a,b in changes:
  assert a in src,(name,a)
  src=src.replace(a,b)
 path.write_text(src)
update('airlight',[(' k=luminous(t,shade,256,57)',""" # Low light from the marine boundary layer onto dark rocks.
 # In directions that graze the sea much of the sky is itself in shadow.
 axial=smooth(t,far,172.,336.,0.,.648,-1048,-708)
 wet=smooth(t,height,4.2,19.6,1.,.0,-1062,-1037)
 band=calc(t,'MULTIPLY',axial,wet,x=-731,y=-712)
 shade=rgb(t,'MIX',shade,(.191,.268,.367),band,27,-321)
 k=luminous(t,shade,256,57)""")])
update('outcrop',[('  sheen=blend(t,.013,.389,wet',"""  # Persistently wet shelf outcrops and isolated stones are darker than
  # the boulders on the beach. Darken below the salt rim of the outer reef.
  north=split(t,v,-1673,-1311)[1]
  outer=smooth(t,north,302.,312.,0.,.851,-1297,-1597)
  patch=rgb(t,'MULTIPLY',patch,(.193,.219,.246),outer,-354,1811)
  sheen=blend(t,.013,.389,wet""")])
