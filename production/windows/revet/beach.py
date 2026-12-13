from pathlib import Path
target=Path(__file__).resolve().parent.parent/'crosswash.py'
ss=(target.parent/'revet'/'before'/'crosswash.py').read_text()
ss=ss.replace("PATH/'contact'","PATH/'lace'").replace('==409',"==len(np.load(PATH/'placement.npz')['index'])").replace("==7168","==np.prod(plates('collapse')[0]['shape'])")
ss=ss.replace('.558,.874','.502,.773').replace('wet,-.38,1.','wet,-.277,1.').replace("wet,.238,inp","wet,.124,inp")
ss=ss.replace("def install(sc,rocks=True):",'''def apron(sc):
 # Around the large, nearly immobile rocks on the wave-cut bench
 # the finer part of the sediment washes out twice a day.
 o=sc.objects['Point Lobos • the lee of the headland']
 mesh=o.data
 co=np.empty((len(mesh.vertices),3),'f')
 mesh.vertices.foreach_get("co",co.ravel())
 x,y,z=co.T
 k=ease(x,-63.6,-60.74)*ease(x,-35.6,-39.8)*ease(y,-30.36,-28.75)*ease(y,-24.6,-26.63)*ease(z,-.317,.164)*ease(z,2.68,1.58)
 d=mesh.attributes['Along the tide'].data
 d.foreach_get("vector",co.ravel())
 n=int(np.sum(k>.72))
 assert n>18,n
 co[:,0]*=1.-.819*k
 co[:,2]*=1.-.094*k
 d.foreach_set("vector",co.ravel())
 o["Scoured bed"]=n
 mesh.update()
def install(sc,rocks=True):''')
ss=ss.replace('  group=wetland()', '  apron(sc)\n  group=wetland()')
ss=ss.replace(' assert sc.objects[WALL0]'," assert sc.objects['Point Lobos • the lee of the headland']['Scoured bed']>18\n assert sc.objects[WALL0]")
target.write_text(ss)
