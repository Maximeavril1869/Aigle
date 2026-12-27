/* Petit lanceur de rayons : volumes simples, soleil, ciel, matières. Vue inclinée 2:1.
   entrée : W H echelle ox oy N puis les volumes ; sortie : RGBA (W*H*4) puis ombre (W*H) */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V r={x,y,z};return r;}
static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sb(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mu(V a,float k){return v(a.x*k,a.y*k,a.z*k);} static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nz(V a){return mu(a,1.f/sqrtf(dt(a,a)));}
typedef struct{int t,m,n;float p[12];float pl[40][4];V c;float R;float col[3];float lum;}P;
static P*pr;static int N;static unsigned sd=1;
static inline float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd&0xffffff)/16777216.f;}
static float h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return((n^(n>>16))&0xffff)/65535.f;}
static float ns(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;for(int a=0;a<8;a++)r+=h3(i+(a&1),j+((a>>1)&1),k+(a>>2))*((a&1)?x:1-x)*((a&2)?y:1-y)*((a&4)?z:1-z);return r;}
static int hit(P*o,V O,V D,float tm,float*T,V*Nn){
  V oc=sb(O,o->c);float b=dt(oc,D),c=dt(oc,oc)-o->R*o->R;if(b*b-c<0||(-b+sqrtf(b*b-c))<0)return 0;
  if(o->t==0){float a=-1e9,z=1e9;int ia=-1;for(int i=0;i<o->n;i++){float*q=o->pl[i];float dn=q[0]*D.x+q[1]*D.y+q[2]*D.z,ds=q[3]-(q[0]*O.x+q[1]*O.y+q[2]*O.z);if(fabsf(dn)<1e-7f){if(ds<0)return 0;continue;}float t=ds/dn;if(dn<0){if(t>a){a=t;ia=i;}}else if(t<z)z=t;if(a>z)return 0;}
    if(a<1e-4f||a>=tm||ia<0)return 0;*T=a;*Nn=v(o->pl[ia][0],o->pl[ia][1],o->pl[ia][2]);return 1;}
  if(o->t==1){V r=v(o->p[3],o->p[4],o->p[5]);V q=sb(O,v(o->p[0],o->p[1],o->p[2]));V a=v(q.x/r.x,q.y/r.y,q.z/r.z),d=v(D.x/r.x,D.y/r.y,D.z/r.z);float A=dt(d,d),B=dt(a,d),C=dt(a,a)-1,e=B*B-A*C;if(e<0)return 0;e=sqrtf(e);float t=(-B-e)/A;if(t<1e-4f)return 0;if(t>=tm)return 0;V h=ad(a,mu(d,t));*T=t;*Nn=nz(v(h.x/r.x,h.y/r.y,h.z/r.z));return 1;}
  if(o->t==2){/* tronc de cône vertical : cx cy z0 z1 r0 r1 */float cx=o->p[0],cy=o->p[1],z0=o->p[2],z1=o->p[3],r0=o->p[4],r1=o->p[5],k=(r1-r0)/(z1-z0);float ox=O.x-cx,oy=O.y-cy,rz=r0+k*(O.z-z0);float A=D.x*D.x+D.y*D.y-k*k*D.z*D.z,B=ox*D.x+oy*D.y-k*D.z*rz,C=ox*ox+oy*oy-rz*rz,e=B*B-A*C;float best=tm;int ok=0;
    if(e>=0&&fabsf(A)>1e-8f){e=sqrtf(e);for(int s=-1;s<2;s+=2){float t=(-B+s*e)/A,z=O.z+t*D.z;if(t>1e-4f&&t<best&&z>=z0&&z<=z1&&r0+k*(z-z0)>=0){V n=v(ox+t*D.x,oy+t*D.y,0);n=nz(n);n.z=-k;n=nz(n);if(dt(n,D)<0){best=t;*Nn=n;ok=1;}}}}
    for(int s=0;s<2;s++){float zz=s?z1:z0,rr=s?r1:r0,t=(zz-O.z)/D.z;if(t>1e-4f&&t<best){float X=ox+t*D.x,Y=oy+t*D.y;if(X*X+Y*Y<=rr*rr&&(s?D.z<0:D.z>0)){best=t;*Nn=v(0,0,s?1:-1);ok=1;}}}
    if(ok)*T=best;return ok;}
  /* capsule a b r */V a=v(o->p[0],o->p[1],o->p[2]),bb=v(o->p[3],o->p[4],o->p[5]);float r=o->p[6];V ba=sb(bb,a),oa=sb(O,a);float baba=dt(ba,ba),bard=dt(ba,D),baoa=dt(ba,oa),rdoa=dt(D,oa),oaoa=dt(oa,oa),A=baba-bard*bard,B=baba*rdoa-baoa*bard,C=baba*oaoa-baoa*baoa-r*r*baba,h=B*B-A*C;
  if(h>=0){float t=(-B-sqrtf(h))/A,y=baoa+t*bard;if(y>0&&y<baba){if(t<1e-4f||t>=tm)return 0;V p=ad(oa,mu(D,t));*T=t;*Nn=mu(sb(p,mu(ba,y/baba)),1/r);return 1;}V q=y<=0?oa:sb(O,bb);B=dt(D,q);C=dt(q,q)-r*r;h=B*B-C;if(h>0){t=-B-sqrtf(h);if(t<1e-4f||t>=tm)return 0;*T=t;*Nn=mu(ad(q,mu(D,t)),1/r);return 1;}}return 0;}
static int tr(V O,V D,float tm,float*T,V*n){int k=-1;*T=tm;for(int i=0;i<N;i++){float t;V m;if(hit(pr+i,O,D,*T,&t,&m)){*T=t;*n=m;k=i;}}return k;}
static int oc(V O,V D,float tm){for(int i=0;i<N;i++){float t;V m;if(hit(pr+i,O,D,tm,&t,&m))return 1;}return 0;}
static void mat(P*o,V p,V*n,float*c){
  float a=1,g=ns(p.x*5,p.y*5,p.z*5)*.5f+ns(p.x*17,p.y*17,p.z*17)*.3f+ns(p.x*50,p.y*50,p.z*50)*.2f;float hl=sqrtf(n->x*n->x+n->y*n->y);float u,w;
  if(hl>.01f){float ux=-n->y/hl,uy=n->x/hl;u=p.x*ux+p.y*uy;w=p.z/hl;}else{u=p.x;w=p.y;}
  switch(o->m){
  case 0:a=.9f+.2f*g;break;
  case 1:{/* tuiles */if(n->z>.98f||n->z<.05f){a=.85f+.3f*g;break;}float r=w*15.f,f=r-floorf(r);float cu=u*17.f+(((int)floorf(r))&1)*.5f,fu=cu-floorf(cu);float id=h3((int)floorf(cu),(int)floorf(r),o->n);a=(.8f+.34f*id)*(f<.2f?.62f:1.f)*(.78f+.3f*sinf(fu*3.1416f));a*=.92f+.16f*g;break;}
  case 2:{/* pierres */float r=(hl>.01f?p.z:p.y)*9.f,f=r-floorf(r);float cu=u*4.5f+(((int)floorf(r))&1)*.5f,fu=cu-floorf(cu);if(n->z>.7f){a=.9f+.2f*g;break;}a=(.88f+.22f*h3((int)floorf(cu),(int)floorf(r),7))*((f<.09f||fu<.045f)?.74f:1.f)*(.9f+.2f*g);break;}
  case 3:{/* bois */float r=(hl>.01f&&n->z<.9f?u:p.x)*16.f,f=r-floorf(r);a=(.76f+.4f*h3((int)floorf(r),0,3))*(f<.14f?.65f:1.f)*(.85f+.3f*ns(p.x*4,p.y*4,p.z*40));break;}
  case 4:{/* rangs de culture selon x */float f=sinf(p.y*44.f);a=.8f+.28f*f+.3f*(g-.5f);break;}
  case 5:{/* marbre */float q=ns(p.x*4+g*2,p.y*4,p.z*3);a=.93f+.09f*g-(fabsf(q-.5f)<.03f?.09f:0);break;}
  case 6:{/* feuillage */float q=ns(p.x*26,p.y*26,p.z*26);a=.62f+.72f*q;*n=nz(ad(*n,mu(v(ns(p.x*22,p.y*22,p.z*22)-.5f,ns(p.x*22+9,p.y*22,p.z*22)-.5f,ns(p.x*22,p.y*22+9,p.z*22)-.5f),1.7f)));break;}
  case 7:{/* paille */float q=ns(u*60,w*7,3);a=.68f+.62f*q;if(hl>.05f){float r=w*7,f=r-floorf(r);if(f<.12f)a*=.74f;}break;}
  case 8:{/* roche */float q=ns(p.x*3,p.y*3,p.z*5)*.6f+ns(p.x*12,p.y*12,p.z*18)*.4f;a=.72f+.5f*q;*n=nz(ad(*n,mu(v(ns(p.x*16,p.y*16,p.z*22)-.5f,ns(p.x*16+9,p.y*16,p.z*22)-.5f,ns(p.x*16,p.y*16+9,p.z*22)-.5f),.55f)));break;}
  case 9:{/* dalles */float r=p.x*4.f,s=p.y*4.f+(((int)floorf(r))&1)*.5f;float f=r-floorf(r),e=s-floorf(s);a=(.86f+.22f*h3((int)floorf(r),(int)floorf(s),5))*((f<.06f||e<.06f)?.76f:1.f)*(.92f+.16f*g);break;}
  case 10:{/* crépi */a=.93f+.14f*g;if(p.z<.09f)a*=.8f+p.z*2.2f;break;}
  case 11:{/* terre */a=.72f+.56f*g;break;}
  case 12:a=1;break;}
  c[0]=o->col[0]*a;c[1]=o->col[1]*a;c[2]=o->col[2]*a;}
int main(){int W,H;float S,ox,oy;if(scanf("%d %d %f %f %f %d",&W,&H,&S,&ox,&oy,&N)!=6)return 1;pr=calloc(N,sizeof(P));
  for(int i=0;i<N;i++){P*o=pr+i;if(scanf("%d %d %f %f %f %f",&o->t,&o->m,&o->col[0],&o->col[1],&o->col[2],&o->lum)!=6)return 2;
    if(o->t==0){if(scanf("%f %f %f %f %d",&o->c.x,&o->c.y,&o->c.z,&o->R,&o->n)!=5)return 3;for(int k=0;k<o->n;k++)for(int j=0;j<4;j++)if(scanf("%f",&o->pl[k][j])!=1)return 4;}
    else{int n=o->t==3?7:6;for(int k=0;k<n;k++)if(scanf("%f",o->p+k)!=1)return 5;float*p=o->p;
      if(o->t==1){o->c=v(p[0],p[1],p[2]);o->R=fmaxf(p[3],fmaxf(p[4],p[5]));}
      else if(o->t==2){float h=(p[3]-p[2])/2,r=fmaxf(p[4],p[5]);o->c=v(p[0],p[1],p[2]+h);o->R=sqrtf(h*h+r*r);}
      else{V a=v(p[0],p[1],p[2]),b=v(p[3],p[4],p[5]);o->c=mu(ad(a,b),.5f);V d=sb(b,a);o->R=sqrtf(dt(d,d))/2+p[6];}}}
  const float s2=.70710678f,ce=.8660254f,se=.5f;V D=v(-ce*s2,-ce*s2,-se),Rt=v(s2,-s2,0),Up=v(-se*s2,-se*s2,ce);V L=nz(v(-.42f,.80f,.86f));
  unsigned char*im=calloc(W*H,4),*om=calloc(W*H,1);const int A=5;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float c[3]={0,0,0},al=0,sh=0;for(int s=0;s<A*A;s++){float px=(x+(s%A+rn())/A-ox)/S,py=(oy-(y+(s/A+rn())/A))/S;V O=ad(ad(mu(Rt,px),mu(Up,py)),mu(D,-20));
      float T;V n;int k=tr(O,D,60,&T,&n);float tg=-O.z/D.z;
      if(k>=0&&T<tg+1e-3f){P*o=pr+k;V p=ad(O,mu(D,T));float m[3];V gn=n;mat(o,p,&n,m);V q=ad(p,mu(gn,.002f));al++;if(o->lum>0){for(int i=0;i<3;i++)c[i]+=o->col[i]*o->lum;continue;}
        V l=nz(ad(L,mu(v(rn()-.5f,rn()-.5f,rn()-.5f),.12f)));float d=dt(n,l);d=d>0&&dt(gn,l)>0&&!oc(q,l,30)?d:0;float am=0;for(int a=0;a<2;a++){float u=rn(),f=rn()*6.2831853f,r=sqrtf(u);V t=fabsf(n.z)<.9f?nz(v(-n.y,n.x,0)):v(1,0,0);V b=v(n.y*t.z-n.z*t.y,n.z*t.x-n.x*t.z,n.x*t.y-n.y*t.x);V w=ad(ad(mu(t,r*cosf(f)),mu(b,r*sinf(f))),mu(n,sqrtf(1-u)));if(dt(w,gn)<=0)continue;if(w.z<0){am+=.22f;continue;}if(!oc(q,w,1.6f))am+=.6f+.4f*w.z;}am*=.5f;
        c[0]+=m[0]*(d*1.62f+am*.50f+.05f);c[1]+=m[1]*(d*1.42f+am*.56f+.05f);c[2]+=m[2]*(d*1.10f+am*.70f+.07f);}
      else{V p=ad(O,mu(D,tg));p.z=.001f;V l=nz(ad(L,mu(v(rn()-.5f,rn()-.5f,rn()-.5f),.14f)));if(oc(p,l,30))sh+=.62f;float u=rn(),f=rn()*6.283f,r=sqrtf(u);if(oc(p,v(r*cosf(f),r*sinf(f),sqrtf(1-u)),.5f))sh+=.3f;}}
    int i=(y*W+x);if(al>0){for(int k=0;k<3;k++){float q=c[k]/al;q=q/(1+q*.18f);q=powf(q<0?0:q>1?1:q,1/2.2f);im[i*4+k]=q*255+.5f;}im[i*4+3]=al/(A*A)*255+.5f;}
    float w=sh/(A*A-al>0?A*A-al:1);om[i]=(al>0?fminf(1,w)*(1-0*al):fminf(1,w))*255;if(al==A*A)om[i]=150;}
  fwrite(im,4,W*H,stdout);fwrite(om,1,W*H,stdout);return 0;}
