"""A breath close to the swimmers in the long pool and a high-handed recovery."""
from pathlib import Path
import numpy as np
import trail
D=Path(__file__).resolve().parent.parent/'salute'
NAME='Staggered reach'
def data(sc,install=False):
    o=sc.objects[trail.WATER]
    me=o.data
    assert trail.LAYER in o.modifiers and me.users==1
    attr=me.attributes[trail.BANK].data
    bank=np.empty((len(attr),3),'f')
    attr.foreach_get('vector',bank.ravel())
    with np.load(D/'layer.npz') as f:
        rows=f['index']
        before=f['reference']
        after=f['values']
    assert np.array_equal(bank[rows],before if install else after)
    if install:
        assert NAME not in o
        bank[rows]=after
        attr.foreach_set('vector',bank.ravel())
        me.update()
        o[NAME]='The swimmer takes air to the right, reaches further on the left. The larger ripples and short waves follow his head, wrists and kick.'
    assert NAME in o
    return len(rows)
def apply(sc,take):
    from . import native
    return {'sampled':data(sc,True),'objects':native.apply(sc,take)}
def verify(sc,take):
    from . import native
    return {'sampled':data(sc),'data':native.verify(sc,take)}
