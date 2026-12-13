#include <algorithm>
#include <cmath>
#include <vector>
#include <limits>
#include <array>
using namespace std;
struct V {
    double x,y,z;
    double &operator[](int i){return (&x)[i];}
    const double &operator[](int i)const{return (&x)[i];}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(double c)const{return {x*c,y*c,z*c};}
    double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit()const{return (*this)*(1./sqrt(max(1.e-30,dot(*this))));}
};
struct Tri {V a,b,c;};
struct Box {
    V lo,hi;
    Box():lo{1e20,1e20,1e20},hi{-1e20,-1e20,-1e20}{}
    void extend(const V& a){for(int j=0;j<3;j++){lo[j]=min(lo[j],a[j]);hi[j]=max(hi[j],a[j]);}}
    void extend(const Tri& a){extend(a.a);extend(a.b);extend(a.c);}
    bool overlap(const Box& b)const{
        return lo.x<=b.hi.x&&hi.x>=b.lo.x&&lo.y<=b.hi.y&&hi.y>=b.lo.y&&lo.z<=b.hi.z&&hi.z>=b.lo.z;
    }
    double dist(const V& a)const{
        double d=0;
        for(int j=0;j<3;j++){double t=max(lo[j]-a[j],a[j]-hi[j]);if(t>0)d+=t*t;}
        return d;
    }
};
struct Node{Box b;int first,last,left,right;};
struct BVH {
    vector<Node> nodes;
    vector<int> order;
    const Tri* t;
    BVH(const Tri* m,int n): t(m){order.resize(n);for(int i=0;i<n;i++)order[i]=i;nodes.reserve(n/2);build(0,n);}
    int build(int i,int j){
        int k=nodes.size();nodes.push_back(Node());Box b;
        for(int r=i;r<j;r++)b.extend(t[order[r]]);
        nodes[k]={b,i,j,-1,-1};
        if(j-i<=8) return k;
        V d=b.hi-b.lo;
        int axis=(d.x>=d.y&&d.x>=d.z?0:(d.y>=d.z?1:2));
        auto sum=[this,axis](int index){const Tri& a=t[index];return a.a[axis]+a.b[axis]+a.c[axis];};
        int m=i+(j-i)/2;
        nth_element(order.begin()+i,order.begin()+m,order.begin()+j,[&](int x,int y){return sum(x)<sum(y);});
        int left=build(i,m),right=build(m,j);
        nodes[k].left=left; nodes[k].right=right;
        return k;
    }
};
inline V nearest(const V& p,const Tri& v){
    V ab=v.b-v.a,ac=v.c-v.a,ap=p-v.a;
    double d1=ab.dot(ap),d2=ac.dot(ap);if(d1<=0&&d2<=0)return v.a;
    V bp=p-v.b;double d3=ab.dot(bp),d4=ac.dot(bp);if(d3>=0&&d4<=d3)return v.b;
    double vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return v.a+ab*(d1/(d1-d3));
    V cp=p-v.c;double d5=ab.dot(cp),d6=ac.dot(cp);if(d6>=0&&d5<=d6)return v.c;
    double vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return v.a+ac*(d2/(d2-d6));
    double va=d3*d6-d5*d4;if(va<=0&&d4>=d3&&d5>=d6)return v.b+(v.c-v.b)*((d4-d3)/((d4-d3)+(d5-d6)));
    return v.a+(ab*vb+ac*vc)*(1./(va+vb+vc));
}
inline bool apart(const Tri& a,const Tri& b,V axis){
    double x=a.b.dot(axis),y=a.c.dot(axis),z=a.a.dot(axis);
    double i=b.a.dot(axis),j=b.b.dot(axis),k=b.c.dot(axis);
    return min({x,y,z})>max({i,j,k})||max({x,y,z})<min({i,j,k});
}
inline bool hit(const Tri& a,const Tri& b){
    V e[3]={a.b-a.a,a.c-a.b,a.a-a.c},f[3]={b.b-b.a,b.c-b.b,b.a-b.c};
    V n=e[0].cross(e[1]),m=f[0].cross(f[1]);
    if(apart(a,b,n)||apart(a,b,m))return false;
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(apart(a,b,e[i].cross(f[j])))return false;
    if(n.cross(m).dot(n.cross(m))<1e-15*n.dot(n)*m.dot(m)){
        for(int i=0;i<3;i++)if(apart(a,b,n.cross(e[i]))||apart(a,b,m.cross(f[i])))return false;
    }
    return true;
}
static void closest(const BVH& h,int k,const V& p,V& point,int& index,double& best){
    const auto& u=h.nodes[k];
    if(u.b.dist(p)>=best)return;
    if(u.left<0){
        for(int i=u.first;i<u.last;i++){
            int l=h.order[i];V q=nearest(p,h.t[l]);double d=(p-q).dot(p-q);
            if(d<best){best=d;point=q;index=l;}
        }
        return;
    }
    int first=u.left,second=u.right;
    if(h.nodes[first].b.dist(p)>h.nodes[second].b.dist(p))swap(first,second);
    closest(h,first,p,point,index,best);
    closest(h,second,p,point,index,best);
}
extern "C" void near(int npoint,const V* p,int ntri,const Tri* t,V* q,int* index){
    BVH h(t,ntri);
    for(int i=0;i<npoint;i++){
        double best=1e20;
        closest(h,0,p[i],q[i],index[i],best);
    }
}
static int count_hit(const BVH& h,int k,const Tri& p,const Box& b,int& closest_ix){
    const auto& u=h.nodes[k];
    if(!b.overlap(u.b))return 0;
    if(u.left>=0)return count_hit(h,u.left,p,b,closest_ix)+count_hit(h,u.right,p,b,closest_ix);
    int n=0;
    for(int i=u.first;i<u.last;i++){
        int l=h.order[i];if(hit(h.t[l],p)){n++;closest_ix=l;}
    }
    return n;
}
extern "C" int count(int npoint,const Tri* p,int ntri,const Tri* t,int* result){
    BVH h(t,ntri);int n=0;
    for(int i=0;i<npoint;i++){Box b;b.extend(p[i]);result[i]=-1;n+=count_hit(h,0,p[i],b,result[i]);}
    return n;
}
extern "C" void draw(int nv,const V* p,const V* pp,int nf,const int* f,const V* color,V* img,double* zbuf,int W,int H,const V* eye){
    vector<V> n(nv);
    for(int i=0;i<nf;i++){
        int ia=f[3*i],ib=f[3*i+1],ic=f[3*i+2];
        V q=(p[ib]-p[ia]).cross(p[ic]-p[ia]);
        n[ia]=n[ia]+q;n[ib]=n[ib]+q;n[ic]=n[ic]+q;
    }
    for(auto& v:n)v=v.unit();
    V ray=V{-.717,-.438,.53}.unit(),fill=V{.65,-.2,.51}.unit();
    for(int i=0;i<nf;i++){
        int ia=f[3*i],ib=f[3*i+1],ic=f[3*i+2];
        V a=pp[ia],b=pp[ib],c=pp[ic];
        if(min({a.z,b.z,c.z})<.01)continue;
        int x0=max(0,int(ceil(min({a.x,b.x,c.x})))),x1=min(W-1,int(floor(max({a.x,b.x,c.x}))));
        int y0=max(0,int(ceil(min({a.y,b.y,c.y})))),y1=min(H-1,int(floor(max({a.y,b.y,c.y}))));
        if(x1<x0||y1<y0) continue;
        V u=b-a,v=c-a;double D=u.x*v.y-u.y*v.x;
        if(abs(D)<1e-12)continue;
        V facing=(*eye-p[ia]).unit();
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            double w1=((x-a.x)*v.y-(y-a.y)*v.x)/D,w2=((y-a.y)*u.x-(x-a.x)*u.y)/D;
            if(w1<0||w2<0||w1+w2>1.)continue;
            double t=1./((1.-w1-w2)/a.z+w1/b.z+w2/c.z);int j=y*W+x;
            if(zbuf[j]<=t)continue;
            zbuf[j]=t;
            V norm=(n[ia]*(1-w1-w2)+n[ib]*w1+n[ic]*w2).unit();
            if(norm.dot(facing)<0)norm=norm*(-1.);
            double s=.39+.65*max(0.,norm.dot(ray))+.34*max(0.,norm.dot(fill))+.14*max(0.,norm.z);
            s*=1-.27*pow(max(0.,1.-norm.dot(facing)),1.7);
            img[j]=color[i]*s+V{1,1,.91}*(29*pow(max(0.,norm.dot((facing+ray).unit())),14.));
        }
    }
}
