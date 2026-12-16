#include <bits/stdc++.h>
using namespace std;
const int W=1481,H=921,Z=W*H,N=2*Z;
struct Pad{string net,ref;double x,y,dx,dy;int smd;int id(){return round(y*10)*W+round(x*10);}};
struct Ob{double x,y,dx,dy,r;int l;string net;bool via;};
vector<Ob>obs;
vector<Pad>pads;
map<string,vector<Pad>>nets;
int parent_[N],dist_[N],prev_[N];
bool bad[N],blockV[Z],target[N];unsigned char near_[N];
int x(int i){return i%W;}int y(int i){return i%Z/W;}int z(int i){return i/Z;}
ofstream out("work/B/routes.txt");
string net;double width;
void masks(){
 memset(bad,0,N);memset(blockV,0,Z);memset(near_,0,N);
 for(auto &o:obs){
 bool same=o.net==net;
 if(same&&!o.via)continue;
 for(int j=max(0,int((o.y-o.dy-o.r-1.05)*10));j<=min(H-1,int((o.y+o.dy+o.r+1.05)*10));j++)
 for(int i=max(0,int((o.x-o.dx-o.r-1.05)*10));i<=min(W-1,int((o.x+o.dx+o.r+1.05)*10));i++){
 double u=max(0.,abs(i*.1-o.x)-o.dx),v=max(0.,abs(j*.1-o.y)-o.dy),d=sqrt(u*u+v*v)-o.r;
 int index=j*W+i;
 if(d<.52)blockV[index]=true;
 if(same)continue;
 for(int l=0;l<2;l++)if(o.l==2||o.l==l){
 int a=index+l*Z;
 if(d<.180+width/2)bad[a]=true;
 if(d<.32+width/2)near_[a]=4;
 else if(d<.54+width/2 && !near_[a])near_[a]=1;
 }
 }
 }
}
int vias=0;const int dirs[8]={1,1+W,W,W-1,-1,-1-W,-W,-W+1};
void emit(int a,int b){
 if(a==b)return;
 if(z(a)!=z(b)){
 out<<net<<" V "<<x(a)*.1<<" "<<y(a)*.1<<" 0 0 .62\n";
 obs.push_back({x(a)*.1,y(a)*.1,0,0,.31,2,net,true});vias++;
 }else out<<net<<" "<<z(a)<<" "<<x(a)*.1<<" "<<y(a)*.1<<" "<<x(b)*.1<<" "<<y(b)*.1<<" "<<width<<"\n";
}
bool route(Pad s,vector<int>&tree,bool gnd){
 masks();memset(target,0,N);memset(dist_,0x3f,sizeof dist_);
 for(int v:tree)target[v]=1;
 int center=tree.size()?tree[0]:s.id(),mn=INT_MAX;
 for(int v:tree){int d=abs(x(v)-x(s.id()))+abs(y(v)-y(s.id()));if(d<mn)mn=d,center=v;}
 auto est=[&](int a){int dx=abs(x(a)-x(center)),dy=abs(y(a)-y(center));return gnd?0:19*max(dx,dy)+7*min(dx,dy);};
 priority_queue<tuple<int,int,int>>q;
 for(int l=(s.smd==2);l<=(s.smd==1?0:1);l++){
 int a=s.id()+l*Z;if(bad[a])continue;
 dist_[a]=0;parent_[a]=-1;prev_[a]=-1;q.emplace(-est(a),0,a);}
 int end=-1;
 int visits=0;while(!q.empty() && ++visits<900000){
 auto [_,cost,a]=q.top();q.pop();if(dist_[a]!=cost)continue;
 if(gnd?(!blockV[a%Z]&&!bad[(a+Z)%N]):target[a]){end=a;break;}
 for(int k=0;k<(gnd?8:9);k++){
 int b=k==8?(a+Z)%N:a+dirs[k];
 if(x(b)<10||x(b)>=W-10||y(b)<10||y(b)>=H-10||bad[b])continue;
 if(k==8&&blockV[a%Z])continue;
 int c=cost+(k==8?470:10+4*(k%2)+((prev_[a]>=0&&prev_[a]!=k)?29:0)+near_[b]+(z(b)&&net!="VN"&&net!="VP"?1:0));
 if(c>=dist_[b])continue;
 parent_[b]=a;prev_[b]=k;dist_[b]=c;q.emplace(-c-est(b),c,b);
 }
 }
 if(end==-1){cerr<<"visits "<<visits<<" ";cerr<<"FAILED "<<s.ref<<" "<<net<<"\n";return false;}
 int a=end,start=end;
 if(gnd)emit(a,a+Z);
 for(;a!=-1;){
 tree.push_back(a);obs.push_back({x(a)*.1,y(a)*.1,0,0,width/2,z(a),net,false});
 int b=parent_[a];if(b==-1){emit(start,a);break;}
 if(z(a)!=z(b)){emit(start,a);emit(a,b);start=b;}
 else if(parent_[b]<0||a-b!=b-parent_[b]){emit(start,b);start=b;}
 a=b;
 }
 if(!s.smd)tree.push_back((a+Z)%N);
 return true;
}
int main(){
 ifstream file("work/B/pads.txt");Pad p;
 while(file>>p.net>>p.ref>>p.x>>p.y>>p.dx>>p.dy>>p.smd){
 pads.push_back(p);
 if(p.ref[0]=='H')p.dx=p.dy=3.05;
 obs.push_back({p.x,p.y,p.dx,p.dy,0,p.smd?0:2,p.net,true});
 // Inner fan-out under the LQFP on selected slow GPIOs. Leave the clock and bypass pins clear.
 if(p.ref.substr(0,3)=="U7."){
 int k=stoi(p.ref.substr(3));
 if(set<int>{7,14,15,16,17,22,29,33,37,38,39,40,41,46,56,58,60,62}.count(k)){
   net=p.net; width=.16;int a=p.id();
   if(k==15)p.x=26.6; else if(k==17)p.y=41.55;else if(k==38||k==40)p.x=k==38?43.3:41.6;else if(k<17)p.x=30.1;
   else if(k<33)p.y=37.9;
   else if(k<49)p.x=37.9;
   else p.y=30.1;
   int b=p.id();emit(a,b);emit(b,b+Z);
   obs.push_back({(x(a)+x(b))*.05,(y(a)+y(b))*.05,abs(x(a)-x(b))*.05,abs(y(a)-y(b))*.05,.08,0,net,false});
   p.smd=2;
 }
 }
 nets[p.net].push_back(p);
 }
 // DCDC body keepout between connector rows. Permit top-side escapes towards -Y.
 obs.push_back({37.2,69.0,8.8,2.05,0,2,"--",true});
 vector<string>order={"CLK8","VCAP","USB5","CC_A","CC_B","START","DC_IN","VP_RAW","VN_RAW","V5","VDDA","SCK","MOSI","GND","S_MONN","TX","FB_N","S_MONP","RX","OLED_SDA","OLED_SCL","SUM","NFB","DAC","FILT","LP1","VREF","MUX_EN","VN","VP","DIV1K","DIV100","DIV10","SEL","SPAN","DRV","KEY_MODE","KEY_UP","KEY_DOWN","KEY_OUT","SYNC_N","V3V3","ISO","OUT","BLEED","GATE","COIL_N","COIL_P","RNG0","RNG1","ARM","KEY_STEP"};
 for(auto [n,v]:nets)if(n!="-"&&find(order.begin(),order.end(),n)==order.end())order.push_back(n);
 for(auto n:order){
 net=n;width=n=="V5"||n=="DC_IN"||n=="USB5"?.45:n=="VP"||n=="VN"||n=="VP_RAW"||n=="VN_RAW"?.32:n=="V3V3"||n=="GND"?.20:.18;
 vector<int>tree;auto rem=nets[n];
 if(n=="GND"){
 for(auto &s:rem)if(s.smd==1){tree.clear();route(s,tree,true);} continue;}
 if(rem.empty())continue; if(n=="KEY_STEP")reverse(rem.begin(),rem.end());
 int start=rem[0].id();tree.push_back(start+(rem[0].smd==2?Z:0));if(!rem[0].smd)tree.push_back(start+Z);rem.erase(rem.begin());
 while(rem.size()){
 int m=INT_MAX,ind=0;
 for(int i=0;i<(int)rem.size();i++)for(int a:tree){
 int b=rem[i].id();int d=abs(x(a)-x(b))+abs(y(a)-y(b));if(d<m)m=d,ind=i;}
 if(!route(rem[ind],tree,false)){width=.16;route(rem[ind],tree,false);}
 rem.erase(rem.begin()+ind);
 }
 }
 cerr<<"vias "<<vias<<endl;
}
