from pathlib import Path
def update(name,changes):
 path=Path(__file__).parent/(name+'.py')
 old=path.with_name(name+'-Line.py')
 if not old.exists():old.write_text(path.read_text())
 src=old.read_text()
 for a,b in changes:
  assert a in src,(name,a)
  src=src.replace(a,b)
 path.write_text(src)
update('flights',[('z=11.063+i*3.16','z=17.838+i*2.691'),('z=4.417+(i-2)*.675','z=4.881+(i-2)*.971'),('q=t-8.65-(i-2)*.572','q=t-8.65-(i-2)*.594'),('y=23.61+6.56*q+(i-2)*3.51','y=18.61+6.16*q+(i-2)*3.762')])
update('outcrop',[(f"instance_field('{a}'",f"instance_field('{b}'") for a,b in [('breaks','laid'),('flakes','worn'),('low','pruned'),('grains','recessed')]]+[('l,-.0001227','l,-.0001083'),('(.778,.914,1.056)','(.708,.847,1.047)'),('o.visible_diffuse=False;o.visible_shadow=False','o.visible_diffuse=False;o.visible_shadow=False')])
update('boil',[(' f=smooth(t,f0,.361,.892,0.,1.,491,1501)',''' # Residual aeration on the ebb meets dark seams in the breaking film.
 # The protected pocket of sand has less agitation than the open rocks.
 along=split(t,v,-4228,2556)[1]
 cove=smooth(t,along,-27.,-35.74,.0,1.,-3845,2527)
 key=calc(t,'MULTIPLY',cove,shore,x=-3433,y=2523)
 warp=vec(t,'MULTIPLY',p,(.693,1.372,.32),-1226,2492)
 centre=noise(t,warp,.864,5.112,.688,-926,2672,gnaw)
 fac=calc(t,'MULTIPLY_ADD',centre,1.418,swirl,x=-532,y=2512)
 break0=smooth(t,fac,.718,1.527,-.533,.057,-193,2552)
 f0=calc(t,'MULTIPLY_ADD',key,break0,f0,x=392,y=2421)
 f=smooth(t,f0,.332,.883,0.,1.,491,1501)'''),(' border=smooth(t,f0,.221,.957,.025,.612,829,988)',''' border=smooth(t,f0,.217,.894,.016,.516,829,988)'''),(' 0.,.126,-818,856)',' 0.,.126,-818,856)')][:2])
update('strath',[(" env=node(t,'ShaderNodeTexEnvironment'",""" # Gentle angular drift of the distant bank, in the same direction as
 # the shadow deck. The principal sun remains fixed over the twelve seconds.
 v0=np.array(a.inputs['Rotation'].default_value)
 data=np.array([v0,[v0[0]+.0024,v0[1]-.00197,v0[2]-.007812]])
 animate(t,a.inputs['Rotation'].path_from_id('default_value'),[1.,288.],data)
 env=node(t,'ShaderNodeTexEnvironment'""")])
