"""Repurpose the solver for a steep, almost vertical entry."""
from pathlib import Path
base=Path('footfall')
def patch(src,dst,pairs):
 s=Path(src).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 (base/dst).write_text(s)
old=Path('crest.py').read_text()
i=old.index(' wave=np.zeros_like(h1)')
j=old.index(' activity=np.minimum(',i)
patch('crest.py','bounds.py',[
 ('from pathlib import Path','''from pathlib import Path
import sys
sys.path[:0]=[str(Path.cwd()/'footfall'),str(Path.cwd())]
from radiate import radiate'''),
 ("d=c.dx;m=c.sw", "d=c.dx;m=c.sw"),
 (old[i:j],''' wave,white=radiate(u,v,frame)
 # Keep the non-linear core from the FLIP solve. The subgrid white
 # water is carried by the emerging lobes, not by the whole wave.
 crest=np.maximum(0.,h1)
 decay=1.-.32*ease(crest,.03,.12)
 wave*=decay
'''),
 ("'dive','leap','cove','rings','launch'","'dive','leap','cove','rings','launch','high'"),
 ("if c.name=='dive' else (.487", "if c.name in ('high','dive') else (.487"),
 ('max_workers=5','max_workers=3'),
 ('a=np.frombuffer(raw,dtype=np.uint8).reshape(5,-1,ny,nx)','a=np.frombuffer(raw,dtype=np.uint8).reshape(5,-1,ny,c.rawx)[:,:,:,:nx]'),
 ('for name in sys.argv[2:]:evolve(bake_args(sys.argv[1],name))','''c=bake_args(sys.argv[1],'high')
 c.rawx=c.shape[0]
 c.shape[0]=round(272*.01981/c.dx)
 assert c.rawx>=c.shape[0]
 c.out=Path('geometry')/'spray'/(sys.argv[2]+'_high')
 c.out.mkdir(exist_ok=True,parents=True)
 evolve(c)''')])
patch('inlet/record.py','roll.py',[
 ('import jets as jet','''sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'inlet')]
import jets as jet'''),
 ("first=44 if tag=='cove' else 177","first=842\n assert tag=='high'"),
 ("752329 if tag=='cove' else 327571","629144"),
 ("particles=jet.launches(b,rng)","""# The heaviest water briefly forms rims. Suppress very fine drops at
 # the centre and let each patch have its own breakup distribution.
 b.n[:]=np.maximum(1,np.rint(b.n*rng.uniform(.52,1.03,len(b.n)))).astype('i')
 b.base[:]*=rng.uniform(.792,1.173,len(b.n))
 particles=jet.launches(b,rng)
 particles[2][:]*=np.clip(rng.lognormal(-.107,.304,len(particles[2])),.42,1.488)"""),
 ('air=Foam(root/\'data\'/f\'{src}_{tag}\',tag,c)',"air=Foam(root/'data'/f'{sys.argv[4]}_{tag}',tag,c)"),
 ('panels(*sys.argv[1:])','panels(*sys.argv[1:4])')])
patch('inlet/bubbles.py','bubbles.py',[
 ('[0,5,6,7]','[0,5,6,7,8]'),
 ('298471 if self.tag==\'cove\' else 75637','329991')])
patch('inlet/native.py','rebound.py',[
 ("SCHEDULE={'cove':(44,85),'launch':(177,225)}","SCHEDULE={'high':(842,886)}"),
 ("'Shoreward and west • air and spray'","'Above the high board • pressure and spray'"),
 ("//Packed/Jump and return • ","//Packed/Hands first • "),
 (""" if film.MIST not in bpy.data.node_groups:
  foam=film.spray()
 else:
  foam=bpy.data.node_groups[film.MIST].copy()
 foam.name=MIST""",""" from dropskin import spray
 foam=spray(MIST,False)""")])
