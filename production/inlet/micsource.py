from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'impact'/'microphones.py').read_text()
s=s[:s.index('def track():')]
s=s.replace("diver's hands, feet","first two jumps, three pairs of hands").replace('194964','181965')
s=s.replace("mix=root/'hydraulics'/'cache'/'skim'/'sound'","mix=root/'impact'/'sound'")
a=s.index(' wt=');b=s.index(' x=(wt',a)
s=s[:a]+' wt=(smooth(t,1.,5.5)*smooth(t,230.875,211.))[:,None]\n'+s[b:]
s=s.replace('(t<390.)|((t>505.)&(t<540.))|(t>651.)','(t>=231.)')
s=s.replace('[(416.,419.),(419.,425.),(443.,448.),(451.,456.),(457.,465.),(585.,593.),(595.,602.)]','[(8.,18.),(19.,33.),(42.,47.),(47.,55.),(64.,67.),(175.,181.),(181.,185.),(200.,208.)]').replace('two shots','opening')
(p/'microphones.py').write_text(s)
