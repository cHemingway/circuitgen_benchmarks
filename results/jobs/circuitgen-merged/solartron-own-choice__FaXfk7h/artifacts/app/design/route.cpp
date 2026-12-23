#include <bits/stdc++.h>
using namespace std;
const int W=1341,H=481,Z=W*H,N=2*Z;
int X(int a){return a%W;}int Y(int a){return a%Z/W;}
int pt(int x,int y,int z=0){return x+y*W+z*Z;}
int dist(int u,int v){int a=abs(X(u)-X(v)),b=abs(Y(u)-Y(v));return 10*max(a,b)+4*min(a,b);}
struct Node {int f,g,a;bool operator<(const Node& b)const{return f==b.f?g<b.g:f>b.f;}};
int d[N],par[N],hops[N],target[N],epoch=0,ban[3][N],turn[9]={1,W+1,W,W-1,-1,-W-1,-W,1-W,0},old[N];
map<string,int> id;string name[400];
int number(string s){if(!id.count(s)){int i=id.size()+1;name[i]=s;id[s]=i;}return id[s];}
void mark(int &a,int n){if(!a)a=n;else if(a!=n)a=-1;}
void block(int n,double x,double y,double w,double h,int lay,bool pad=false,bool circle=false){
 for(int j=max(0,int(y-h-8));j<=min(H-1,int(y+h+8));j++)for(int i=max(0,int(x-w-8));i<=min(W-1,int(x+w+8));i++){
 double l=circle?hypot(i-x,j-y)-w:hypot(max(0.,abs(i-x)-w),max(0.,abs(j-y)-h));
 for(int z=0;z<2;z++)if(lay==z||lay==2){
 int p=pt(i,j,z);
 if(l<2.34)mark(ban[0][p],n);
 if(l<3.04)mark(ban[1][p],n);
 if(l<4.04)mark(ban[2][p],(pad&&l<3.15)?-1:n);
 }}}
struct Pad{int p;bool thru;string ref;};
map<int,vector<Pad>> pins;
bool plane(int n){string s=name[n];return s=="3V3"||s=="GND"||s=="ISO_5V"||s=="ISO_GND";}
int wide(int n){return name[n]=="VBUS"||name[n]=="SW_5V";}
int fails=0;
bool ok(int a,int n,int mode){int m=ban[mode][a];return !m||m==n;}
void emitvia(int p,int n){
 cout<<name[n]<<" V "<<X(p)<<" "<<Y(p)<<"\n";
 block(n,X(p),Y(p),2.5,2.5,2,true,true);
}
void emit(vector<int> &v,int n){
 for(int i=0;i<(int)v.size();i++){
 int a=v[i],z=a/Z;block(n,X(a),Y(a),wide(n)?1.5:.8,0,z,false,true);
 if(i+1<v.size()&&v[i+1]/Z!=z)emitvia(a,n);
 }
 for(int i=0,j=1;j<(int)v.size();j++){
 if(j+1<v.size()&&v[j]-v[j-1]==v[j+1]-v[j])continue;
 int a=v[i],c=v[j];i=j;
 if(a/Z==c/Z) cout<<name[n]<<" "<<a/Z<<" "<<X(a)<<" "<<Y(a)<<" "<<X(c)<<" "<<Y(c)<<" "<<(wide(n)?.30:.16)<<"\n";
 }}
vector<int> searchpath(int n,Pad p,vector<int> &tree,bool supply){
 ++epoch;priority_queue<Node> q;int mode=wide(n);
 int lx=W,ly=H,hx=0,hy=0;
 for(int a:tree){target[a]=epoch;lx=min(lx,X(a));hx=max(hx,X(a));ly=min(ly,Y(a));hy=max(hy,Y(a));}
 auto push=[&](int a,int g,int u){
 if(old[a]==epoch&&g>=d[a])return;
 int dx=max({0,lx-X(a),X(a)-hx}),dy=max({0,ly-Y(a),Y(a)-hy});
 int heur=supply?0:10*max(dx,dy)+4*min(dx,dy);
 d[a]=g;old[a]=epoch;par[a]=u;q.push({g+heur,g,a});
 };
 push(p.p,0,-1);if(p.thru)push(p.p+Z,0,-1);
 while(!q.empty()){
 auto [f,g,u]=q.top();q.pop();if(g!=d[u])continue;
 int x=X(u),y=Y(u),z=u/Z;
 bool via=ok(u,n,2)&&ok(u+(z?-Z:Z),n,2)&&x>7&&y>7&&x<W-8&&y<H-8;
 if((supply&&via)||target[u]==epoch){
 vector<int> v;for(int a=u;a!=-1;a=par[a])v.push_back(a);
 if(supply&&target[u]!=epoch)emitvia(u,n);return v;
 }
 if(supply&&g>1500)break;
 for(int i=0;i<8;i++){
 int a=u+turn[i];if(!ok(a,n,mode))continue;
 int cost=(i%2?14:10)+((par[u]!=-1&&u-par[u]!=turn[i])?20:0);
 if(!ok(a,n,1))cost+=1;
 push(a,g+cost,u);
 }
 if(!supply&&via)push(u+(z?-Z:Z),g+430,u);
 }
 cerr<<"FAIL "<<name[n]<<" "<<p.ref<<" "<<X(p.p)<<","<<Y(p.p)<<endl;fails++;return {};
}
void route(int n){
 string s=name[n];if(s=="-"||s=="USB_M"||s=="USB_P"||s=="DM"||s=="DP")return;
 auto v=pins[n];vector<int> tree;
 if(plane(n)){
 for(auto p:v)if(p.thru){tree.push_back(p.p);tree.push_back(p.p+Z);}
 for(auto p:v)if(!p.thru){
 auto path=searchpath(n,p,tree,true);emit(path,n);tree.insert(tree.end(),path.begin(),path.end());
 }return;
 }
 if(v.empty())return;
 auto first=v[0];tree.push_back(first.p);if(first.thru)tree.push_back(first.p+Z);
 v.erase(v.begin());
 while(v.size()){
 int best=INT_MAX,k=0;for(int i=0;i<v.size();i++)for(int a:tree)if(dist(v[i].p,a)<best)best=dist(v[i].p,a),k=i;
 auto p=v[k];v.erase(v.begin()+k);
 auto path=searchpath(n,p,tree,false);emit(path,n);
 tree.insert(tree.end(),path.begin(),path.end());if(p.thru)tree.push_back(p.p+Z);
 }}
int main(int argc,char**argv){
 int w,h,np,nf;cin>>w>>h>>np>>nf;
 for(int a=0;a<N;a++)if(X(a)<6||X(a)>=W-6||Y(a)<6||Y(a)>=H-6||abs(X(a)-800)<18)for(auto &arr:ban)arr[a]=-1;
 for(int i=0;i<np;i++){
 string s,r;double x,y,w,h;int t;cin>>s>>x>>y>>w>>h>>t>>r;
 int n=number(s);x*=10;y*=10;
 block(n,x,y,w*5,h*5,t?2:0,true,t&&w==h&&r!="J1.1"&&r!="J2.1");
 if(r=="J1.")block(-1,x,y,34,34,2,true,true);
 pins[n].push_back({pt(round(x),round(y)),bool(t),r});
 }
 for(int i=0;i<nf;i++){
 string s;double x,y,a,b,w;cin>>s>>x>>y>>a>>b>>w;
 for(int j=0;j<=200;j++)block(number(s),10*x+(a-x)*j/20,10*y+(b-y)*j/20,w*5,0,0,false,true);
 }
 // ground paddle stitching, outside land
 for(auto x:{1080,1100}){emitvia(pt(x,258),number("GND"));vector<int> stub;for(int y=258;y<=265;y++)stub.push_back(pt(x,y));emit(stub,number("GND"));}
 vector<string> order={"XIN","XOUT","XTAL","GND","3V3","SWCLK","SWDIO","1V1","ISO_GND","ISO_5V","VBUS","SW_5V"};
 for(int i=1;i<argc;i++)order.push_back(argv[i]);
 set<int> done;
 for(auto s:order)if(done.insert(number(s)).second)route(id[s]);
 vector<pair<int,int>> ix;
 for(auto [n,v]:pins)if(!done.count(n)&&v.size()>1)ix.push_back({dist(v.front().p,v.back().p),n});
 sort(ix.begin(),ix.end());for(auto [len,n]:ix)route(n);
 cerr<<"failed "<<fails<<endl;
}
