"""Sub-millimetre highlights, aerated glass and transparent tails in one shutter interval."""
import bpy
import spindrift as sd
def spray(name,near):
 # Build a fresh branch so the fade for the original 563-576 splice
 # is independent of this later entry and the separate lane passes.
 assert name not in bpy.data.node_groups
 mat=bpy.data.materials[sd.WET].copy()
 mat.name=name+' • refraction'
 changed=[]
 def replace(n,a,b,c,d,label):
  if n.type=='MATH' and n.operation=='MULTIPLY_ADD' and abs(n.inputs[1].default_value-a)<.000001 and abs(n.inputs[2].default_value-b)<.000001:
   n.inputs[1].default_value=c
   n.inputs[2].default_value=d
   n.label=label
   changed.append(label)
 for nd in mat.node_tree.nodes:
  replace(nd,.338,.829,.834 if near else .967,.575 if near else .453,'Patch variation')
  replace(nd,-.558,1.,-.743 if near else -.804,1.,'Release of entrained air')
  replace(nd,.317,.142,.263 if near else .237,.089 if near else .058,'Sky in the wet edge')
  replace(nd,.135,.52,.12,.603 if near else .671,'Refraction inside the body')
  replace(nd,-.201,.589,-.193,.637 if near else .592,'Aeration at the stem')
 assert len(changed)==5,changed
 mat.cycles.emission_sampling='NONE'
 lo=sd.START_FADE;hi=sd.END_FADE
 try:
  sd.START_FADE=1506.;sd.END_FADE=1519.
  g=sd._group(mat,hand=False,fine=True)
 finally:sd.START_FADE=lo;sd.END_FADE=hi
 g.name=name
 touched=0
 for n in g.nodes:
  if n.label=='Return to the original spray':n.label='Active through the entry'
  if n.type!='MATH':continue
  if n.operation=='MULTIPLY_ADD':
   if abs(n.inputs[1].default_value-.081)<1e-5 and abs(n.inputs[2].default_value-.128)<1.e-5:
    n.inputs[1].default_value=.0417 if near else .0526
    n.inputs[2].default_value=.0717 if near else .114
    n.label='Speed relative to the fragment'
    touched+=1
   elif abs(n.inputs[2].default_value-.0049)<1.e-6:
    n.inputs[2].default_value=.00215 if near else .0031
    n.label='Wet thickness'
    touched+=1
   elif n.label=='Breakup by parent size':
    n.inputs[1].default_value=614 if near else 763
    n.inputs[2].default_value=1.3 if near else 1.36
    touched+=1
  if n.operation=='MINIMUM' and abs(n.inputs[1].default_value-1.69)<.0001:
   n.inputs[1].default_value=.948 if near else .871
   n.label='Maximum stretch in flight'
   touched+=1
 assert touched==4,touched
 assert all(e.is_valid for e in g.links) and all(e.is_valid for e in mat.node_tree.links)
 return g
