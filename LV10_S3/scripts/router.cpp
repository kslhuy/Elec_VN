// Deterministic 0.125 mm routing grid. F.Cu preferred; reserve underside for return currents.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <queue>
#include <vector>
#include <map>
using namespace std;
constexpr int W=1121,H=721,S=W*H,N=S*2;
struct Shape {int id,layer; double x,y,dx,dy,r; bool pad=false,via=false;};
struct Pad {int id,p,th;string ref;};
vector<Shape> obstacles;
map<int,vector<Pad>> nets;
int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
int X(int p){return p%W;}
int Y(int p){return p%S/W;}
int Z(int p){return p/S;}
int xy(int x,int y){return y*W+x;}
int octile(int a,int b){
    int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));
    return 10*max(x,y)+4*min(x,y);
}
bool blocked[N],viaBlock[S],tree[N];
int dist0[N],prev0[N];
void block(const Shape&s,int id,double width){
    if(s.pad && s.dy<.18 && s.x>55 && s.x<63)width=.20;
    if(s.x>53 && s.x<65 && s.y>78 && s.y<84 && !s.pad && !s.via)width=.20;
    double tr=s.id==id?-1:s.r+.225+width/2;
    double vi=(s.via?.895:s.pad?(s.id==id?.46:.55):s.id==id?-1:s.r+.55);
    double rad=max(tr,vi);
    if(rad<=0)return;
    int xmin=max(0,int((s.x-s.dx-rad)*8)),xmax=min(W-1,int((s.x+s.dx+rad)*8)+1);
    int ymin=max(0,int((s.y-s.dy-rad)*8)),ymax=min(H-1,int((s.y+s.dy+rad)*8)+1);
    for(int y=ymin;y<=ymax;y++)for(int x=xmin;x<=xmax;x++){
        double a=max(0.,abs(x*.125-s.x)-s.dx),b=max(0.,abs(y*.125-s.y)-s.dy);
        int p=xy(x,y);
        if(vi>0&&a*a+b*b<vi*vi)viaBlock[p]=true;
        if(tr>0&&a*a+b*b<tr*tr){
            if(s.layer!=1)blocked[p]=true;
            if(s.layer!=0)blocked[p+S]=true;
        }
    }
}
void paint(int id,double w,int a,int b) {
    if(a==b)return;
    if(Z(a)!=Z(b)){
        cout<<"V "<<id<<" "<<X(a)<<" "<<Y(a)<<"\n";
        obstacles.push_back({id,2,X(a)*.125,Y(a)*.125,0,0,.325,false,true});
        block(obstacles.back(),id,w);return;
    }
    cout<<"T "<<id<<" "<<X(a)<<" "<<Y(a)<<" "<<X(b)<<" "<<Y(b)<<" "<<Z(a)<<" "<<w<<"\n";
    auto neck=[](int p){return X(p)>440 && X(p)<504 && Y(p)>634 && Y(p)<662;};
    if(neck(a)||neck(b))w=.2;
    int x=X(a),y=Y(a),n=max(abs(x-X(b)),abs(y-Y(b)));
    int sx=(X(b)-x)/n,sy=(Y(b)-y)/n;
    if(!sx||!sy)obstacles.push_back({id,Z(a),(x+X(b))*.0625,(y+Y(b))*.0625,
                      abs(x-X(b))*.0625,abs(y-Y(b))*.0625,w/2});
    else for(int i=0;i<=n;i++)obstacles.push_back({id,Z(a),(x+i*sx)*.125,(y+i*sy)*.125,0,0,w/2});
}
int main(){
    int num;
    cin>>num;
    for(int i=0;i<num;i++){
        int id,th; double x,y,w,h; string ref;
        cin>>id>>x>>y>>w>>h>>th>>ref;
        if(id==0 && ref[0]=='H')w=h=6.8;
        obstacles.push_back({id,th?2:0,x,y,w/2,h/2,0,true,false});
        int pos=xy(lround(x*8),lround(y*8));
        // Reserve straight breakouts at 0.5 mm pitch before routing other nets.
        if(ref=="U9.8"||ref=="U9.9"||ref=="U9.10"){
            int end=pos-(ref=="U9.8"?29:12);
            paint(id,.2,pos,end);pos=end;
        }
        if(id)nets[id].push_back({id,pos,th,ref});
    }

    int id,ground,pcost,bcost,control;
    double w;
    while(cin>>id>>w>>ground>>pcost>>bcost>>control){
        auto todo=nets[id];
        fill(blocked,blocked+N,false);fill(viaBlock,viaBlock+S,false);fill(tree,tree+N,false);
        for(const auto& o:obstacles)block(o,id,w);
        // Never cross the filter, gain, reference or attenuator with relay logic.
        if(control==2)block({0,1,42.0,63.5,4.9,2.2,0,true,false},id,w);
        if(control==1)block({0,2,76,66,35.5,14,0,true,false},id,w);
        vector<int> goals;
        auto add=[&](int p){ if(!tree[p]){goals.push_back(p);tree[p]=true;} };
        auto pad=[&](Pad t){add(t.p);if(t.th)add(t.p+S);};
        if(ground){
            todo.erase(remove_if(todo.begin(),todo.end(),[](Pad t){return t.th;}),todo.end());
        }else{
            pad(todo[0]);todo.erase(todo.begin());
        }
        while(!todo.empty()){
            int pick=0,target=-1,best=10000000;
            if(!ground)for(unsigned j=0;j<todo.size();j++)for(int v:goals){
                int d=octile(todo[j].p,v)+(Z(v)&&!todo[j].th?150:0);
                if(d<best){best=d;pick=j;target=v;}
            }
            Pad t=todo[pick];todo.erase(todo.begin()+pick);
            if(tree[t.p]||(t.th&&tree[t.p+S])){pad(t);continue;}
            using Entry=pair<int,int>;
            priority_queue<Entry,vector<Entry>,greater<Entry>> pq;
            fill(dist0,dist0+N,100000000);
            auto push=[&](int u,int from,int d){
                if(dist0[u]<=d||blocked[u])return;
                dist0[u]=d;prev0[u]=from;
                pq.emplace(d+(ground?0:octile(u,target)),u);
            };
            push(t.p,-1,0);if(t.th)push(t.p+S,-1,0);
            int last=-1;
            while(!pq.empty()){
                auto e=pq.top();pq.pop();int p=e.second;
                if(e.first>dist0[p]+(ground?0:octile(p,target)))continue;
                if(tree[p]||(ground&&!viaBlock[p])){last=p;break;}
                int x=X(p),y=Y(p),z=Z(p);
                for(int k=0;k<8;k++){
                    int xx=x+dx[k],yy=y+dy[k];
                    if(xx<9||yy<9||xx>=W-9||yy>=H-9)continue;
                    int q=xy(xx,yy)+z*S;
                    int turn=(prev0[p]>=0&&p-prev0[p]!=q-p&&abs(p-prev0[p])!=S)?42:0;
                    int cost=(k%2?14:10)*(z?bcost:100)/100;
                    push(q,p,dist0[p]+cost+turn);
                }
                if(!ground&&!viaBlock[p%S])push(p%S+(1-z)*S,p,dist0[p]+pcost);
            }
            if(last<0){cerr<<"no path: "<<id<<" "<<t.ref<<" "<<X(t.p)/8.<<" "<<Y(t.p)/8.<<"\n";continue;}
            if(ground&&!tree[last])paint(id,w,last,last+S);
            int cur=last,tail=last;
            while(prev0[cur]!=-1){
                add(cur);
                int q=prev0[cur];
                if(prev0[q]==-1||cur-q!=q-prev0[q]){paint(id,w,tail,q);tail=q;}
                cur=q;
            }
            pad(t);
        }
    }
}
