"""Wet hair at the shallow end and at the first board, using the same native
hair tools as the north gallery. The bathers' original meshes are unchanged.
"""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import bpy
from firstranks import NAMES

def _new(name,roles,detail,on):
    # Each walk has its own action interval, shader and node group names.
    spec=spec_from_file_location('Passage',Path(__file__).with_name('forelock.py'))
    pass_=module_from_spec(spec)
    spec.loader.exec_module(pass_)
    pass_.POOL=()
    pass_.KNOTS=()
    pass_.DETAIL=detail
    pass_.ROLES=roles
    pass_.MOD=name+' • hair'
    pass_.FORM=name+' • direction'
    pass_.KNOT=name+' • binding'
    pass_.SHADE=name+' • glints'
    pass_.TRACES=name+' • flyaway'
    pass_.LABEL=' · '+name
    original_shade=pass_._shade
    def streaks(mat,shader):
        # Retain the fine channels of the daylight material behind
        # the higher ridge normals. Work only on a temporary copy.
        def socket(m):
            n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            return n.inputs['Normal']
        if not socket(mat).is_linked:
            return original_shade(mat,shader)
        hold=mat.copy()
        pin=socket(hold)
        link=pin.links[0]
        key=link.from_node.name
        index=tuple(link.from_node.outputs).index(link.from_socket)
        hold.node_tree.links.remove(link)
        new=original_shade(hold,shader)
        new.name=mat.name+pass_.LABEL
        bpy.data.materials.remove(hold)
        t=new.node_tree
        bsdf=socket(new)
        incoming=bsdf.links[0].from_socket
        mix=t.nodes.new('ShaderNodeMixRGB')
        mix.label='Grooves and fine wet fibres'
        mix.inputs[0].default_value=.54
        mix.location=(bsdf.node.location.x-456.,bsdf.node.location.y-279.)
        t.links.new(t.nodes[key].outputs[index],mix.inputs[1])
        t.links.new(incoming,mix.inputs[2])
        normal=t.nodes.new('ShaderNodeVectorMath')
        normal.operation='NORMALIZE'
        normal.location=(bsdf.node.location.x-237.,bsdf.node.location.y-307.)
        t.links.new(mix.outputs[0],normal.inputs[0])
        t.links.new(normal.outputs[0],bsdf)
        return new
    pass_._shade=streaks
    create=pass_._modifier_tree
    def tree():
        t=create()
        both=0
        for n in t.nodes:
            if n.type!='MAP_RANGE':continue
            if n.inputs[1].default_value==652.:
                n.inputs[1].default_value,n.inputs[2].default_value=on[:2]
                both+=1
            elif n.inputs[1].default_value==778.:
                n.inputs[1].default_value,n.inputs[2].default_value=on[-2:][::-1]
                both+=1
        assert both==2
        return t
    pass_._modifier_tree=tree
    return pass_

bathers={k:NAMES[k].rsplit('  ·  ',1)[0] for k in (489,490,491,493,494,495,511,513)}
bathers.update({485:'On the steps',488:'Sun • at_rest'})
board={k:'Deck • '+action for k,action in enumerate(('at_rest','back','','wave','fold'),534)}
board.update({536:'Life saver',540:'Deck • hip',541:'Deck • speak',542:'Deck • back',543:'Deck • explain',544:'Deck • hip'})
opening=_new('Balcony',bathers,(485,488,489,511),(-14.,-1.,82.,95.5))
spring=_new('Spring',board,tuple(board),(232.,263.,419.,431.5))

def apply(sc):
    return [tool.apply(sc) for tool in (opening,spring)]

def verify(sc):
    return [tool.verify(sc) for tool in (opening,spring)]
