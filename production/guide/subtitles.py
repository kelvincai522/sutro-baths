"""Sound captions keyed to the impacts, spatial mix and original music."""
from pathlib import Path
import json
from base64 import b64encode
# Seconds at picture playback. No dialogue.
passages=[
 (0.,1.733,'Harp and soft strings'),
 (1.766,4.061,'A splash echoes. Scattered claps follow.'),
 (4.37,6.029,'Voices carry over the water.'),
 (6.242,9.542,'A springboard creaks. Two splashes echo.'),
 (11.007,14.181,'A flute rises over the swimmers’ strokes.'),
 (16.193,17.288,'A board flexes.'),
 (17.304,18.608,'A sharp splash'),
 (18.621,21.661,'Bubbles rush past.\nThe hall sounds muffled.'),
 (21.779,24.177,'Water runs off. Voices return.'),
 (24.706,27.051,'A creak, then a splash'),
 (28.814,31.992,'A rush down the slide ends in spray.'),
 (32.814,34.873,'Horns swell over the strings.'),
 (35.006,37.354,'A heavy splash and applause'),
 (39.721,43.24,'A faint tick beneath the woodwinds'),
 (46.038,48.974,'Water rushes down the slide.\nA rider lands to scattered claps.'),
 (50.603,53.596,'The horns and strings rise together.'),
 (54.527,56.814,'Distant splashes echo below.'),
 (57.25,59.958,'The music fades into the sound of water.')]
def timecode(x):
 ms=int(round(x*1000));return '00:%02d:%02d.%03d'%(ms//60000,(ms//1000)%60,ms%1000)
def marks():
 last=-1.;text='WEBVTT\n\n'
 for a,b,t in passages:
  assert a>=last and a<b<=60. and max([len(k) for k in t.splitlines()])<=44
  assert len(t)/(b-a)<21.5,(a,t,len(t)/(b-a))
  text+=timecode(a)+' --> '+timecode(b)+'\n'+'['+t+']\n\n'
  last=b
 return text.rstrip()+'\n'
def cc_uri():return 'data:text/vtt;base64,'+b64encode(marks().encode('utf-8')).decode()
if __name__=='__main__':Path(__file__).with_name('hall.vtt').write_text(marks())
