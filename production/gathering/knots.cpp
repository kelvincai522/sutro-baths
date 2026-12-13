#include "../birch/tri.cpp"
struct Link {int i,j;};
extern "C" void relax(int frames,int points,int links,const V* rest,const Link* edge,const double* mobility,V* positions) {
 vector<double> length(links),pa(links),pb(links);
 for(int q=0;q<links;q++){
  auto [a,b]=edge[q];
  double m=mobility[a]+mobility[b];
  pa[q]=mobility[a]/max(m,1.e-12);pb[q]=mobility[b]/max(m,1.e-12);
  V d=rest[a]-rest[b];length[q]=sqrt(d.dot(d));
 }
 vector<V> proposed(points);
 for(int k=0;k<frames;k++){
  V* x=positions+k*points;
  for(int q=0;q<points;q++)proposed[q]=x[q]=x[q]+rest[q];
  for(int pass=0;pass<10;pass++){
   for(int i=0;i<links;i++){
    int l=(pass&1)?links-1-i:i;
    auto [a,b]=edge[l];if(pa[l]+pb[l]<=0)continue;
    V d=x[b]-x[a];
    double r=sqrt(d.dot(d)),u=length[l];
    double target=pass<7?clamp(r,.9*u,1.12*u):clamp(r,.799*u,1.255*u);
    V delta=d*((pass<7?.34:.42)*(1.-target/max(1.e-12,r)));
    x[a]=x[a]+delta*pa[l];x[b]=x[b]-delta*pb[l];
   }
   if(pass<7)for(int q=0;q<points;q++)x[q]=x[q]+(proposed[q]-x[q])*.19;
  }
  for(int q=0;q<points;q++)x[q]=x[q]-rest[q];
 }
}
