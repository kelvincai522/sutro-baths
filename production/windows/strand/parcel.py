from pathlib import Path
import sys,numpy as np,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import almanac as cards
cards.a=here/'plates';cards.a.mkdir(exist_ok=True)
cards.load=lambda k,f: np.load(here/'field'/('water%+04d.npy'%min(f,290)))
if __name__=='__main__':
 book=[cards.pack('shingle',i+1,-2+147*i,21,7) for i in range(2)]
 (cards.a/'swash.json').write_text(json.dumps(book,indent=2))
