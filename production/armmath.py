from gestures import *
import inspect
src=inspect.getsource(shade).replace('if __name__==\'__main__\':','if True:').replace('def shade(k=556)','def opt(k=556,a1=0,a2=0,a3=0,pole=[-1,0,-1])')
src=src.replace('v3(-1.07,-.76,-.631)','v3(*pole)').replace('w@desired@palm.T','w@Ry(a2)@Rz(a1)@Rx(a3)@desired@palm.T')
src='\n'.join(line for line in src.split('\n') if 'print(' not in line).replace(' items=[13,14,15,16]',' return b,a,m,ang,eye')
exec(src)
def show(kw):
 b,a,m,ang,eye=opt(**kw)
 i=abs(b.fr()-808).argmin()
 v=mv(a.Q[:,16],a.B[16]);L=a.loc(16)-a.loc(15)
 j=m>.8
 print(kw,'elbow',a.loc(15)[i].round(3),'ang',np.percentile(ang[j],[0,50,100]).round(1),'eye',eye[i,:,2].min().round(2),'vector',unit(v[i]).round(2))
for pole in [[-1,-.76,-.61],[-1,.02,-.38],[-1,.34,-.25],[-1,.56,-.21],[-1,.83,-.38],[-1,.62,.16]]:
 for a in [(0,0,0),(17,-5,8)]:show(dict(a1=a[0],a2=a[1],a3=a[2],pole=pole))
