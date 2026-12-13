"""Tie one plain-language note to the actual excerpt judged in a blind screening."""
import json,sys,subprocess
from pathlib import Path
d=Path(__file__).resolve().parent
notes=d/'assessment.json'
folder=d.parent/'screenings'
if __name__=='__main__':
 key,src,first,phrase=sys.argv[1:]
 assert key in ('rail','collar','overarm','ladder','dive','stroke','brass','planks','clock','breakwater','tram')
 p=folder/src
 assert p.is_file()
 results=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_frames','-of','json',p]))['streams'][0]
 assert results['width']==3840 and results['height']==2160
 assert results['avg_frame_rate']=='24/1'
 first=int(first);end=first+int(results['nb_frames'])-1
 data=json.loads(notes.read_text()) if notes.is_file() else {}
 data[key]=dict(path=src,first=first,last=end,text=phrase)
 shadow=notes.with_suffix('.working')
 shadow.write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
 shadow.replace(notes)
 print('Recorded',key,src,first,end,len(phrase),flush=True)
