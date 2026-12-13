"""Assign each of the 70 gallery items its exact page number in the photograph album."""
from pathlib import Path
import sys
def pair_album(table):
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'album'))
 from edition import chapters
 pages=[x for name,ps in chapters for x in ps]
 index={'N%02d'%n:i for i,p in enumerate(pages,3) for n in p['num']}
 assert len(index)==70 and len(pages)==47
 for key,pg in index.items():
  table[key]['album']=pg
 return table
