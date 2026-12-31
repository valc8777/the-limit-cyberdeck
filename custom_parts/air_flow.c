// Air through the deck: a coarse 3D flow model (lattice Boltzmann, D3Q19, 3 mm cells) and the air temperature that follows from it.
// usage: air_flow MESH.stl SPEC SECONDS THREADS [DUMP]     (air.py writes SPEC and reads the answers)
// Good for comparing layouts. Not a measurement: 3 mm cells, straight-line fan curves, smooth heat sources.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#define H 0.003
#define NX 114
#define NY 90
#define NZ 72
#define N (NX*NY*NZ)
#define ID(i,j,k) (((k)*NY+(j))*NX+(i))
static const double X0=-171, Y0=-135, Z0=-84;                 // mm, deck axes
static const int C[19][3]={{0,0,0},{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1},{1,1,0},{-1,-1,0},{1,-1,0},{-1,1,0},{1,0,1},{-1,0,-1},{1,0,-1},{-1,0,1},{0,1,1},{0,-1,-1},{0,1,-1},{0,-1,1}};
static const int OP[19]={0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,18,17};
#define A3 (1/3.f)
#define A18 (1/18.f)
#define A36 (1/36.f)
static const float W[19]={A3,A18,A18,A18,A18,A18,A18,A36,A36,A36,A36,A36,A36,A36,A36,A36,A36,A36,A36};
static unsigned char typ[N];                                  // 0 air, 1 solid, 2 outside
typedef struct{char nm[32];int ax;double c[3],d,depth;int dir;double Pmax,Qmax,K;double Q,force,area;int cells,clash;} Fan; static Fan fan[8]; static int nfan;
typedef struct{char nm[32];double b[6];double K;double q,qin,tq;} Box; static Box vent[40],heat[60],plug[60],mix[8]; static int nvent,nheat,nplug,nmix;
static double dt=2.5e-4, ztop=123, U=4; static int nt=4, avg=0;
static double cc(int w,int i){return (w==0?X0:w==1?Y0:Z0)+3*(i+.5);}
static int in(const double*b,double x,double y,double z){return x>=b[0]&&x<=b[3]&&y>=b[1]&&y<=b[4]&&z>=b[2]&&z<=b[5];}
static void voxel(const char*fn){
  FILE*f=fopen(fn,"rb"); if(!f){puts("no mesh");exit(1);} char h[80]; unsigned n; if(fread(h,1,80,f)!=80||fread(&n,4,1,f)!=1)exit(1);
  int sx=NX*2,sy=NY*2; typedef struct{float z;int s;int nx;}Hit; int cap=1<<20; Hit*hit=malloc(sizeof(Hit)*(size_t)cap); int*head=malloc(4L*sx*sy); memset(head,-1,4L*sx*sy); int nh=0;
  for(unsigned t=0;t<n;t++){ unsigned char r[50]; if(fread(r,1,50,f)!=50)break; float v[9]; memcpy(v,r+12,36); double p[3][3];
    for(int a=0;a<3;a++){p[a][0]=-v[a*3+1];p[a][1]=v[a*3];p[a][2]=v[a*3+2];}            // the assembly's axes to the deck's
    double A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[2][0]-p[0][0])*(p[1][1]-p[0][1]); if(fabs(A)<1e-9)continue;
    double lo[2],hi[2]; for(int w=0;w<2;w++){lo[w]=fmin(p[0][w],fmin(p[1][w],p[2][w]));hi[w]=fmax(p[0][w],fmax(p[1][w],p[2][w]));}
    int i0=ceil((lo[0]-X0-.7537)/1.5),i1=floor((hi[0]-X0-.7537)/1.5),j0=ceil((lo[1]-Y0-.7511)/1.5),j1=floor((hi[1]-Y0-.7511)/1.5);
    if(i0<0)i0=0; if(j0<0)j0=0; if(i1>=sx)i1=sx-1; if(j1>=sy)j1=sy-1;
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){ double x=X0+.7537+1.5*i,y=Y0+.7511+1.5*j;
      double a=((p[1][0]-x)*(p[2][1]-y)-(p[2][0]-x)*(p[1][1]-y))/A,b=((p[2][0]-x)*(p[0][1]-y)-(p[0][0]-x)*(p[2][1]-y))/A,c=1-a-b;
      if(a<0||b<0||c<0)continue; if(nh==cap){cap*=2;hit=realloc(hit,sizeof(Hit)*(size_t)cap);} hit[nh].z=a*p[0][2]+b*p[1][2]+c*p[2][2]; hit[nh].s=A>0?1:-1; hit[nh].nx=head[j*sx+i]; head[j*sx+i]=nh++;} }
  fclose(f); unsigned char*cnt=calloc(N,1);
  for(int j=0;j<sy;j++)for(int i=0;i<sx;i++)for(int k=0;k<NZ*2;k++){ double z=Z0+.75+1.5*k; int w=0; for(int q=head[j*sx+i];q>=0;q=hit[q].nx) if(hit[q].z>z)w+=hit[q].s; if(w>0)cnt[ID(i/2,j/2,k/2)]++; }
  for(int q=0;q<N;q++)typ[q]=cnt[q]>=4; free(hit);free(head);free(cnt);
}
// ---- compact lists: air cells first, then the outside cells that touch them
static int M,MA,*cell,*slot,*nb; static float *f0,*f1,*u_,*Kc; static signed char*fi; static double*um;
static inline void feq(float r,float u,float v,float w,float*o){float q=1.5f*(u*u+v*v+w*w);for(int a=0;a<19;a++){float c=3*(C[a][0]*u+C[a][1]*v+C[a][2]*w);o[a]=W[a]*r*(1+c+.5f*c*c-q);}}
static void part(int a0,int a1){
  for(int s=a0;s<a1;s++){ float f[19],e[19]; const int*n=nb+19L*s; float*o=f1+19L*s;
    if(s>=MA){ float u=0,v=0,w=0;int c=0; for(int a=1;a<7;a++){int m=n[a]; if(m>=0){u+=u_[3*m];v+=u_[3*m+1];w+=u_[3*m+2];c++;}} if(c){u/=c;v/=c;w/=c;} feq(1,u,v,w,o); continue; }
    for(int a=0;a<19;a++)f[a]=f0[n[a]];
    float r=0,u=0,v=0,w=0; for(int a=0;a<19;a++)r+=f[a];
    u=f[1]-f[2]+f[7]-f[8]+f[9]-f[10]+f[11]-f[12]+f[13]-f[14]; v=f[3]-f[4]+f[7]-f[8]-f[9]+f[10]+f[15]-f[16]+f[17]-f[18]; w=f[5]-f[6]+f[11]-f[12]-f[13]+f[14]+f[15]-f[16]-f[17]+f[18]; u/=r;v/=r;w/=r;
    float g[3]={0,0,0}; int q=fi[s]; if(q>=0)g[fan[q].ax]=fan[q].dir*fan[q].force;
    if(Kc[s]>0){ float z=sqrtf(u*u+v*v+w*w),c=.5f*Kc[s]*z; c=c/(1+c); g[0]-=c*u;g[1]-=c*v;g[2]-=c*w; }
    u+=.5f*g[0];v+=.5f*g[1];w+=.5f*g[2]; float z=sqrtf(u*u+v*v+w*w); if(z>.28f){z=.28f/z;u*=z;v*=z;w*=z;}
    u_[3*s]=u;u_[3*s+1]=v;u_[3*s+2]=w; feq(r,u,v,w,e); float P[6]={0};
    for(int a=1;a<19;a++){float d=f[a]-e[a];const int*c=C[a];P[0]+=c[0]*c[0]*d;P[1]+=c[1]*c[1]*d;P[2]+=c[2]*c[2]*d;P[3]+=c[0]*c[1]*d;P[4]+=c[0]*c[2]*d;P[5]+=c[1]*c[2]*d;}
    const float t0=.512f; float Pm=sqrtf(P[0]*P[0]+P[1]*P[1]+P[2]*P[2]+2*(P[3]*P[3]+P[4]*P[4]+P[5]*P[5])),tau=.5f*(t0+sqrtf(t0*t0+18*1.41421f*.0256f*Pm/r)),om=1/tau,G=1-.5f*om;
    int forced=q>=0||Kc[s]>0;
    for(int a=0;a<19;a++){float X=C[a][0],Y=C[a][1],Z=C[a][2]; float y=(X*X-A3)*P[0]+(Y*Y-A3)*P[1]+(Z*Z-A3)*P[2]+2*(X*Y*P[3]+X*Z*P[4]+Y*Z*P[5]); o[a]=e[a]+(1-om)*4.5f*W[a]*y;}
    if(forced)for(int a=0;a<19;a++){float X=C[a][0],Y=C[a][1],Z=C[a][2],cu=X*u+Y*v+Z*w; o[a]+=G*r*W[a]*(3*((X-u)*g[0]+(Y-v)*g[1]+(Z-w)*g[2])+9*cu*(X*g[0]+Y*g[1]+Z*g[2]));}
    if(avg){um[3*s]+=u;um[3*s+1]+=v;um[3*s+2]+=w;} }
}
static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER; static pthread_cond_t cv=PTHREAD_COND_INITIALIZER; static int waiting,turn_; static long steps,step_; static double Qlog[8];
static void after(void){                                      // once per step: swap, and set each fan's push from its own flow
  float*t=f0;f0=f1;f1=t; step_++; double S[8]={0}; static int*fl,nf=-1; if(nf<0){nf=0;fl=malloc(4L*MA);for(int s=0;s<MA;s++)if(fi[s]>=0)fl[nf++]=s;}
  for(int z=0;z<nf;z++){int s=fl[z];S[(int)fi[s]]+=u_[3*s+fan[(int)fi[s]].ax];}
  for(int q=0;q<nfan;q++){Fan*F=fan+q; double Q=F->dir*S[q]/F->cells*H/dt*F->area; F->Q=.98*F->Q+.02*Q; double p=F->Pmax*(1-F->Q/F->Qmax); if(p>F->Pmax)p=F->Pmax; double ramp=step_<1200?step_/1200.:1; F->force=ramp*p/1.2/(F->cells*H*H*H/F->area)*dt*dt/H; if(avg)Qlog[q]+=Q;}
  if(step_==steps*3/5)avg=1;
}
static void*work(void*a){long t=(long)a; for(long s=0;s<steps;s++){ part((long)M*t/nt,(long)M*(t+1)/nt); pthread_mutex_lock(&mu); int me=turn_; if(++waiting==nt){waiting=0;turn_++;after();pthread_cond_broadcast(&cv);}else while(me==turn_)pthread_cond_wait(&cv,&mu); pthread_mutex_unlock(&mu);} return 0;}
// m3/s from air cell s through its face a
static double face(int s,int a,int m){int w=C[a][0]?0:C[a][1]?1:2,g=C[a][w]; if(typ[m]==1)return 0; double x=um[3*s+w]; if(typ[m]==0)x=.5*(x+um[3*slot[m]+w]); return g*x*H/dt*H*H;}
static double mixing(double x,double y,double z){for(int q=0;q<nmix;q++)if(in(mix[q].b,x,y,z))return mix[q].K; return 3e-4;}
static double *dg,*of,*ff; static int*on;
static void mul(const double*x,double*y){for(int s=0;s<MA;s++){double v=dg[s]*x[s];for(int a=0;a<6;a++){int m=on[6L*s+a]; if(m>=0)v-=of[6L*s+a]*x[m];} y[s]=v/dg[s];}}
static double dot(const double*a,const double*b){double s=0;for(int i=0;i<MA;i++)s+=a[i]*b[i];return s;}
static int rd(FILE*f,Box*B){return fscanf(f,"%31s %lf %lf %lf %lf %lf %lf %lf",B->nm,B->b,B->b+1,B->b+2,B->b+3,B->b+4,B->b+5,&B->K)==8;}
int main(int c,char**v){
  voxel(v[1]); FILE*f=fopen(v[2],"r"); char k[32]; double secs=atof(v[3]); nt=atoi(v[4]); int ok=1;
  while(ok&&fscanf(f,"%31s",k)==1){
    if(!strcmp(k,"fan")){Fan*F=fan+nfan++; ok=fscanf(f,"%31s %d %lf %lf %lf %lf %lf %d %lf %lf %lf",F->nm,&F->ax,F->c,F->c+1,F->c+2,&F->d,&F->depth,&F->dir,&F->Pmax,&F->Qmax,&F->K)==11;}      // c: middle of the fan's outer face, on the wall's inside
    else if(!strcmp(k,"top"))ok=fscanf(f,"%lf",&ztop)==1; else if(!strcmp(k,"loss"))ok=fscanf(f,"%lf",&U)==1;
    else if(!strcmp(k,"solid"))ok=rd(f,plug+nplug++); else if(!strcmp(k,"vent"))ok=rd(f,vent+nvent++); else if(!strcmp(k,"heat"))ok=rd(f,heat+nheat++); else if(!strcmp(k,"mix"))ok=rd(f,mix+nmix++); else ok=0; }
  if(!ok){printf("bad line: %s\n",k);return 1;}
  float*Kx=calloc(N,4); signed char*fg=malloc(N); memset(fg,-1,N);
  for(int z=0;z<NZ;z++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){ int id=ID(i,j,z); double p[3]={cc(0,i),cc(1,j),cc(2,z)}; int out=fabs(p[0])>165||fabs(p[1])>130||p[2]<-78||p[2]>ztop;
    for(int q=0;q<nplug;q++)if(in(plug[q].b,p[0],p[1],p[2]))typ[id]=plug[q].K>0;
    for(int q=0;q<nvent;q++){double*b=vent[q].b; if(in(b,p[0],p[1],p[2])){typ[id]=0; if(vent[q].K>0)Kx[id]=vent[q].K/(fmin(b[3]-b[0],fmin(b[4]-b[1],b[5]-b[2]))/3);}}
    for(int q=0;q<nfan;q++){Fan*F=fan+q; int a=F->ax,b=1-a,was=typ[id]; double s=F->c[a]>0?1:-1,t=(F->c[a]-p[a])*s,r=hypot(p[b]-F->c[b],p[2]-F->c[2]);      // t: how far inside the wall's inner face
      if(was==1&&t>1&&t<F->depth&&fabs(p[b]-F->c[b])<F->d/2+1&&fabs(p[2]-F->c[2])<F->d/2+1)F->clash++;
      if(t>0&&t<F->depth&&r>F->d/2&&fabs(p[b]-F->c[b])<=F->d/2+4&&fabs(p[2]-F->c[2])<=F->d/2+2)typ[id]=1;
      if(r<=F->d/2&&t>-3.1&&t<F->depth+1.5){typ[id]=0; if(t<0)Kx[id]=F->K; else if(t<F->depth)fg[id]=q;} }
    if(out)typ[id]=2; }
  char*seen=calloc(N,1); int*st=malloc(4L*N),ns=0; for(int q=0;q<N;q++)if(typ[q]==2){seen[q]=1;st[ns++]=q;}      // sealed pockets of air hold still
  while(ns){int q=st[--ns],i=q%NX,j=q/NX%NY,z=q/NX/NY; for(int a=1;a<7;a++){int x=i+C[a][0],y=j+C[a][1],h=z+C[a][2]; if(x<0||y<0||h<0||x>=NX||y>=NY||h>=NZ)continue; int m=ID(x,y,h); if(!seen[m]&&typ[m]==0){seen[m]=1;st[ns++]=m;}}}
  slot=malloc(4L*N); cell=malloc(4L*N); memset(slot,-1,4L*N); for(int q=0;q<N;q++)if(typ[q]==0){if(!seen[q]){typ[q]=1;}else{slot[q]=M;cell[M++]=q;}} MA=M;
  for(int s=0;s<MA;s++){int q=cell[s],i=q%NX,j=q/NX%NY,z=q/NX/NY; for(int a=1;a<19;a++){int m=ID(i+C[a][0],j+C[a][1],z+C[a][2]); if(typ[m]==2&&slot[m]<0){slot[m]=M;cell[M++]=m;}}}
  f0=malloc(76L*M);f1=malloc(76L*M);u_=calloc(3L*M,4);um=calloc(3L*M,8);Kc=calloc(M,4);fi=malloc(M);nb=malloc(76L*M);
  for(int s=0;s<M;s++){int q=cell[s],i=q%NX,j=q/NX%NY,z=q/NX/NY; Kc[s]=Kx[q];fi[s]=typ[q]==0?fg[q]:-1; if(fi[s]>=0)fan[(int)fi[s]].cells++;
    for(int a=0;a<19;a++){ if(s<MA){int m=ID(i-C[a][0],j-C[a][1],z-C[a][2]); nb[19L*s+a]=typ[m]==1?19*s+OP[a]:19*slot[m]+a;}
      else {int x=i+C[a][0],y=j+C[a][1],h=z+C[a][2]; int m=x<0||y<0||h<0||x>=NX||y>=NY||h>=NZ?-1:ID(x,y,h); nb[19L*s+a]=m>=0&&typ[m]==0?slot[m]:-1;}}
    feq(1,0,0,0,f0+19L*s);feq(1,0,0,0,f1+19L*s);}
  for(int q=0;q<nfan;q++)fan[q].area=M_PI*fan[q].d*fan[q].d/4e6;
  steps=secs/dt; pthread_t th[16]; for(long t=0;t<nt;t++)pthread_create(th+t,0,work,(void*)t); for(int t=0;t<nt;t++)pthread_join(th[t],0);
  long na=steps-steps*3/5; for(long i=0;i<3L*MA;i++)um[i]/=na;
  printf("air_litres %.2f\n",MA*2.7e-5); for(int q=0;q<nfan;q++)printf("fan %s %.2f %d\n",fan[q].nm,Qlog[q]/na*3600,fan[q].clash);
  // ---- make the averaged flow conserve air exactly, cell by cell, so no heat is lost or invented
  ff=malloc(48L*MA); { double*ph=calloc(MA,8),*r=malloc(8L*MA),*p=malloc(8L*MA),*Ap=malloc(8L*MA),*nn=malloc(8L*MA),b2=0,ab=0,cor=0; int*m6=malloc(24L*MA);
    for(int s=0;s<MA;s++){int id=cell[s],i=id%NX,j=id/NX%NY,z=id/NX/NY; double d=0; int n=0; for(int a=1;a<7;a++){int m=ID(i+C[a][0],j+C[a][1],z+C[a][2]); double q=face(s,a,m); ff[6L*s+a-1]=q; m6[6L*s+a-1]=typ[m]==0?slot[m]:typ[m]==2?-2:-1; d+=q; if(typ[m]!=1)n++; if(typ[m]==2)ab+=fabs(q);} r[s]=p[s]=n?-d:0; nn[s]=n; b2+=r[s]*r[s];}
    double rr=b2; for(int it=0;it<4000&&rr>b2*1e-12;it++){double pa=0; for(int s=0;s<MA;s++){double v=nn[s]*p[s]; for(int a=0;a<6;a++){int m=m6[6L*s+a]; if(m>=0)v-=p[m];} Ap[s]=v; pa+=v*p[s];} double al=rr/pa,rn=0; for(int s=0;s<MA;s++){ph[s]+=al*p[s];r[s]-=al*Ap[s];rn+=r[s]*r[s];} double be=rn/rr; rr=rn; for(int s=0;s<MA;s++)p[s]=r[s]+be*p[s];}
    for(int s=0;s<MA;s++)for(int a=0;a<6;a++){int m=m6[6L*s+a]; if(m==-1)continue; double d=ph[s]-(m>=0?ph[m]:0); ff[6L*s+a]+=d; if(m==-2)cor+=fabs(d);} printf("fix %.3f\n",cor/ab); free(m6);free(ph);free(r);free(p);free(Ap);free(nn);}
  // ---- heat: put into the air cells touching each hot part, carried by the mean flow; some leaves through the case's walls
  dg=calloc(MA,8);of=calloc(6L*MA,8);on=malloc(24L*MA); double*src=calloc(MA,8),*T=calloc(MA,8); double tot=0; const double rc=1.17*1006;
  for(int q=0;q<nheat;q++){Box*Q=heat+q; int n=0; for(double g=3;g<=12&&!n;g+=3)for(int p=0;p<2;p++)for(int s=0;s<MA;s++){int id=cell[s];double B[6]={Q->b[0]-g,Q->b[1]-g,Q->b[2]-g,Q->b[3]+g,Q->b[4]+g,Q->b[5]+g}; if(!in(B,cc(0,id%NX),cc(1,id/NX%NY),cc(2,id/NX/NY)))continue; if(!p)n++; else src[s]+=Q->K/n;} if(n)tot+=Q->K;}
  double wall=0; double*wl=calloc(MA,8);
  for(int s=0;s<MA;s++){int id=cell[s],i=id%NX,j=id/NX%NY,z=id/NX/NY; double p[3]={cc(0,i),cc(1,j),cc(2,z)},D=mixing(p[0],p[1],p[2]);
    for(int a=1;a<7;a++){int m=ID(i+C[a][0],j+C[a][1],z+C[a][2]),w=(a-1)/2; on[6L*s+a-1]=-1; if(typ[m]==1){if((w==0&&fabs(p[0])>157)||(w==1&&fabs(p[1])>122)){dg[s]+=U*H*H/rc;wl[s]+=U*H*H;} continue;}
      double q=ff[6L*s+a-1],o=q<0?-q:0; if(typ[m]==0){o+=.5*(D+mixing(p[0]+3*C[a][0],p[1]+3*C[a][1],p[2]+3*C[a][2]))*H;on[6L*s+a-1]=slot[m];of[6L*s+a-1]=o;} dg[s]+=o;} if(dg[s]<1e-13)dg[s]=1e-13; }
  { double*r=malloc(8L*MA),*r0=malloc(8L*MA),*p=calloc(MA,8),*x=calloc(MA,8),*s_=malloc(8L*MA),*t=malloc(8L*MA); double b2=0,rho=1,al=1,w=1; int it=0;       // BiCGSTAB
    for(int s=0;s<MA;s++){r[s]=r0[s]=src[s]/rc/dg[s];b2+=r[s]*r[s];}
    for(;it<3000;it++){double rn=dot(r0,r),be=rn/rho*al/w; rho=rn; for(int s=0;s<MA;s++)p[s]=r[s]+be*(p[s]-w*x[s]); mul(p,x); al=rho/dot(r0,x); for(int s=0;s<MA;s++)s_[s]=r[s]-al*x[s]; mul(s_,t); w=dot(t,s_)/dot(t,t); for(int s=0;s<MA;s++){T[s]+=al*p[s]+w*s_[s];r[s]=s_[s]-w*t[s];} if(dot(r,r)<b2*1e-14)break;}
    double e=dot(r,r)/b2; if(!(e<1e-8))printf("warning heat not settled %g\n",e); }
  double out=0,inn=0,oq=0,lq=0,lh=0; for(int s=0;s<MA;s++){int id=cell[s],i=id%NX,j=id/NX%NY,z=id/NX/NY; wall+=wl[s]*T[s];
    for(int a=1;a<7;a++){int m=ID(i+C[a][0],j+C[a][1],z+C[a][2]); if(typ[m]!=2)continue; double q=ff[6L*s+a-1]; if(q>0){out+=q;oq+=q*T[s];}else inn-=q; int h=0;
      for(int V=0;V<nvent&&!h;V++){double b[6];for(int w=0;w<3;w++){b[w]=vent[V].b[w]-1.6;b[w+3]=vent[V].b[w+3]+1.6;} if(in(b,cc(0,i),cc(1,j),cc(2,z))){h=1;if(q>0){vent[V].q+=q;vent[V].tq+=q*T[s];}else vent[V].qin-=q;}}
      for(int F=0;F<nfan&&!h;F++){int A=fan[F].ax; if(hypot((A?cc(0,i):cc(1,j))-fan[F].c[1-A],cc(2,z)-fan[F].c[2])<=fan[F].d/2+2&&(A?cc(1,j):cc(0,i))*fan[F].c[A]>0)h=1;}
      if(!h&&q>0){lq+=q;lh+=q*T[s];} }}
  for(int V=0;V<nvent;V++)printf("vent %s %.2f %.2f %.1f\n",vent[V].nm,vent[V].q*3600,vent[V].qin*3600,vent[V].q>1e-9?vent[V].tq/vent[V].q:0);
  printf("leak %.2f %.1f\nflow %.2f %.2f\nheat %.1f %.1f %.1f\n",lq*3600,lq>1e-9?lh/lq:0,out*3600,inn*3600,tot,oq*rc,wall);
  for(int q=0;q<nheat;q++){Box*Q=heat+q; double Ts=0,S=0,thru=0; int n=0; double B[6],D[6]; for(int w=0;w<3;w++){B[w]=Q->b[w]-6;B[w+3]=Q->b[w+3]+6;D[w]=Q->b[w]-9;D[w+3]=Q->b[w+3]+9;}
    for(int s=0;s<MA;s++){int id=cell[s],i=id%NX,j=id/NX%NY,z=id/NX/NY; double x=cc(0,i),y=cc(1,j),h=cc(2,z); if(in(B,x,y,h)){n++;Ts+=T[s];S+=sqrt(um[3*s]*um[3*s]+um[3*s+1]*um[3*s+1]+um[3*s+2]*um[3*s+2])*H/dt;}
      if(in(D,x,y,h))for(int a=1;a<7;a++)if(!in(D,x+3*C[a][0],y+3*C[a][1],h+3*C[a][2])){double u=ff[6L*s+a-1]; if(u<0)thru-=u;}}
    printf("part %s %.1f %.2f %.3f %.1f\n",Q->nm,Q->K,thru*3600,n?S/n:0,n?Ts/n:-1);}
  if(c>5){FILE*g=fopen(v[5],"wb"); int hd[3]={NX,NY,NZ}; fwrite(hd,4,3,g); fwrite(typ,1,N,g); float*b=malloc(4L*N); for(int q=0;q<4;q++){memset(b,0,4L*N);for(int s=0;s<MA;s++)b[cell[s]]=q<3?um[3*s+q]*H/dt:T[s];fwrite(b,4,N,g);}fclose(g);}
  return 0; }
