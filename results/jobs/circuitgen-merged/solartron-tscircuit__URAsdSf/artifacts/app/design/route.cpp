#include<bits/stdc++.h>
using namespace std;
const int W=1181,H=521,L=W*H,N=2*L,M=1e8;
int X(int z){return z%W;} int Y(int z){return z%L/W;}
struct pad{string net;double x,y,w,h;int through;int pos(){return round(x*10)+W*int(round(y*10));}};
vector<pad> pads;
map<string,vector<pad>> nets;
struct route{string net;double width;vector<int> line;};
vector<route> done;
int cost[N];bool block[N],via[L],target[N];int dista[N],prevv[N];
int dir[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
int metric(int a,int b){int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));return max(x,y)*10+min(x,y)*4;}
void setup(string n,double w){
 memset(cost,0,sizeof cost);memset(block,0,sizeof block);memset(via,0,sizeof via);memset(target,0,sizeof target);
 for(int i=0;i<L;i++)if(X(i)<9||X(i)>1171||Y(i)<9||Y(i)>511||abs(X(i)-790)<18)block[i]=block[i+L]=via[i]=1;
 for(auto &p:pads){
  bool diff=p.net!=n;
  for(int j=max(0,int((p.y-p.h/2-.65)*10));j<=min(H-1,int((p.y+p.h/2+.65)*10));j++)
   for(int i=max(0,int((p.x-p.w/2-.65)*10));i<=min(W-1,int((p.x+p.w/2+.65)*10));i++){
    int z=j*W+i;
    double dx=abs(p.x-i*.1),dy=abs(p.y-j*.1);
    double d=p.through?hypot(dx,dy)-p.w/2:hypot(max(0.,dx-p.w/2),max(0.,dy-p.h/2));
    if(diff&&d<.64){cost[z]=max(cost[z],d<.44?26:8);if(d<.58&&!p.through&&p.w<1.8&&p.h<1.8&&p.net!="_")via[z]=1;} if(d<.41)via[z]=1;
    if(diff&&d<.155+w/2-1e-6){block[z]=1;if(p.through)block[z+L]=1;}
   }
 }
 for(auto &r:done){
  bool diff=r.net!=n;
  for(int j=0;j<(int)r.line.size();j++){
   int z=r.line[j];bool v=j&&abs(z-r.line[j-1])==L;
   if(!v&&!diff)continue;
   double rad=v?.25:r.width/2;
   for(int a=-7;a<=7;a++)for(int b=-7;b<=7;b++){
    int k=z+a+b*W;double d=sqrt(a*a+b*b)/10;
    if(d<rad+.407)via[k%L]=1;
    if(diff&&d<rad+w/2+.14999){block[k]=1;if(v)block[k%L+(k<L?L:0)]=1;}
   }
  }
 }
}
bool solve(string n){
 bool plane=n=="GND_USB"||n=="GND_ISO"||n=="V3V3"||n=="V5_ISO";
 double width=plane||n=="V1V1"?.20:(n=="VBUS"||n=="VIN_SW"?.30:.15);
 setup(n,width);
 auto left=nets[n];vector<int> tree;
 auto mark=[&](int i){if(!target[i]){target[i]=1;tree.push_back(i);}};
 auto add=[&](pad p){mark(p.pos());if(p.through)mark(p.pos()+L);};
 if(!plane){add(left.front());left.erase(left.begin());}
 while(left.size()){
  int id=0,nearest=0,mind=M;
  if(!plane)for(int a:tree)for(int j=0;j<(int)left.size();j++){
   int d=metric(a,left[j].pos());if(d<mind)mind=d,id=j,nearest=a;
  }
  auto p=left[id];left.erase(left.begin()+id);
  if(plane&&p.through){add(p);continue;}
  using item=array<int,3>;priority_queue<item,vector<item>,greater<item>> q;
  vector<int> reset;
  auto push=[&](int z,int v,int parent){
   if(block[z]||v>=dista[z])return;
   if(dista[z]==M)reset.push_back(z);
   dista[z]=v;prevv[z]=parent;
   int h=plane?0:metric(z,nearest)*11/10;
   q.push({v+h,v,z});
  };
  push(p.pos(),0,-1);if(p.through)push(p.pos()+L,0,-1);
  int goal=-1,best=M;bool addVia=false;
  while(!q.empty()){
   auto [f,d,z]=q.top();q.pop();if(d!=dista[z])continue;
   if(d>=best)break;
   if(target[z]){goal=z;addVia=false;break;}
   if(plane&&!via[z%L]&&d+135<best)goal=z,best=d+135,addVia=true;
   for(int j=0;j<8;j++){
    int k=z+dir[j];int bend=prevv[z]>=0&&z-prevv[z]!=dir[j]?22:0;
    push(k,d+(j<4?10:14)+bend+cost[k],z);
   }
   if(!plane&&!via[z%L])push(z<L?z+L:z-L,d+295,z);
  }
  for(int k:reset)dista[k]=M;
  if(goal<0){cerr<<"blocked "<<n<<" at "<<p.x<<" "<<p.y<<endl;return false;}
  vector<int> path;
  if(addVia)path.push_back(goal+L);
  for(int z=goal;z>=0;z=prevv[z]){
   if(path.size()&&abs(z-path.back())==L){
    for(int i=-7;i<=7;i++)for(int j=-7;j<=7;j++)if(i*i+j*j<44)via[z%L+i+j*W]=1;
   }
   mark(z);path.push_back(z);
  }
  add(p);done.push_back({n,width,path});
 }
 return true;
}
int main(){
 fill(dista,dista+N,M);
 pad a;set<string> fixed={"_","USB_DP","USB_DM","DM","DP"};
 while(cin>>a.net>>a.x>>a.y>>a.w>>a.h>>a.through){pads.push_back(a);if(!fixed.count(a.net))nets[a.net].push_back(a);}
 vector<string> order={"XIN","XOUT","XTAL","GND_USB","V3V3","V1V1","VIN_SW","VBUS","GND_ISO","V5_ISO","CP_FAST","CP","PL_N","DIN","RCK","OE_N"};
 for(auto &[n,p]:nets)if(find(order.begin(),order.end(),n)==order.end())order.push_back(n);
 for(int k=0;k<8;k++){
  done.clear();vector<string> fail;
  for(auto n:order)if(!solve(n))fail.push_back(n);
  cerr<<"pass "<<k<<" unresolved "<<fail.size()<<endl;
  if(!fail.size())break; if(k==7)return 2;
  for(auto n:fail){
   auto it=find(order.begin(),order.end(),n);int idx=it-order.begin();order.erase(it);order.insert(order.begin()+max(0,idx/2-1),n);
  }
 }
 for(auto &r:done){
  cout<<r.net<<" "<<r.width;
  auto &v=r.line;
  for(int i=0;i<(int)v.size();i++){
   if(i>0&&i+1<v.size()&&v[i]-v[i-1]==v[i+1]-v[i])continue;
   cout<<" "<<X(v[i])<<" "<<Y(v[i])<<" "<<v[i]/L;
  }
  cout<<"\n";
 }
}
