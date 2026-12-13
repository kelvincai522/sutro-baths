"""Six bathers on the narrow walks where the camera banks toward the south."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
G=ROOT/'geometry'
NEAR=G/'close'
roster=json.loads((G/'perf'/'planks.json').read_text())['people']
LOOK={r['seed']:r for r in roster}
WINDOWS={
 610:(1166,1204,1251,1292),611:(1162,1200,1252,1292),
 620:(1020,1066,1112,1165),621:(1012,1064,1112,1165),
 622:(1021,1063,1091,1145),623:(1021,1062,1109,1145)}
