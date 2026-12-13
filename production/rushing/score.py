from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'hydraulics'/'contacts.py').read_text()
i=s.index('def streams(')
j=s.index(' # Rung 1')
a=s[:s.index('mix=here')]+'''rng=np.random.default_rng(2196+PERSON)
''' +s[i:j]+''' h.print()
 a=slice(samples(26)+2000*OFFSET,samples(33.5)+2000*OFFSET)
 room=h.send[a]
 tail=reverb(room,'baths',duration=7.5,seed=776+PERSON)
 tail+=.41*reverb(room,'dome',duration=7.5,seed=84+PERSON)
 final=stereo()
 final[a]=hp(h.direct[a]+1.156*h.early[a]+.868*tail,71.,2)
 return final
if __name__=='__main__':
 p=here/'cache'/(sys.argv[1]+str(PERSON))
 ch=Channel(p)
 heel=Bow(ch,'proxy' in sys.argv)
 t=streams(ch,heel)
 np.save(p/'wettrack.npy',t.astype('f'))
 print(TITLE,level(rms(t)),flush=True)
'''
a=a.replace("(LOC-1)/24.","(LOC+OFFSET-1.)/24.").replace("(LOC[0]-1)/24.","(LOC[0]+OFFSET-1.)/24.").replace("(first-1)/24.,(11.749,73.881,.026)","(first+OFFSET-1.)/24.,plate.project(np.array([plate.length+.711,.017,.026]))")
a=a.replace("Along the north wall","The clock and the western stair").replace("two skimming heels, free spout and metal rung","wet feet, travelling wave and spout")
(p/'streams.py').write_text(a)
s=(p.parent/'inlet'/'microphones.py').read_text()
s=s[:s.index('def splash(')].replace("first two jumps, three pairs of hands","last two slides, heels").replace("mix=root/'impact'","mix=root/'inlet'")
i=s.index(' wt=');j=s.index(' result=[]',i)
s=s[:i]+''' wt=sum(smooth(t,d+655.,d+666.)*smooth(t,d+778.,d+743.) for d in (409,608))
 mask=wt==0
 x=(wt[:,None]*x*db(gain)).astype('f')
 k=np.rint(2**23*x).astype('i')
''' +s[j:]
i=s.index('   for u,v in [')
j=s.index('    m=(t>u)',i)
s=s[:i]+'''   for u,v in [(1099.,1104.),(1117.,1126.),(1131.,1137.),(1292.,1300.),(1306.,1318.),(1321.,1328.),(1329.,1338.)]:
''' +s[j:]
s=s.replace("outside the opening","outside the two final runs")
s+='''
if __name__=='__main__':
 path=here/'cache'
 label=sys.argv[1]
 src=[np.load(path/(label+str(k))/'wettrack.npy') for k in (83,449)]
 assert not np.any(np.abs(src[0]*src[1])>0.)
 transfer(path/(label+'-sound'),sum(src),float(sys.argv[2]) if len(sys.argv)>2 else 1.186)
'''
(p/'track.py').write_text(s)
