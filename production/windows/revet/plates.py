from pathlib import Path
import sys,numpy as np,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import almanac as cards
tag=here/sys.argv[1]
cards.a=tag/'maps';cards.a.mkdir(exist_ok=True)
paths={'south':'r','flushing':'b','collapse':'p'}
cards.load=lambda k,f: np.load(tag/'sea'/(paths[k]+'%+04d.npy'%min(f,290)))
if __name__=='__main__':
 for k in sys.argv[2:]:
  book=[cards.pack(k,i+1,-2+147*i,21,7) for i in range(2)]
  (cards.a/(k+'.json')).write_text(json.dumps(book,indent=2))
